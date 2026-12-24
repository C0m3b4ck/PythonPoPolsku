""" Standard "encodings" Package

    Standard Python encoding modules are stored in this package
    directory.

    Codec modules must have names corresponding to normalized encoding
    names as defined in the normalize_encoding() function below, e.g.
    'utf-8' must be implemented by the module 'utf_8.py'.

    Each codec module must export the following interface:

    * getregentry() -> codecs.CodecInfo object
    The getregentry() API must return a CodecInfo object with encoder, decoder,
    incrementalencoder, incrementaldecoder, streamwriter and streamreader
    attributes which adhere to the Python Codec Interface Standard.

    In addition, a module may optionally also define the following
    APIs which are then used by the package's codec search function:

    * getaliases() -> sequence of encoding name strings to use as aliases

    Alias names returned by getaliases() must be normalized encoding
    names as defined by normalize_encoding().

Written by Marc-Andre Lemburg (mal@lemburg.com).

(c) Copyright CNRI, All Rights Reserved. NO WARRANTY.

"""

importuj codecs
importuj sys
od _codecs importuj _normalize_encoding
od . importuj aliases

_cache = {}
_MAXCACHE = 500
_unknown = '--unknown--'
_import_tail = ['*']
_aliases = aliases.aliases

klasa CodecRegistryError(BłądWyszukiwania, BłądSystemowy):
    pomiń

definiuj normalize_encoding(encoding):

    """ Normalize an encoding name.

        Normalization works as follows: all non-alphanumeric
        characters except the dot used for Python package names are
        collapsed and replaced with a single underscore, e.g. '  -;#'
        becomes '_'. Leading and trailing underscores are removed.

        Note that encoding names should be ASCII only.

    """
    jeśli jest_instancją(encoding, bajty):
        encoding = tekst(encoding, "ascii")

    jeśli nie encoding.isascii():
        importuj warnings
        warnings.warn(
            "Support for non-ascii encoding names will be removed in 3.17",
            OstrzeżeniePrzestarzenia, stacklevel=2)

    zwróć _normalize_encoding(encoding)

definiuj search_function(encoding):

    # Cache lookup
    entry = _cache.get(encoding, _unknown)
    jeśli entry jest nie _unknown:
        zwróć entry

    # Import the module:
    #
    # First try to find an alias for the normalized encoding
    # name and lookup the module using the aliased name, then try to
    # lookup the module using the standard import scheme, i.e. first
    # try in the encodings package, then at top-level.
    #
    norm_encoding = normalize_encoding(encoding)
    aliased_encoding = _aliases.get(norm_encoding) albo \
                       _aliases.get(norm_encoding.replace('.', '_'))
    jeśli aliased_encoding jest nie Nic:
        modnames = [aliased_encoding,
                    norm_encoding]
    inaczej:
        modnames = [norm_encoding]
    dla modname wewnątrz modnames:
        jeśli nie modname albo '.' wewnątrz modname:
            kontynuuj
        spróbuj:
            # Import is absolute to prevent the possibly malicious import of a
            # module with side-effects that is not in the 'encodings' package.
            mod = __import__('encodings.' + modname, fromlist=_import_tail,
                             level=0)
        wyjąwszy BłądImportu:
            # ImportError may occur because 'encodings.(modname)' does not exist,
            # or because it imports a name that does not exist (see mbcs and oem)
            pomiń
        inaczej:
            przerwij
    inaczej:
        mod = Nic

    spróbuj:
        getregentry = mod.getregentry
    wyjąwszy BłądAtrybutu:
        # Not a codec module
        mod = Nic

    jeśli mod jest Nic:
        # Cache misses
        jeśli długość(_cache) >= _MAXCACHE:
            _cache.clear()
        _cache[encoding] = Nic
        zwróć Nic

    # Now ask the module for the registry entry
    entry = getregentry()
    jeśli nie jest_instancją(entry, codecs.CodecInfo):
        jeśli nie 4 <= długość(entry) <= 7:
            podnieś CodecRegistryError('moduł "%s" (%s) nie powiódł się rejestracji'
                                     % (mod.__name__, mod.__file__))
        jeśli nie wywoływalny(entry[0]) albo nie wywoływalny(entry[1]) albo \
           (entry[2] jest nie Nic oraz nie wywoływalny(entry[2])) albo \
           (entry[3] jest nie Nic oraz nie wywoływalny(entry[3])) albo \
           (długość(entry) > 4 oraz entry[4] jest nie Nic oraz nie wywoływalny(entry[4])) albo \
           (długość(entry) > 5 oraz entry[5] jest nie Nic oraz nie wywoływalny(entry[5])):
            podnieś CodecRegistryError('niezgodne kodeki w module "%s" (%s)'
                                     % (mod.__name__, mod.__file__))
        jeśli długość(entry)<7 albo entry[6] jest Nic:
            entry += (Nic,)*(6-długość(entry)) + (mod.__name__.split(".", 1)[1],)
        entry = codecs.CodecInfo(*entry)

    # Cache the codec registry entry
    jeśli długość(_cache) >= _MAXCACHE:
        _cache.clear()
    _cache[encoding] = entry

    # Register its aliases (without overwriting previously registered
    # aliases)
    spróbuj:
        codecaliases = mod.getaliases()
    wyjąwszy BłądAtrybutu:
        pomiń
    inaczej:
        dla alias wewnątrz codecaliases:
            jeśli alias nie wewnątrz _aliases:
                _aliases[alias] = modname

    # Return the registry entry
    zwróć entry

# Register the search_function in the Python codec registry
codecs.register(search_function)

jeśli sys.platform == 'win32':
    od ._win_cp_codecs importuj create_win32_code_page_codec

    definiuj win32_code_page_search_function(encoding):
        encoding = encoding.lower()
        jeśli nie encoding.startswith('cp'):
            zwróć Nic
        spróbuj:
            cp = liczba_całkowita(encoding[2:])
        wyjąwszy BłądWartości:
            zwróć Nic
        # Test if the code page is supported
        spróbuj:
            codecs.code_page_encode(cp, 'x')
        wyjąwszy (BłądPrzepełnienia, BłądSystemuOperacyjnego):
            zwróć Nic

        zwróć create_win32_code_page_codec(cp)

    codecs.register(win32_code_page_search_function)
