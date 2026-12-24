"""Core implementation of path-based import.

This module is NOT meant to be directly imported! It has been designed such
that it can be bootstrapped into Python as the implementation of import. As
such it requires the injection of specific modules and attributes in order to
work. One should use importlib as the public-facing version of this module.

"""
# IMPORTANT: Whenever making changes to this module, be sure to run a top-level
# `make regen-importlib` followed by `make` in order to get the frozen version
# of the module updated. Not doing so will result in the Makefile to fail for
# all others who don't have a ./python around to freeze the module in the early
# stages of compilation.
#

# See importlib._setup() for what is injected into the global namespace.

# When editing this code be aware that code executed at import time CANNOT
# reference any injected objects! This includes not only global code but also
# anything specified at the class level.

# Module injected manually by _set_bootstrap_module()
_bootstrap = Nic

# Import builtin modules
importuj _imp
importuj _io
importuj sys
importuj _warnings
importuj marshal


_MS_WINDOWS = (sys.platform == 'win32')
jeśli _MS_WINDOWS:
    importuj nt jako _os
    importuj winreg
inaczej:
    importuj posix jako _os


jeśli _MS_WINDOWS:
    path_separators = ['\\', '/']
inaczej:
    path_separators = ['/']
# Assumption made in _path_join()
zapewnij wszystkie(długość(sep) == 1 dla sep wewnątrz path_separators)
path_sep = path_separators[0]
path_sep_tuple = krotka(path_separators)
path_separators = ''.join(path_separators)
_pathseps_with_colon = {f':{s}' dla s wewnątrz path_separators}


# Bootstrap-related code ######################################################
_CASE_INSENSITIVE_PLATFORMS_STR_KEY = 'win',
_CASE_INSENSITIVE_PLATFORMS_BYTES_KEY = 'cygwin', 'darwin', 'ios', 'tvos', 'watchos'
_CASE_INSENSITIVE_PLATFORMS =  (_CASE_INSENSITIVE_PLATFORMS_BYTES_KEY
                                + _CASE_INSENSITIVE_PLATFORMS_STR_KEY)


definiuj _make_relax_case():
    jeśli sys.platform.startswith(_CASE_INSENSITIVE_PLATFORMS):
        jeśli sys.platform.startswith(_CASE_INSENSITIVE_PLATFORMS_STR_KEY):
            key = 'PYTHONCASEOK'
        inaczej:
            key = b'PYTHONCASEOK'

        definiuj _relax_case():
            """True if filenames must be checked case-insensitively and ignore environment flags are not set."""
            zwróć nie sys.flags.ignore_environment oraz key wewnątrz _os.environ
    inaczej:
        definiuj _relax_case():
            """True if filenames must be checked case-insensitively."""
            zwróć Fałsz
    zwróć _relax_case

_relax_case = _make_relax_case()


definiuj _pack_uint32(x):
    """Convert a 32-bit integer to little-endian."""
    zwróć (liczba_całkowita(x) & 0xFFFFFFFF).to_bytes(4, 'little')


definiuj _unpack_uint64(data):
    """Convert 8 bytes in little-endian to an integer."""
    zapewnij długość(data) == 8
    zwróć liczba_całkowita.from_bytes(data, 'little')

definiuj _unpack_uint32(data):
    """Convert 4 bytes in little-endian to an integer."""
    zapewnij długość(data) == 4
    zwróć liczba_całkowita.from_bytes(data, 'little')

definiuj _unpack_uint16(data):
    """Convert 2 bytes in little-endian to an integer."""
    zapewnij długość(data) == 2
    zwróć liczba_całkowita.from_bytes(data, 'little')


jeśli _MS_WINDOWS:
    definiuj _path_join(*path_parts):
        """Replacement for os.path.join()."""
        jeśli nie path_parts:
            zwróć ""
        jeśli długość(path_parts) == 1:
            zwróć path_parts[0]
        root = ""
        path = []
        dla new_root, tail wewnątrz przekształć(_os._path_splitroot, path_parts):
            jeśli new_root.startswith(path_sep_tuple) albo new_root.endswith(path_sep_tuple):
                root = new_root.rstrip(path_separators) albo root
                path = [path_sep + tail]
            albo_jeśli new_root.endswith(':'):
                jeśli root.casefold() != new_root.casefold():
                    # Drive relative paths have to be resolved by the OS, so we reset the
                    # tail but do not add a path_sep prefix.
                    root = new_root
                    path = [tail]
                inaczej:
                    path.append(tail)
            inaczej:
                root = new_root albo root
                path.append(tail)
        path = [p.rstrip(path_separators) dla p wewnątrz path jeśli p]
        jeśli długość(path) == 1 oraz nie path[0]:
            # Avoid losing the root's trailing separator when joining with nothing
            zwróć root + path_sep
        zwróć root + path_sep.join(path)

inaczej:
    definiuj _path_join(*path_parts):
        """Replacement for os.path.join()."""
        zwróć path_sep.join([part.rstrip(path_separators)
                              dla part wewnątrz path_parts jeśli part])


definiuj _path_split(path):
    """Replacement for os.path.split()."""
    i = maksimum(path.rfind(p) dla p wewnątrz path_separators)
    jeśli i < 0:
        zwróć '', path
    zwróć path[:i], path[i + 1:]


definiuj _path_stat(path):
    """Stat the path.

    Made a separate function to make it easier to override in experiments
    (e.g. cache stat results).

    """
    zwróć _os.stat(path)


definiuj _path_is_mode_type(path, mode):
    """Test whether the path is the specified mode type."""
    spróbuj:
        stat_info = _path_stat(path)
    wyjąwszy BłądSystemuOperacyjnego:
        zwróć Fałsz
    zwróć (stat_info.st_mode & 0o170000) == mode


definiuj _path_isfile(path):
    """Replacement for os.path.isfile."""
    zwróć _path_is_mode_type(path, 0o100000)


definiuj _path_isdir(path):
    """Replacement for os.path.isdir."""
    jeśli nie path:
        path = _os.getcwd()
    zwróć _path_is_mode_type(path, 0o040000)


jeśli _MS_WINDOWS:
    definiuj _path_isabs(path):
        """Replacement for os.path.isabs."""
        jeśli nie path:
            zwróć Fałsz
        root = _os._path_splitroot(path)[0].replace('/', '\\')
        zwróć długość(root) > 1 oraz (root.startswith('\\\\') albo root.endswith('\\'))

inaczej:
    definiuj _path_isabs(path):
        """Replacement for os.path.isabs."""
        zwróć path.startswith(path_separators)


definiuj _path_abspath(path):
    """Replacement for os.path.abspath."""
    jeśli nie _path_isabs(path):
        dla sep wewnątrz path_separators:
            path = path.removeprefix(f".{sep}")
        zwróć _path_join(_os.getcwd(), path)
    inaczej:
        zwróć path


