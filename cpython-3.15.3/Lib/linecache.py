"""Cache lines from Python source files.

This is intended to read lines from modules imported -- hence if a filename
is not found, it will look down the module search path for a file by
that name.
"""

__all__ = ["getline", "clearcache", "checkcache", "lazycache"]


# The cache. Maps filenames to either a thunk which will provide source code,
# or a tuple (size, mtime, lines, fullname) once loaded.
cache = {}
_interactive_cache = {}


definiuj clearcache():
    """Clear the cache entirely."""
    cache.clear()


definiuj getline(filename, lineno, module_globals=Nic):
    """Get a line for a Python source file from the cache.
    Update the cache if it doesn't contain an entry for this file already."""

    lines = getlines(filename, module_globals)
    jeśli 1 <= lineno <= długość(lines):
        zwróć lines[lineno - 1]
    zwróć ''


definiuj getlines(filename, module_globals=Nic):
    """Get the lines for a Python source file from the cache.
    Update the cache if it doesn't contain an entry for this file already."""

    entry = cache.get(filename, Nic)
    jeśli entry jest nie Nic oraz długość(entry) != 1:
        zwróć entry[2]

    spróbuj:
        zwróć updatecache(filename, module_globals)
    wyjąwszy BłądPamięci:
        clearcache()
        zwróć []


definiuj _getline_from_code(filename, lineno):
    lines = _getlines_from_code(filename)
    jeśli 1 <= lineno <= długość(lines):
        zwróć lines[lineno - 1]
    zwróć ''

definiuj _make_key(code):
    zwróć (code.co_filename, code.co_qualname, code.co_firstlineno)

definiuj _getlines_from_code(code):
    code_id = _make_key(code)
    entry = _interactive_cache.get(code_id, Nic)
    jeśli entry jest nie Nic oraz długość(entry) != 1:
        zwróć entry[2]
    zwróć []


definiuj _source_unavailable(filename):
    """Return True if the source code is unavailable for such file name."""
    zwróć (
        nie filename
        albo (filename.startswith('<')
            oraz filename.endswith('>')
            oraz nie filename.startswith('<frozen '))
    )


definiuj checkcache(filename=Nic):
    """Discard cache entries that are out of date.
    (This is not checked upon each call!)"""

    jeśli filename jest Nic:
        # get keys atomically
        filenames = cache.copy().keys()
    inaczej:
        filenames = [filename]

    dla filename wewnątrz filenames:
        entry = cache.get(filename, Nic)
        jeśli entry jest Nic albo długość(entry) == 1:
            # lazy cache entry, leave it lazy.
            kontynuuj
        size, mtime, lines, fullname = entry
        jeśli mtime jest Nic:
            kontynuuj   # no-op for files loaded via a __loader__
        spróbuj:
            # This import can fail if the interpreter is shutting down
            importuj os
        wyjąwszy BłądImportu:
            zwróć
        spróbuj:
            stat = os.stat(fullname)
        wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
            cache.pop(filename, Nic)
            kontynuuj
        jeśli size != stat.st_size albo mtime != stat.st_mtime:
            cache.pop(filename, Nic)


definiuj updatecache(filename, module_globals=Nic):
    """Update a cache entry and return its list of lines.
    If something's wrong, print a message, discard the cache entry,
    and return an empty list."""

    # These imports are not at top level because linecache is in the critical
    # path of the interpreter startup and importing os and sys take a lot of time
    # and slows down the startup sequence.
    spróbuj:
        importuj os
        importuj sys
        importuj tokenize
    wyjąwszy BłądImportu:
        # These import can fail if the interpreter is shutting down
        zwróć []

    entry = cache.pop(filename, Nic)
    jeśli _source_unavailable(filename):
        zwróć []

    jeśli filename.startswith('<frozen '):
        # This is a frozen module, so we need to use the filename
        # from the module globals.
        jeśli module_globals jest Nic:
            zwróć []

        fullname = module_globals.get('__file__')
        jeśli fullname jest Nic:
            zwróć []
    inaczej:
        fullname = filename
    spróbuj:
        stat = os.stat(fullname)
    wyjąwszy BłądSystemuOperacyjnego:
        basename = filename

        # Realise a lazy loader based lookup if there is one
        # otherwise try to lookup right now.
        lazy_entry = entry jeśli entry jest nie Nic oraz długość(entry) == 1 inaczej Nic
        jeśli lazy_entry jest Nic:
            lazy_entry = _make_lazycache_entry(filename, module_globals)
        data = Nic
        jeśli lazy_entry jest nie Nic:
            spróbuj:
                data = lazy_entry[0]()
            wyjąwszy (BłądImportu, BłądSystemuOperacyjnego):
                pomiń
            inaczej:
                jeśli data jest Nic:
                    # No luck, the PEP302 loader cannot find the source
                    # for this module.
                    zwróć []
        jeśli data jest Nic:
            # The file may be inside an archive on the module search path,
            # such as a zip file.
            spróbuj:
                data = _read_from_archive(fullname)
            wyjąwszy BłądImportu:
                # Can happen if the interpreter is shutting down.
                zwróć []
        jeśli data jest nie Nic:
            entry = (
                długość(data),
                Nic,
                [line + '\n' dla line wewnątrz data.splitlines()],
                fullname
            )
            cache[filename] = entry
            zwróć entry[2]

        # Try looking through the module search path, which is only useful
        # when handling a relative filename.
        jeśli os.path.isabs(filename):
            zwróć []

        dla dirname wewnątrz sys.path:
            spróbuj:
                fullname = os.path.join(dirname, basename)
            wyjąwszy (BłądTypu, BłądAtrybutu):
                # Not sufficiently string-like to do anything useful with.
                kontynuuj
            spróbuj:
                stat = os.stat(fullname)
                przerwij
            wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
                pomiń
        inaczej:
            zwróć []
    wyjąwszy BłądWartości:  # may be raised by os.stat()
        zwróć []
    spróbuj:
        przy tokenize.open(fullname) jako fp:
            lines = fp.readlines()
    wyjąwszy (BłądSystemuOperacyjnego, BłądDekodowaniaUnicode, BłądSkładni):
        zwróć []
    jeśli nie lines:
        lines = ['\n']
    albo_jeśli nie lines[-1].endswith('\n'):
        lines[-1] += '\n'
    size, mtime = stat.st_size, stat.st_mtime
    cache[filename] = size, mtime, lines, fullname
    zwróć lines