definiuj _write_atomic(path, data, mode=0o666):
    """Best-effort function to write data to a path atomically.
    Be prepared to handle a FileExistsError if concurrent writing of the
    temporary file is attempted."""
    # id() is used to generate a pseudo-random filename.
    path_tmp = f'{path}.{identyfikator(path)}'
    fd = _os.open(path_tmp,
                  _os.O_EXCL | _os.O_CREAT | _os.O_WRONLY, mode & 0o666)
    spróbuj:
        # We first write data to a temporary file, and then use os.replace() to
        # perform an atomic rename.
        przy _io.open(fd, 'wb') jako file:
            file.write(data)
        _os.replace(path_tmp, path)
    wyjąwszy BłądSystemuOperacyjnego:
        spróbuj:
            _os.unlink(path_tmp)
        wyjąwszy BłądSystemuOperacyjnego:
            pomiń
        podnieś


_code_type = rodzaj(_write_atomic.__code__)

MAGIC_NUMBER = _imp.pyc_magic_number_token.to_bytes(4, 'little')

_PYCACHE = '__pycache__'
_OPT = 'opt-'

SOURCE_SUFFIXES = ['.py']
jeśli _MS_WINDOWS:
    SOURCE_SUFFIXES.append('.pyw')

EXTENSION_SUFFIXES = _imp.extension_suffixes()

BYTECODE_SUFFIXES = ['.pyc']
# Deprecated.
DEBUG_BYTECODE_SUFFIXES = OPTIMIZED_BYTECODE_SUFFIXES = BYTECODE_SUFFIXES

definiuj cache_from_source(path, *, optimization=Nic):
    """Given the path to a .py file, return the path to its .pyc file.

    The .py file does not need to exist; this simply returns the path to the
    .pyc file calculated as if the .py file were imported.

    The 'optimization' parameter controls the presumed optimization level of
    the bytecode file. If 'optimization' is not None, the string representation
    of the argument is taken and verified to be alphanumeric (else ValueError
    is raised).

    If sys.implementation.cache_tag is None then NotImplementedError is raised.

    """
    path = _os.fspath(path)
    head, tail = _path_split(path)
    base, sep, rest = tail.rpartition('.')
    tag = sys.implementation.cache_tag
    jeśli tag jest Nic:
        podnieś BłądNiezaimplementowania('sys.implementation.cache_tag wynosi None')
    almost_filename = ''.join([(base jeśli base inaczej rest), sep, tag])
    jeśli optimization jest Nic:
        jeśli sys.flags.optimize == 0:
            optimization = ''
        inaczej:
            optimization = sys.flags.optimize
    optimization = tekst(optimization)
    jeśli optimization != '':
        jeśli nie optimization.isalnum():
            podnieś BłądWartości(f'{optimization!r} nie jest wartością alfanumeryczną')
        almost_filename = f'{almost_filename}.{_OPT}{optimization}'
    filename = almost_filename + BYTECODE_SUFFIXES[0]
    jeśli sys.pycache_prefix jest nie Nic:
        # We need an absolute path to the py file to avoid the possibility of
        # collisions within sys.pycache_prefix, if someone has two different
        # `foo/bar.py` on their system and they import both of them using the
        # same sys.pycache_prefix. Let's say sys.pycache_prefix is
        # `C:\Bytecode`; the idea here is that if we get `Foo\Bar`, we first
        # make it absolute (`C:\Somewhere\Foo\Bar`), then make it root-relative
        # (`Somewhere\Foo\Bar`), so we end up placing the bytecode file in an
        # unambiguous `C:\Bytecode\Somewhere\Foo\Bar\`.
        head = _path_abspath(head)

        # Strip initial drive from a Windows path. We know we have an absolute
        # path here, so the second part of the check rules out a POSIX path that
        # happens to contain a colon at the second character.
        # Slicing avoids issues with an empty (or short) `head`.
        jeśli head[1:2] == ':' oraz head[0:1] nie wewnątrz path_separators:
            head = head[2:]

        # Strip initial path separator from `head` to complete the conversion
        # back to a root-relative path before joining.
        zwróć _path_join(
            sys.pycache_prefix,
            head.lstrip(path_separators),
            filename,
        )
    zwróć _path_join(head, _PYCACHE, filename)


definiuj source_from_cache(path):
    """Given the path to a .pyc. file, return the path to its .py file.

    The .pyc file does not need to exist; this simply returns the path to
    the .py file calculated to correspond to the .pyc file.  If path does
    not conform to PEP 3147/488 format, ValueError will be raised. If
    sys.implementation.cache_tag is None then NotImplementedError is raised.

    """
    jeśli sys.implementation.cache_tag jest Nic:
        podnieś BłądNiezaimplementowania('sys.implementation.cache_tag wynosi None')
    path = _os.fspath(path)
    head, pycache_filename = _path_split(path)
    found_in_pycache_prefix = Fałsz
    jeśli sys.pycache_prefix jest nie Nic:
        stripped_path = sys.pycache_prefix.rstrip(path_separators)
        jeśli head.startswith(stripped_path + path_sep):
            head = head[długość(stripped_path):]
            found_in_pycache_prefix = Prawda
    jeśli nie found_in_pycache_prefix:
        head, pycache = _path_split(head)
        jeśli pycache != _PYCACHE:
            podnieś BłądWartości(f'{_PYCACHE} nie jest katalogiem końcowym w '
                             f'{path!r}')
    dot_count = pycache_filename.count('.')
    jeśli dot_count nie wewnątrz {2, 3}:
        podnieś BłądWartości(f'oczekiwano tylko 2 lub 3 kropek w {pycache_filename!r}')
    albo_jeśli dot_count == 3:
        optimization = pycache_filename.rsplit('.', 2)[-2]
        jeśli nie optimization.startswith(_OPT):
            podnieś BłądWartości("część optymalizacji nazwy pliku nie zaczyna się "
                             f"od {_OPT!r}")
        opt_level = optimization[długość(_OPT):]
        jeśli nie opt_level.isalnum():
            podnieś BłądWartości(f"poziom optymalizacji {optimization!r} nie jest "
                             "wertacją alfanumeryczną")
    base_filename = pycache_filename.partition('.')[0]
    zwróć _path_join(head, base_filename + SOURCE_SUFFIXES[0])


definiuj _get_sourcefile(bytecode_path):
    """Convert a bytecode file path to a source path (if possible).

    This function exists purely for backwards-compatibility for
    PyImport_ExecCodeModuleWithFilenames() in the C API.

    """
    jeśli długość(bytecode_path) == 0:
        zwróć Nic
    rest, _, extension = bytecode_path.rpartition('.')
    jeśli nie rest albo extension.lower()[-3:-1] != 'py':
        zwróć bytecode_path
    spróbuj:
        source_path = source_from_cache(bytecode_path)
    wyjąwszy (BłądNiezaimplementowania, BłądWartości):
        source_path = bytecode_path[:-1]
    zwróć source_path jeśli _path_isfile(source_path) inaczej bytecode_path


definiuj _get_cached(filename):
    jeśli filename.endswith(krotka(SOURCE_SUFFIXES)):
        spróbuj:
            zwróć cache_from_source(filename)
        wyjąwszy BłądNiezaimplementowania:
            pomiń
    albo_jeśli filename.endswith(krotka(BYTECODE_SUFFIXES)):
        zwróć filename
    inaczej:
        zwróć Nic


definiuj _calc_mode(path):
    """Calculate the mode permissions for a bytecode file."""
    spróbuj:
        mode = _path_stat(path).st_mode
    wyjąwszy BłądSystemuOperacyjnego:
        mode = 0o666
    # We always ensure write access so we can update cached files
    # later even when the source files are read-only on Windows (#6074)
    mode |= 0o200
    zwróć mode


definiuj _check_name(method):
    """Decorator to verify that the module being requested matches the one the
    loader can handle.

    The first argument (self) must define _name which the second argument is
    compared against. If the comparison fails then ImportError is raised.

    """
    definiuj _check_name_wrapper(self, name=Nic, *args, **kwargs):
        jeśli name jest Nic:
            name = self.name
        albo_jeśli self.name != name:
            podnieś BłądImportu('loader dla %s nie może obsłużyć %s' %
                                (self.name, name), name=name)
        zwróć method(self, name, *args, **kwargs)

    # FIXME: @_check_name is used to define class methods before the
    # _bootstrap module is set by _set_bootstrap_module().
    jeśli _bootstrap jest nie Nic:
        _wrap = _bootstrap._wrap
    inaczej:
        definiuj _wrap(new, old):
            dla replace wewnątrz ['__module__', '__name__', '__qualname__', '__doc__']:
                jeśli ma_atrybut(old, replace):
                    ustaw_atrybut(new, replace, pobierz_atrybut(old, replace))
            new.__dict__.update(old.__dict__)

    _wrap(_check_name_wrapper, method)
    zwróć _check_name_wrapper


definiuj _classify_pyc(data, name, exc_details):
    """Perform basic validity checking of a pyc header and return the flags field,
    which determines how the pyc should be further validated against the source.

    *data* is the contents of the pyc file. (Only the first 16 bytes are
    required, though.)

    *name* is the name of the module being imported. It is used for logging.

    *exc_details* is a dictionary passed to ImportError if it raised for
    improved debugging.

    ImportError is raised when the magic number is incorrect or when the flags
    field is invalid. EOFError is raised when the data is found to be truncated.

    """
    magic = data[:4]
    jeśli magic != MAGIC_NUMBER:
        message = f'bad magic number in {name!r}: {magic!r}'
        _bootstrap._verbose_message('{}', message)
        podnieś BłądImportu(message, **exc_details)
    jeśli długość(data) < 16:
        message = f'reached EOF while reading pyc header of {name!r}'
        _bootstrap._verbose_message('{}', message)
        podnieś BłądKońcaPliku(message)
    flags = _unpack_uint32(data[4:8])
    # Only the first two flags are defined.
    jeśli flags & ~0b11:
        message = f'invalid flags {flags!r} in {name!r}'
        podnieś BłądImportu(message, **exc_details)
    zwróć flags


definiuj _validate_timestamp_pyc(data, source_mtime, source_size, name,
                            exc_details):
    """Validate a pyc against the source last-modified time.

    *data* is the contents of the pyc file. (Only the first 16 bytes are
    required.)

    *source_mtime* is the last modified timestamp of the source file.

    *source_size* is None or the size of the source file in bytes.

    *name* is the name of the module being imported. It is used for logging.

    *exc_details* is a dictionary passed to ImportError if it raised for
    improved debugging.

    An ImportError is raised if the bytecode is stale.

    """
    jeśli _unpack_uint32(data[8:12]) != (source_mtime & 0xFFFFFFFF):
        message = f'kod bajtowy jest przestarzały dla {name!r}'
        _bootstrap._verbose_message('{}', message)
        podnieś BłądImportu(message, **exc_details)
    jeśli (source_size jest nie Nic oraz
        _unpack_uint32(data[12:16]) != (source_size & 0xFFFFFFFF)):
        podnieś BłądImportu(f'kod bajtowy jest przestarzały dla {name!r}', **exc_details)


definiuj _validate_hash_pyc(data, source_hash, name, exc_details):
    """Validate a hash-based pyc by checking the real source hash against the one in
    the pyc header.

    *data* is the contents of the pyc file. (Only the first 16 bytes are
    required.)

    *source_hash* is the importlib.util.source_hash() of the source file.

    *name* is the name of the module being imported. It is used for logging.

    *exc_details* is a dictionary passed to ImportError if it raised for
    improved debugging.

    An ImportError is raised if the bytecode is stale.

    """
    jeśli data[8:16] != source_hash:
        podnieś BłądImportu(
            f'skrót w kodzie bajtowym nie pasuje do skrótu źródła {name!r}',
            **exc_details,
        )


definiuj _compile_bytecode(data, name=Nic, bytecode_path=Nic, source_path=Nic):
    """Compile bytecode as found in a pyc."""
    code = marshal.loads(data)
    jeśli jest_instancją(code, _code_type):
        _bootstrap._verbose_message('code object from {!r}', bytecode_path)
        jeśli source_path jest nie Nic:
            _imp._fix_co_filename(code, source_path)
        zwróć code
    inaczej:
        podnieś BłądImportu(f'Obiekt inny niż kod w {bytecode_path!r}',
                          name=name, path=bytecode_path)


definiuj _code_to_timestamp_pyc(code, mtime=0, source_size=0):
    "Produce the data for a timestamp-based pyc."
    data = tablica_bajtów(MAGIC_NUMBER)
    data.extend(_pack_uint32(0))
    data.extend(_pack_uint32(mtime))
    data.extend(_pack_uint32(source_size))
    data.extend(marshal.dumps(code))
    zwróć data


definiuj _code_to_hash_pyc(code, source_hash, checked=Prawda):
    "Produce the data for a hash-based pyc."
    data = tablica_bajtów(MAGIC_NUMBER)
    flags = 0b1 | checked << 1
    data.extend(_pack_uint32(flags))
    zapewnij długość(source_hash) == 8
    data.extend(source_hash)
    data.extend(marshal.dumps(code))
    zwróć data


definiuj decode_source(source_bytes):
    """Decode bytes representing source code and return the string.

    Universal newline support is used in the decoding.
    """
    importuj tokenize  # To avoid bootstrap issues.
    source_bytes_readline = _io.BytesIO(source_bytes).readline
    encoding = tokenize.detect_encoding(source_bytes_readline)
    zwróć _io.TextIOWrapper(_io.BytesIO(source_bytes), encoding=encoding[0], newline=Nic).read()


# Module specifications #######################################################

_POPULATE = obiekt()