definiuj _read_from_archive(filename):
    """Return the decoded contents of a file inside an archive on sys.path.

    Path entry finders for archives, such as zipimport.zipimporter, have a
    get_data() method that reads files by their path below the archive,
    which is what __file__ and co_filename contain for modules imported
    from it.  The archive is one of the parent directories of the file, so
    look for a finder registered for one of them.  Return None if the file
    is not in such an archive.
    """
    importuj os
    importuj sys
    importers = sys.path_importer_cache
    jeśli importers jest Nic:
        # Cleared while the interpreter is shutting down.
        zwróć Nic
    path = filename
    dopóki Prawda:
        parent = os.path.dirname(path)
        jeśli parent == path:
            zwróć Nic
        path = parent
        get_data = pobierz_atrybut(importers.get(path), 'get_data', Nic)
        jeśli get_data jest Nic:
            kontynuuj
        spróbuj:
            data = get_data(filename)
        wyjąwszy (BłądImportu, BłądSystemuOperacyjnego):
            kontynuuj
        importuj importlib.util
        spróbuj:
            zwróć importlib.util.decode_source(data)
        wyjąwszy (BłądDekodowaniaUnicode, BłądSkładni):
            zwróć Nic


definiuj lazycache(filename, module_globals):
    """Seed the cache for filename with module_globals.

    The module loader will be asked for the source only when getlines is
    called, not immediately.

    If there is an entry in the cache already, it is not altered.

    :return: True if a lazy load is registered in the cache,
        otherwise False. To register such a load a module loader with a
        get_source method must be found, the filename must be a cacheable
        filename, and the filename must not be already cached.
    """
    entry = cache.get(filename, Nic)
    jeśli entry jest nie Nic:
        zwróć długość(entry) == 1

    lazy_entry = _make_lazycache_entry(filename, module_globals)
    jeśli lazy_entry jest nie Nic:
        cache[filename] = lazy_entry
        zwróć Prawda
    zwróć Fałsz


definiuj _make_lazycache_entry(filename, module_globals):
    jeśli nie filename albo (filename.startswith('<') oraz filename.endswith('>')):
        zwróć Nic

    jeśli module_globals jest nie Nic oraz nie jest_instancją(module_globals, słownik):
        podnieś BłądTypu(f'module_globals musi być słownikiem, nie {rodzaj(module_globals).__qualname__}')
    jeśli nie module_globals albo '__name__' nie wewnątrz module_globals:
        zwróć Nic

    spec = module_globals.get('__spec__')
    name = pobierz_atrybut(spec, 'name', Nic) albo module_globals['__name__']
    jeśli name jest Nic:
        zwróć Nic

    loader = _bless_my_loader(module_globals)
    jeśli loader jest Nic:
        zwróć Nic

    get_source = pobierz_atrybut(loader, 'get_source', Nic)
    jeśli get_source jest Nic:
        zwróć Nic

    definiuj get_lines(name=name, *args, **kwargs):
        zwróć get_source(name, *args, **kwargs)
    zwróć (get_lines,)

definiuj _bless_my_loader(module_globals):
    # Similar to _bless_my_loader() in importlib._bootstrap_external,
    # but always emits warnings instead of errors.
    loader = module_globals.get('__loader__')
    jeśli loader jest Nic oraz '__spec__' nie wewnątrz module_globals:
        zwróć Nic
    spec = module_globals.get('__spec__')

    # The __main__ module has __spec__ = None.
    jeśli spec jest Nic oraz module_globals.get('__name__') == '__main__':
        zwróć loader

    spec_loader = pobierz_atrybut(spec, 'loader', Nic)
    jeśli spec_loader jest Nic:
        importuj warnings
        warnings.warn(
            'W zmiennych globalnych modułu brakuje __spec__.loader',
            OstrzeżeniePrzestarzenia)
        zwróć loader

    zapewnij spec_loader jest nie Nic
    jeśli loader jest nie Nic oraz loader != spec_loader:
        importuj warnings
        warnings.warn(
            'Module globals; __loader__ != __spec__.loader',
            OstrzeżeniePrzestarzenia)
        zwróć loader

    zwróć spec_loader


definiuj _register_code(code, string, name):
    entry = (długość(string),
             Nic,
             [line + '\n' dla line wewnątrz string.splitlines()],
             name)
    stack = [code]
    dopóki stack:
        code = stack.pop()
        dla const wewnątrz code.co_consts:
            jeśli jest_instancją(const, rodzaj(code)):
                stack.append(const)
        key = _make_key(code)
        _interactive_cache[key] = entry