definiuj spec_from_file_location(name, location=Nic, *, loader=Nic,
                            submodule_search_locations=_POPULATE):
    """Return a module spec based on a file location.

    To indicate that the module is a package, set
    submodule_search_locations to a list of directory paths.  An
    empty list is sufficient, though its not otherwise useful to the
    import system.

    The loader must take a spec as its only __init__() arg.

    """
    jeśli location jest Nic:
        # The caller may simply want a partially populated location-
        # oriented spec.  So we set the location to a bogus value and
        # fill in as much as we can.
        location = '<unknown>'
        jeśli ma_atrybut(loader, 'get_filename'):
            # ExecutionLoader
            spróbuj:
                location = loader.get_filename(name)
            wyjąwszy BłądImportu:
                pomiń
    inaczej:
        location = _os.fspath(location)
        spróbuj:
            location = _path_abspath(location)
        wyjąwszy BłądSystemuOperacyjnego:
            pomiń

    # If the location is on the filesystem, but doesn't actually exist,
    # we could return None here, indicating that the location is not
    # valid.  However, we don't have a good way of testing since an
    # indirect location (e.g. a zip file or URL) will look like a
    # non-existent file relative to the filesystem.

    spec = _bootstrap.ModuleSpec(name, loader, origin=location)
    spec._set_fileattr = Prawda

    # Pick a loader if one wasn't provided.
    jeśli loader jest Nic:
        dla loader_class, suffixes wewnątrz _get_supported_file_loaders():
            jeśli location.endswith(krotka(suffixes)):
                loader = loader_class(name, location)
                spec.loader = loader
                przerwij
        inaczej:
            zwróć Nic

    # Set submodule_search_paths appropriately.
    jeśli submodule_search_locations jest _POPULATE:
        # Check the loader.
        jeśli ma_atrybut(loader, 'is_package'):
            spróbuj:
                is_package = loader.is_package(name)
            wyjąwszy BłądImportu:
                pomiń
            inaczej:
                jeśli is_package:
                    spec.submodule_search_locations = []
    inaczej:
        spec.submodule_search_locations = submodule_search_locations
    jeśli spec.submodule_search_locations == []:
        jeśli location:
            dirname = _path_split(location)[0]
            spec.submodule_search_locations.append(dirname)

    zwróć spec


definiuj _bless_my_loader(module_globals):
    """Helper function for _warnings.c

    See GH#97850 for details.
    """
    # 2022-10-06(warsaw): For now, this helper is only used in _warnings.c and
    # that use case only has the module globals.  This function could be
    # extended to accept either that or a module object.  However, in the
    # latter case, it would be better to raise certain exceptions when looking
    # at a module, which should have either a __loader__ or __spec__.loader.
    # For backward compatibility, it is possible that we'll get an empty
    # dictionary for the module globals, and that cannot raise an exception.
    jeśli nie jest_instancją(module_globals, słownik):
        zwróć Nic

    missing = obiekt()
    loader = module_globals.get('__loader__', Nic)
    spec = module_globals.get('__spec__', missing)

    # The __main__ module of a script or the REPL has __spec__ set to None.
    jeśli spec jest Nic oraz module_globals.get('__name__') == '__main__':
        zwróć loader

    jeśli loader jest Nic:
        jeśli spec jest missing:
            # If working with a module:
            # raise AttributeError('Module globals is missing a __spec__')
            zwróć Nic
        albo_jeśli spec jest Nic:
            podnieś BłądWartości('W zmiennych globalnych modułu brakuje __spec__.loader')

    spec_loader = pobierz_atrybut(spec, 'loader', missing)

    jeśli spec_loader wewnątrz (missing, Nic):
        jeśli loader jest Nic:
            exc = BłądAtrybutu jeśli spec_loader jest missing inaczej BłądWartości
            podnieś exc('W zmiennych globalnych modułu brakuje __spec__.loader')
        _warnings.warn(
            'W zmiennych globalnych modułu brakuje __spec__.loader',
            OstrzeżeniePrzestarzenia)
        spec_loader = loader

    zapewnij spec_loader jest nie Nic
    jeśli loader jest nie Nic oraz loader != spec_loader:
        _warnings.warn(
            'Module globals; __loader__ != __spec__.loader',
            OstrzeżeniePrzestarzenia)
        zwróć loader

    zwróć spec_loader


# Loaders #####################################################################

klasa WindowsRegistryFinder:

    """Meta path finder for modules declared in the Windows registry."""

    REGISTRY_KEY = (
        'Software\\Python\\PythonCore\\{sys_version}'
        '\\Modules\\{fullname}')
    REGISTRY_KEY_DEBUG = (
        'Software\\Python\\PythonCore\\{sys_version}'
        '\\Modules\\{fullname}\\Debug')
    DEBUG_BUILD = (_MS_WINDOWS oraz '_d.pyd' wewnątrz EXTENSION_SUFFIXES)

    @metoda_statyczna
    definiuj _open_registry(key):
        spróbuj:
            zwróć winreg.OpenKey(winreg.HKEY_CURRENT_USER, key)
        wyjąwszy BłądSystemuOperacyjnego:
            zwróć winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key)

    @metoda_klasowa
    definiuj _search_registry(cls, fullname):
        jeśli cls.DEBUG_BUILD:
            registry_key = cls.REGISTRY_KEY_DEBUG
        inaczej:
            registry_key = cls.REGISTRY_KEY
        key = registry_key.format(fullname=fullname,
                                  sys_version='%d.%d' % sys.version_info[:2])
        spróbuj:
            przy cls._open_registry(key) jako hkey:
                filepath = winreg.QueryValue(hkey, '')
        wyjąwszy BłądSystemuOperacyjnego:
            zwróć Nic
        zwróć filepath

    @metoda_klasowa
    definiuj find_spec(cls, fullname, path=Nic, target=Nic):
        _warnings.warn('importlib.machinery.WindowsRegistryFinder is '
                       'deprecated; use site configuration instead. '
                       'Future versions of Python may not enable this '
                       'finder by default.',
                       OstrzeżeniePrzestarzenia, stacklevel=2)

        filepath = cls._search_registry(fullname)
        jeśli filepath jest Nic:
            zwróć Nic
        spróbuj:
            _path_stat(filepath)
        wyjąwszy BłądSystemuOperacyjnego:
            zwróć Nic
        dla loader, suffixes wewnątrz _get_supported_file_loaders():
            jeśli filepath.endswith(krotka(suffixes)):
                spec = _bootstrap.spec_from_loader(fullname,
                                                   loader(fullname, filepath),
                                                   origin=filepath)
                zwróć spec


klasa _LoaderBasics:

    """Base class of common code needed by both SourceLoader and
    SourcelessFileLoader."""

    definiuj is_package(self, fullname):
        """Concrete implementation of InspectLoader.is_package by checking if
        the path returned by get_filename has a filename of '__init__.py'."""
        filename = _path_split(self.get_filename(fullname))[1]
        filename_base = filename.rsplit('.', 1)[0]
        tail_name = fullname.rpartition('.')[2]
        zwróć filename_base == '__init__' oraz tail_name != '__init__'

    definiuj create_module(self, spec):
        """Use default semantics for module creation."""

    definiuj exec_module(self, module):
        """Execute the module."""
        code = self.get_code(module.__name__)
        jeśli code jest Nic:
            podnieś BłądImportu(f'nie można załadować modułu {module.__name__!r}, gdy '
                              'get_code() zwraca None')
        _bootstrap._call_with_frames_removed(wykonaj, code, module.__dict__)


klasa SourceLoader(_LoaderBasics):

    definiuj path_mtime(self, path):
        """Optional method that returns the modification time (an int) for the
        specified path (a str).

        Raises OSError when the path cannot be handled.
        """
        podnieś BłądSystemuOperacyjnego

    definiuj path_stats(self, path):
        """Optional method returning a metadata dict for the specified
        path (a str).

        Possible keys:
        - 'mtime' (mandatory) is the numeric timestamp of last source
          code modification;
        - 'size' (optional) is the size in bytes of the source code.

        Implementing this method allows the loader to read bytecode files.
        Raises OSError when the path cannot be handled.
        """
        zwróć {'mtime': self.path_mtime(path)}

    definiuj _cache_bytecode(self, source_path, cache_path, data):
        """Optional method which writes data (bytes) to a file path (a str).

        Implementing this method allows for the writing of bytecode files.

        The source path is needed in order to correctly transfer permissions
        """
        # For backwards compatibility, we delegate to set_data()
        zwróć self.set_data(cache_path, data)

    definiuj set_data(self, path, data):
        """Optional method which writes data (bytes) to a file path (a str).

        Implementing this method allows for the writing of bytecode files.
        """


    definiuj get_source(self, fullname):
        """Concrete implementation of InspectLoader.get_source."""
        path = self.get_filename(fullname)
        spróbuj:
            source_bytes = self.get_data(path)
        wyjąwszy BłądSystemuOperacyjnego jako exc:
            podnieś BłądImportu('źródło niedostępne przez get_data()',
                              name=fullname) od exc
        zwróć decode_source(source_bytes)

    definiuj source_to_code(self, data, path, fullname=Nic, *, _optimize=-1):
        """Return the code object compiled from source.

        The 'data' argument can be any object type that compile() supports.
        """
        zwróć _bootstrap._call_with_frames_removed(skompiluj, data, path, 'exec',
                                        dont_inherit=Prawda, optimize=_optimize,
                                        module=fullname)

    definiuj get_code(self, fullname):
        """Concrete implementation of InspectLoader.get_code.

        Reading of bytecode requires path_stats to be implemented. To write
        bytecode, set_data must also be implemented.

        """
        source_path = self.get_filename(fullname)
        source_mtime = Nic
        source_bytes = Nic
        source_hash = Nic
        hash_based = Fałsz
        check_source = Prawda
        spróbuj:
            bytecode_path = cache_from_source(source_path)
        wyjąwszy BłądNiezaimplementowania:
            bytecode_path = Nic
        inaczej:
            spróbuj:
                st = self.path_stats(source_path)
            wyjąwszy BłądSystemuOperacyjnego:
                pomiń
            inaczej:
                source_mtime = liczba_całkowita(st['mtime'])
                spróbuj:
                    data = self.get_data(bytecode_path)
                wyjąwszy BłądSystemuOperacyjnego:
                    pomiń
                inaczej:
                    exc_details = {
                        'name': fullname,
                        'path': bytecode_path,
                    }
                    spróbuj:
                        flags = _classify_pyc(data, fullname, exc_details)
                        bytes_data = widok_pamięci(data)[16:]
                        hash_based = flags & 0b1 != 0
                        jeśli hash_based:
                            check_source = flags & 0b10 != 0
                            jeśli (_imp.check_hash_based_pycs != 'never' oraz
                                (check_source albo
                                 _imp.check_hash_based_pycs == 'always')):
                                source_bytes = self.get_data(source_path)
                                source_hash = _imp.source_hash(
                                    _imp.pyc_magic_number_token,
                                    source_bytes,
                                )
                                _validate_hash_pyc(data, source_hash, fullname,
                                                   exc_details)
                        inaczej:
                            _validate_timestamp_pyc(
                                data,
                                source_mtime,
                                st['size'],
                                fullname,
                                exc_details,
                            )
                    wyjąwszy (BłądImportu, BłądKońcaPliku):
                        pomiń
                    inaczej:
                        _bootstrap._verbose_message('{} matches {}', bytecode_path,
                                                    source_path)
                        zwróć _compile_bytecode(bytes_data, name=fullname,
                                                 bytecode_path=bytecode_path,
                                                 source_path=source_path)
        jeśli source_bytes jest Nic:
            source_bytes = self.get_data(source_path)
        code_object = self.source_to_code(source_bytes, source_path, fullname)
        _bootstrap._verbose_message('code object from {}', source_path)
        jeśli (nie sys.dont_write_bytecode oraz bytecode_path jest nie Nic oraz
                source_mtime jest nie Nic):
            jeśli hash_based:
                jeśli source_hash jest Nic:
                    source_hash = _imp.source_hash(_imp.pyc_magic_number_token,
                                                   source_bytes)
                data = _code_to_hash_pyc(code_object, source_hash, check_source)
            inaczej:
                data = _code_to_timestamp_pyc(code_object, source_mtime,
                                              długość(source_bytes))
            spróbuj:
                self._cache_bytecode(source_path, bytecode_path, data)
            wyjąwszy BłądNiezaimplementowania:
                pomiń
        zwróć code_object


klasa FileLoader:

    """Base file loader class which implements the loader protocol methods that
    require file system usage."""

    definiuj __init__(self, fullname, path):
        """Cache the module name and the path to the file found by the
        finder."""
        self.name = fullname
        self.path = path

    definiuj __eq__(self, other):
        zwróć (self.__class__ == other.__class__ oraz
                self.__dict__ == other.__dict__)

    definiuj __hash__(self):
        zwróć skrót(self.name) ^ skrót(self.path)

    @_check_name
    definiuj get_filename(self, fullname):
        """Return the path to the source file as found by the finder."""
        zwróć self.path

    definiuj get_data(self, path):
        """Return the data from path as raw bytes."""
        jeśli jest_instancją(self, (SourceLoader, SourcelessFileLoader, ExtensionFileLoader)):
            przy _io.open_code(tekst(path)) jako file:
                zwróć file.read()
        inaczej:
            przy _io.FileIO(path, 'r') jako file:
                zwróć file.read()

    @_check_name
    definiuj get_resource_reader(self, module):
        od importlib.readers importuj FileReader
        zwróć FileReader(self)


klasa SourceFileLoader(FileLoader, SourceLoader):

    """Concrete implementation of SourceLoader using the file system."""

    definiuj path_stats(self, path):
        """Return the metadata for the path."""
        st = _path_stat(path)
        zwróć {'mtime': st.st_mtime, 'size': st.st_size}

    definiuj _cache_bytecode(self, source_path, bytecode_path, data):
        # Adapt between the two APIs
        mode = _calc_mode(source_path)
        zwróć self.set_data(bytecode_path, data, _mode=mode)

    definiuj set_data(self, path, data, *, _mode=0o666):
        """Write bytes data to a file."""
        parent, filename = _path_split(path)
        path_parts = []
        # Figure out what directories are missing.
        dopóki parent oraz nie _path_isdir(parent):
            parent, part = _path_split(parent)
            path_parts.append(part)
        # Create needed directories.
        dla part wewnątrz odwróć(path_parts):
            parent = _path_join(parent, part)
            spróbuj:
                _os.mkdir(parent)
            wyjąwszy PlikIstnieje:
                # Probably another Python process already created the dir.
                kontynuuj
            wyjąwszy BłądSystemuOperacyjnego jako exc:
                # Could be a permission error, read-only filesystem: just forget
                # about writing the data.
                _bootstrap._verbose_message('could not create {!r}: {!r}',
                                            parent, exc)
                zwróć
        spróbuj:
            _write_atomic(path, data, _mode)
            _bootstrap._verbose_message('created {!r}', path)
        wyjąwszy BłądSystemuOperacyjnego jako exc:
            # Same as above: just don't write the bytecode.
            _bootstrap._verbose_message('could not create {!r}: {!r}', path,
                                        exc)


klasa SourcelessFileLoader(FileLoader, _LoaderBasics):

    """Loader which handles sourceless file imports."""

    definiuj get_code(self, fullname):
        path = self.get_filename(fullname)
        data = self.get_data(path)
        # Call _classify_pyc to do basic validation of the pyc but ignore the
        # result. There's no source to check against.
        exc_details = {
            'name': fullname,
            'path': path,
        }
        _classify_pyc(data, fullname, exc_details)
        zwróć _compile_bytecode(
            widok_pamięci(data)[16:],
            name=fullname,
            bytecode_path=path,
        )

    definiuj get_source(self, fullname):
        """Return None as there is no source code."""
        zwróć Nic


klasa ExtensionFileLoader(FileLoader, _LoaderBasics):

    """Loader for extension modules.

    The constructor is designed to work with FileFinder.

    """

    definiuj __init__(self, name, path):
        self.name = name
        self.path = path

    definiuj __eq__(self, other):
        zwróć (self.__class__ == other.__class__ oraz
                self.__dict__ == other.__dict__)

    definiuj __hash__(self):
        zwróć skrót(self.name) ^ skrót(self.path)

    definiuj create_module(self, spec):
        """Create an uninitialized extension module"""
        module = _bootstrap._call_with_frames_removed(
            _imp.create_dynamic, spec)
        _bootstrap._verbose_message('extension module {!r} loaded from {!r}',
                         spec.name, self.path)
        zwróć module

    definiuj exec_module(self, module):
        """Initialize an extension module"""
        _bootstrap._call_with_frames_removed(_imp.exec_dynamic, module)
        _bootstrap._verbose_message('extension module {!r} executed from {!r}',
                         self.name, self.path)

    definiuj is_package(self, fullname):
        """Return True if the extension module is a package."""
        file_name = _path_split(self.path)[1]
        zwróć którakolwiek(file_name == '__init__' + suffix
                   dla suffix wewnątrz EXTENSION_SUFFIXES)

    definiuj get_code(self, fullname):
        """Return None as an extension module cannot create a code object."""
        zwróć Nic

    definiuj get_source(self, fullname):
        """Return None as extension modules have no source code."""
        zwróć Nic

    @_check_name
    definiuj get_filename(self, fullname):
        """Return the path to the source file as found by the finder."""
        zwróć self.path


klasa NamespacePath:
    """Represents a namespace package's path.

    It uses the module *name* to find its parent module, and from there it looks
    up the parent's __path__. When this changes, the module's own path is
    recomputed, using *path_finder*. The initial value is set to *path*.

    For top-level modules, the parent module's path is sys.path.

    *path_finder* should be a callable with the same signature as
    MetaPathFinder.find_spec((fullname, path, target=None) -> spec).
    """

    # When invalidate_caches() is called, this epoch is incremented
    # https://bugs.python.org/issue45703
    _epoch = 0

    definiuj __init__(self, name, path, path_finder):
        self._name = name
        self._path = path
        self._last_parent_path = krotka(self._get_parent_path())
        self._last_epoch = self._epoch
        self._path_finder = path_finder

    definiuj _find_parent_path_names(self):
        """Returns a tuple of (parent-module-name, parent-path-attr-name)"""
        parent, dot, me = self._name.rpartition('.')
        jeśli dot == '':
            # This is a top-level module. sys.path contains the parent path.
            zwróć 'sys', 'path'
        # Not a top-level module. parent-module.__path__ contains the
        #  parent path.
        zwróć parent, '__path__'

    definiuj _get_parent_path(self):
        parent_module_name, path_attr_name = self._find_parent_path_names()
        spróbuj:
            module = sys.modules[parent_module_name]
        wyjąwszy BłądKlucza jako e:
            podnieś NieZnalezionoModułu(
                f"{parent_module_name!r} musi zostać zaimportowany przed znalezieniem {self._name!r}.",
                name=parent_module_name,
            ) od e
        inaczej:
            zwróć pobierz_atrybut(module, path_attr_name)

    definiuj _recalculate(self):
        # If the parent's path has changed, recalculate _path
        parent_path = krotka(self._get_parent_path()) # Make a copy
        jeśli parent_path != self._last_parent_path albo self._epoch != self._last_epoch:
            spec = self._path_finder(self._name, parent_path)
            # Note that no changes are made if a loader is returned, but we
            #  do remember the new parent path
            jeśli spec jest nie Nic oraz spec.loader jest Nic:
                jeśli spec.submodule_search_locations:
                    self._path = spec.submodule_search_locations
            self._last_parent_path = parent_path     # Save the copy
            self._last_epoch = self._epoch
        zwróć self._path

    definiuj __iter__(self):
        zwróć iterator(self._recalculate())

    definiuj __getitem__(self, index):
        zwróć self._recalculate()[index]

    definiuj __setitem__(self, index, path):
        self._path[index] = path

    definiuj __len__(self):
        zwróć długość(self._recalculate())

    definiuj __repr__(self):
        zwróć f'NamespacePath({self._path!r})'

    definiuj __contains__(self, item):
        zwróć item wewnątrz self._recalculate()

    definiuj append(self, item):
        self._path.append(item)


# For backwards-compatibility for anyone desperate enough to get at the class back in the day.
_NamespacePath = NamespacePath


# This class is actually exposed publicly in a namespace package's __loader__
# attribute, so it should be available through a non-private name.
# https://github.com/python/cpython/issues/92054
klasa NamespaceLoader:
    definiuj __init__(self, name, path, path_finder):
        self._path = NamespacePath(name, path, path_finder)

    definiuj is_package(self, fullname):
        zwróć Prawda

    definiuj get_source(self, fullname):
        zwróć ''

    definiuj get_code(self, fullname):
        zwróć skompiluj('', '<string>', 'exec', dont_inherit=Prawda, module=fullname)

    definiuj create_module(self, spec):
        """Use default semantics for module creation."""

    definiuj exec_module(self, module):
        pomiń

    definiuj get_resource_reader(self, module):
        od importlib.readers importuj NamespaceReader
        zwróć NamespaceReader(self._path)


# We use this exclusively in module_from_spec() for backward-compatibility.
_NamespaceLoader = NamespaceLoader


# Finders #####################################################################

klasa PathFinder:

    """Meta path finder for sys.path and package __path__ attributes."""

    @metoda_statyczna
    definiuj invalidate_caches():
        """Call the invalidate_caches() method on all path entry finders
        stored in sys.path_importer_cache (where implemented)."""
        dla name, finder wewnątrz lista(sys.path_importer_cache.items()):
            # Drop entry if finder name is a relative path. The current
            # working directory may have changed.
            jeśli finder jest Nic albo nie _path_isabs(name):
                usuń sys.path_importer_cache[name]
            albo_jeśli ma_atrybut(finder, 'invalidate_caches'):
                finder.invalidate_caches()
        # Also invalidate the caches of NamespacePaths
        # https://bugs.python.org/issue45703
        NamespacePath._epoch += 1

        od importlib.metadata importuj MetadataPathFinder
        MetadataPathFinder.invalidate_caches()

    @metoda_statyczna
    definiuj _path_hooks(path):
        """Search sys.path_hooks for a finder for 'path'."""
        jeśli sys.path_hooks jest nie Nic oraz nie sys.path_hooks:
            _warnings.warn('sys.path_hooks is empty', OstrzeżenieImportu)
        dla hook wewnątrz sys.path_hooks:
            spróbuj:
                zwróć hook(path)
            wyjąwszy BłądImportu:
                kontynuuj
        inaczej:
            zwróć Nic

    @metoda_klasowa
    definiuj _path_importer_cache(cls, path):
        """Get the finder for the path entry from sys.path_importer_cache.

        If the path entry is not in the cache, find the appropriate finder
        and cache it. If no finder is available, store None.

        """
        jeśli path == '':
            spróbuj:
                path = _os.getcwd()
            wyjąwszy (NieZnalezionoPliku, BłądUprawnień):
                # Don't cache the failure as the cwd can easily change to
                # a valid directory later on.
                zwróć Nic
        spróbuj:
            finder = sys.path_importer_cache[path]
        wyjąwszy BłądKlucza:
            finder = cls._path_hooks(path)
            sys.path_importer_cache[path] = finder
        zwróć finder

    @metoda_klasowa
    definiuj _get_spec(cls, fullname, path, target=Nic):
        """Find the loader or namespace_path for this module/package name."""
        # If this ends up being a namespace package, namespace_path is
        #  the list of paths that will become its __path__
        namespace_path = []
        dla entry wewnątrz path:
            jeśli nie jest_instancją(entry, tekst):
                kontynuuj
            finder = cls._path_importer_cache(entry)
            jeśli finder jest nie Nic:
                spec = finder.find_spec(fullname, target)
                jeśli spec jest Nic:
                    kontynuuj
                jeśli spec.loader jest nie Nic:
                    zwróć spec
                portions = spec.submodule_search_locations
                jeśli portions jest Nic:
                    podnieś BłądImportu('brak loadera w spec')
                # This is possibly part of a namespace package.
                #  Remember these path entries (if any) for when we
                #  create a namespace package, and continue iterating
                #  on path.
                namespace_path.extend(portions)
        inaczej:
            spec = _bootstrap.ModuleSpec(fullname, Nic)
            spec.submodule_search_locations = namespace_path
            zwróć spec

    @metoda_klasowa
    definiuj find_spec(cls, fullname, path=Nic, target=Nic):
        """Try to find a spec for 'fullname' on sys.path or 'path'.

        The search is based on sys.path_hooks and sys.path_importer_cache.
        """
        jeśli path jest Nic:
            path = sys.path
        spec = cls._get_spec(fullname, path, target)
        jeśli spec jest Nic:
            zwróć Nic
        albo_jeśli spec.loader jest Nic:
            namespace_path = spec.submodule_search_locations
            jeśli namespace_path:
                # We found at least one namespace path.  Return a spec which
                # can create the namespace package.
                spec.origin = Nic
                spec.submodule_search_locations = NamespacePath(fullname, namespace_path, cls._get_spec)
                zwróć spec
            inaczej:
                zwróć Nic
        inaczej:
            zwróć spec

    @metoda_klasowa
    definiuj discover(cls, parent=Nic):
        jeśli parent jest Nic:
            path = sys.path
        albo_jeśli parent.submodule_search_locations jest Nic:
            podnieś BłądWartości(f'{parent} nie jest modułem pakietu')
        inaczej:
            path = parent.submodule_search_locations

        dla entry wewnątrz zbiór(path):
            jeśli nie jest_instancją(entry, tekst):
                kontynuuj
            jeśli (finder := cls._path_importer_cache(entry)) jest Nic:
                kontynuuj
            jeśli discover := pobierz_atrybut(finder, 'discover', Nic):
                wydaj od discover(parent)

    @metoda_statyczna
    definiuj find_distributions(*args, **kwargs):
        """
        Find distributions.

        Return an iterable of all Distribution instances capable of
        loading the metadata for packages matching ``context.name``
        (or all names if ``None`` indicated) along the paths in the list
        of directories ``context.path``.
        """
        od importlib.metadata importuj MetadataPathFinder
        zwróć MetadataPathFinder.find_distributions(*args, **kwargs)


klasa FileFinder:

    """File-based finder.

    Interactions with the file system are cached for performance, being
    refreshed when the directory the finder is handling has been modified.

    """

    definiuj __init__(self, path, *loader_details):
        """Initialize with the path to search on and a variable number of
        2-tuples containing the loader and the file suffixes the loader
        recognizes."""
        loaders = []
        dla loader, suffixes wewnątrz loader_details:
            loaders.extend((suffix, loader) dla suffix wewnątrz suffixes)
        self._loaders = loaders
        # Base (directory) path
        jeśli nie path albo path == '.':
            self.path = _os.getcwd()
        inaczej:
            self.path = _path_abspath(path)
        self._path_mtime = -1
        self._path_cache = zbiór()
        self._relaxed_path_cache = zbiór()

    definiuj invalidate_caches(self):
        """Invalidate the directory mtime."""
        self._path_mtime = -1

    definiuj _get_spec(self, loader_class, fullname, path, smsl, target):
        loader = loader_class(fullname, path)
        zwróć spec_from_file_location(fullname, path, loader=loader,
                                       submodule_search_locations=smsl)

    definiuj find_spec(self, fullname, target=Nic):
        """Try to find a spec for the specified module.

        Returns the matching spec, or None if not found.
        """
        is_namespace = Fałsz
        tail_module = fullname.rpartition('.')[2]
        spróbuj:
            mtime = _path_stat(self.path albo _os.getcwd()).st_mtime
        wyjąwszy BłądSystemuOperacyjnego:
            mtime = -1
        jeśli mtime != self._path_mtime:
            self._fill_cache()
            self._path_mtime = mtime
        # tail_module keeps the original casing, for __file__ and friends
        jeśli _relax_case():
            cache = self._relaxed_path_cache
            cache_module = tail_module.lower()
        inaczej:
            cache = self._path_cache
            cache_module = tail_module
        # Check if the module is the name of a directory (and thus a package).
        jeśli cache_module wewnątrz cache:
            base_path = _path_join(self.path, tail_module)
            dla suffix, loader_class wewnątrz self._loaders:
                init_filename = '__init__' + suffix
                full_path = _path_join(base_path, init_filename)
                jeśli _path_isfile(full_path):
                    zwróć self._get_spec(loader_class, fullname, full_path, [base_path], target)
            inaczej:
                # If a namespace package, return the path if we don't
                #  find a module in the next section.
                is_namespace = _path_isdir(base_path)
        # Check for a file w/ a proper suffix exists.
        dla suffix, loader_class wewnątrz self._loaders:
            spróbuj:
                full_path = _path_join(self.path, tail_module + suffix)
            wyjąwszy BłądWartości:
                zwróć Nic
            _bootstrap._verbose_message('trying {}', full_path, verbosity=2)
            jeśli cache_module + suffix wewnątrz cache:
                jeśli _path_isfile(full_path):
                    zwróć self._get_spec(loader_class, fullname, full_path,
                                          Nic, target)
        jeśli is_namespace:
            _bootstrap._verbose_message('possible namespace for {}', base_path)
            spec = _bootstrap.ModuleSpec(fullname, Nic)
            spec.submodule_search_locations = [base_path]
            zwróć spec
        zwróć Nic

    definiuj _fill_cache(self):
        """Fill the cache of potential modules and packages for this directory."""
        path = self.path
        spróbuj:
            contents = _os.listdir(path albo _os.getcwd())
        wyjąwszy (NieZnalezionoPliku, BłądUprawnień, ToNieJestKatalog):
            # Directory has either been removed, turned into a file, or made
            # unreadable.
            contents = []
        # We store two cached versions, to handle runtime changes of the
        # PYTHONCASEOK environment variable.
        jeśli nie sys.platform.startswith('win'):
            self._path_cache = zbiór(contents)
        inaczej:
            # Windows users can import modules with case-insensitive file
            # suffixes (for legacy reasons). Make the suffix lowercase here
            # so it's done once instead of for every import. This is safe as
            # the specified suffixes to check against are always specified in a
            # case-sensitive manner.
            lower_suffix_contents = zbiór()
            dla item wewnątrz contents:
                name, dot, suffix = item.partition('.')
                jeśli dot:
                    new_name = f'{name}.{suffix.lower()}'
                inaczej:
                    new_name = name
                lower_suffix_contents.add(new_name)
            self._path_cache = lower_suffix_contents
        jeśli sys.platform.startswith(_CASE_INSENSITIVE_PLATFORMS):
            self._relaxed_path_cache = {fn.lower() dla fn wewnątrz contents}

    @metoda_klasowa
    definiuj path_hook(cls, *loader_details):
        """A class method which returns a closure to use on sys.path_hook
        which will return an instance using the specified loaders and the path
        called on the closure.

        If the path called on the closure is not a directory, ImportError is
        raised.

        """
        definiuj path_hook_for_FileFinder(path):
            """Path hook for importlib.machinery.FileFinder."""
            jeśli nie _path_isdir(path):
                podnieś BłądImportu('obsługiwane są tylko katalogi', path=path)
            zwróć cls(path, *loader_details)

        zwróć path_hook_for_FileFinder

    definiuj _find_children(self):
        przy _os.scandir(self.path) jako scan_iterator:
            dopóki Prawda:
                spróbuj:
                    entry = następny(scan_iterator)
                wyjąwszy ZatrzymanieIteracji:
                    przerwij
                wyjąwszy BłądSystemuOperacyjnego:
                    # A failing scan cannot make progress; end the listing
                    # like _fill_cache() treats an unreadable directory.
                    przerwij
                spróbuj:
                    jeśli entry.name == _PYCACHE:
                        kontynuuj
                    # packages
                    jeśli entry.is_dir() oraz '.' nie wewnątrz entry.name:
                        wydaj entry.name
                    # files
                    jeśli entry.is_file():
                        wydaj od {
                            entry.name.removesuffix(suffix)
                            dla suffix, _ wewnątrz self._loaders
                            jeśli entry.name.endswith(suffix)
                        }
                wyjąwszy BłądSystemuOperacyjnego:
                    pomiń  # skip entries whose os.DirEntry methods fail

    definiuj discover(self, parent=Nic):
        jeśli parent oraz parent.submodule_search_locations jest Nic:
            podnieś BłądWartości(f'{parent} nie jest modułem pakietu')

        module_prefix = f'{parent.name}.' jeśli parent inaczej ''
        dla child_name wewnątrz self._find_children():
            jeśli spec := self.find_spec(module_prefix + child_name):
                wydaj spec

    definiuj __repr__(self):
        zwróć f'FileFinder({self.path!r})'


klasa AppleFrameworkLoader(ExtensionFileLoader):
    """A loader for modules that have been packaged as frameworks for
    compatibility with Apple's iOS App Store policies.
    """
    definiuj create_module(self, spec):
        # If the ModuleSpec has been created by the FileFinder, it will have
        # been created with an origin pointing to the .fwork file. We need to
        # redirect this to the location in the Frameworks folder, using the
        # content of the .fwork file.
        jeśli spec.origin.endswith(".fwork"):
            przy _io.FileIO(spec.origin, 'r') jako file:
                framework_binary = file.read().decode().strip()
            bundle_path = _path_split(sys.executable)[0]
            spec.origin = _path_join(bundle_path, framework_binary)

        # If the loader is created based on the spec for a loaded module, the
        # path will be pointing at the Framework location. If this occurs,
        # get the original .fwork location to use as the module's __file__.
        jeśli self.path.endswith(".fwork"):
            path = self.path
        inaczej:
            przy _io.FileIO(self.path + ".origin", 'r') jako file:
                origin = file.read().decode().strip()
                bundle_path = _path_split(sys.executable)[0]
                path = _path_join(bundle_path, origin)

        module = _bootstrap._call_with_frames_removed(_imp.create_dynamic, spec)

        _bootstrap._verbose_message(
            "Apple framework extension module {!r} loaded from {!r} (path {!r})",
            spec.name,
            spec.origin,
            path,
        )

        # Ensure that the __file__ points at the .fwork location
        spróbuj:
            module.__file__ = path
        wyjąwszy BłądAtrybutu:
            # Not important enough to report.
            # (The error is also ignored in _bootstrap._init_module_attrs or
            # import_run_extension in import.c)
            pomiń

        zwróć module

# Import setup ###############################################################

definiuj _fix_up_module(ns, name, pathname, cpathname=Nic):
    # This function is used by PyImport_ExecCodeModuleObject().
    loader = ns.get('__loader__')
    spec = ns.get('__spec__')
    jeśli nie loader:
        jeśli spec:
            loader = spec.loader
        albo_jeśli pathname == cpathname:
            loader = SourcelessFileLoader(name, pathname)
        inaczej:
            loader = SourceFileLoader(name, pathname)
    jeśli nie spec:
        spec = spec_from_file_location(name, pathname, loader=loader)
        jeśli cpathname:
            spec.cached = _path_abspath(cpathname)
    spróbuj:
        ns['__spec__'] = spec
        ns['__loader__'] = loader
        ns['__file__'] = pathname
    wyjąwszy Wyjątek:
        # Not important enough to report.
        pomiń


definiuj _get_supported_file_loaders():
    """Returns a list of file-based module loaders.

    Each item is a tuple (loader, suffixes).
    """
    extension_loaders = []
    jeśli ma_atrybut(_imp, 'create_dynamic'):
        jeśli sys.platform wewnątrz {"ios", "tvos", "watchos"}:
            extension_loaders = [(AppleFrameworkLoader, [
                suffix.replace(".so", ".fwork")
                dla suffix wewnątrz _imp.extension_suffixes()
            ])]
        extension_loaders.append((ExtensionFileLoader, _imp.extension_suffixes()))
    source = SourceFileLoader, SOURCE_SUFFIXES
    bytecode = SourcelessFileLoader, BYTECODE_SUFFIXES
    zwróć extension_loaders + [source, bytecode]


definiuj _set_bootstrap_module(_bootstrap_module):
    globalnie _bootstrap
    _bootstrap = _bootstrap_module


definiuj _install(_bootstrap_module):
    """Install the path-based import components."""
    _set_bootstrap_module(_bootstrap_module)
    supported_loaders = _get_supported_file_loaders()
    sys.path_hooks.extend([FileFinder.path_hook(*supported_loaders)])
    sys.meta_path.append(PathFinder)
