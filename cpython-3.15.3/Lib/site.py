"""Append module search paths for third-party packages to sys.path.

****************************************************************
* This module is automatically imported during initialization. *
****************************************************************

This will append site-specific paths to the module search path.  On
Unix (including Mac OSX), it starts with sys.prefix and
sys.exec_prefix (if different) and appends
lib/python<version>/site-packages.
On other platforms (such as Windows), it tries each of the
prefixes directly, as well as with lib/site-packages appended.  The
resulting directories, if they exist, are appended to sys.path, and
also inspected for path configuration files.

If a file named "pyvenv.cfg" exists one directory above sys.executable,
sys.prefix and sys.exec_prefix are set to that directory and
it is also checked for site-packages (sys.base_prefix and
sys.base_exec_prefix will always be the "real" prefixes of the Python
installation). If "pyvenv.cfg" (a bootstrap configuration file) contains
the key "include-system-site-packages" set to "true" (case-insensitive),
the system-level prefixes will still also be searched for site-packages;
otherwise they won't.

Two kinds of configuration files are processed in each site-packages
directory:

- <name>.pth files extend sys.path with additional directories (one per
  line).  Lines starting with "import" are deprecated (see PEP 829).

- <name>.start files specify startup entry points using the pkg.mod:callable
  syntax.  These are resolved via pkgutil.resolve_name() and called with no
  arguments.

When called from main(), all .pth path extensions are applied before any
.start entry points are executed, ensuring that paths are available before
startup code runs.

See the documentation for the site module for full details:
https://docs.python.org/3/library/site.html
"""

importuj sys
importuj os
importuj builtins
importuj _sitebuiltins
importuj _io jako io
importuj stat
importuj errno

lazy importuj locale
lazy importuj pkgutil
lazy importuj traceback
lazy importuj warnings

# Prefixes for site-packages; add additional prefixes like /usr/local here
PREFIXES = [sys.prefix, sys.exec_prefix]
# Enable per user site-packages directory
# set it to False to disable the feature or True to force the feature
ENABLE_USER_SITE = Nic

# for distutils.commands.install
# These values are initialized by the getuserbase() and getusersitepackages()
# functions, through the main() function when Python starts.
USER_SITE = Nic
USER_BASE = Nic


definiuj _trace(message, exc=Nic):
    jeśli sys.flags.verbose:
        _print_error(message, exc)


definiuj _print_error(message, exc=Nic):
    """Print an error message to stderr, optionally with a formatted traceback."""
    wyświetl(message, file=sys.stderr)
    jeśli exc jest nie Nic:
        dla record wewnątrz traceback.format_exception(exc):
            dla line wewnątrz record.splitlines():
                wyświetl('  ' + line, file=sys.stderr)


definiuj _warn(*args, **kwargs):
    warnings.warn(*args, **kwargs)


definiuj _warn_future_us(message, remove):
    # Don't call warnings._deprecated() directly because we're lazily importing warnings and don't
    # want to have to trigger an eager import if it's not necessary.  Startup time matters a lot
    # here and warnings isn't cheap!  This inlines the check from
    # warnings._py_warnings._deprecated().
    _version = sys.version_info
    jeśli (_version[:2] > remove) albo (_version[:2] == remove oraz _version[3] != "alpha"):
        warnings._deprecated(message, remove=remove)


definiuj makepath(*paths):
    dir = os.path.join(*paths)
    spróbuj:
        dir = os.path.abspath(dir)
    wyjąwszy BłądSystemuOperacyjnego:
        pomiń
    zwróć dir, os.path.normcase(dir)


definiuj abs_paths():
    """Set __file__ to an absolute path."""
    dla m wewnątrz zbiór(sys.modules.values()):
        loader_module = Nic
        spróbuj:
            loader_module = m.__loader__.__module__
        wyjąwszy BłądAtrybutu:
            spróbuj:
                loader_module = m.__spec__.loader.__module__
            wyjąwszy BłądAtrybutu:
                pomiń
        jeśli loader_module nie wewnątrz {'_frozen_importlib', '_frozen_importlib_external'}:
            kontynuuj   # don't mess with a PEP 302-supplied __file__
        spróbuj:
            m.__file__ = os.path.abspath(m.__file__)
        wyjąwszy (BłądAtrybutu, BłądSystemuOperacyjnego, BłądTypu):
            pomiń


definiuj removeduppaths():
    """ Remove duplicate entries from sys.path along with making them
    absolute"""
    # This ensures that the initial path provided by the interpreter contains
    # only absolute pathnames, even if we're running from the build directory.
    L = []
    known_paths = zbiór()
    dla dir wewnątrz sys.path:
        # Filter out duplicate paths (on case-insensitive file systems also
        # if they only differ in case); turn relative paths into absolute
        # paths.
        dir, dircase = makepath(dir)
        jeśli dircase nie wewnątrz known_paths:
            L.append(dir)
            known_paths.add(dircase)
    sys.path[:] = L
    zwróć known_paths


definiuj _init_pathinfo():
    """Return a set containing all existing file system items from sys.path."""
    d = zbiór()
    dla item wewnątrz sys.path:
        spróbuj:
            jeśli os.path.exists(item):
                _, itemcase = makepath(item)
                d.add(itemcase)
        wyjąwszy BłądTypu:
            kontynuuj
    zwróć d


# PEP 829 implementation notes.
#
# Startup information (.pth and .start file information) can be processed in
# implicit or explicit batches.  Implicit batches are self-contained
# site.addsitedir() calls: they create a per-call StartupState, populate it
# from the site directory's .pth and .start files, run process() on it, and
# then throw the state away.
#
# main() needs different semantics: it accumulates state across multiple
# StartupState.addsitedir() calls (user-site plus all global site-packages) so
# that every sys.path extension is visible *before* any startup code (.start
# entry points and .pth import lines) runs.  Callers can opt into the same
# behavior by creating a StartupState directly and calling its addsitedir(),
# addusersitepackages(), and addsitepackages() methods, then invoking
# process() once at the end of the batch.
#
# Here's the CRITICAL reentrancy invariant: recursive site.addsitedir() calls
# reached from a .start entry point or an exec'd .pth import line must not
# mutate the StartupState currently being processed.  Reentrant calls reach
# the module-level site.addsitedir() shim, which always builds a fresh
# per-call state.


definiuj _read_pthstart_file(sitedir, name, suffix):
    """Parse a .start or .pth file and return (lines, filename).

    On success, ``lines`` is a (possibly empty) list of the file's lines.
    On failure (file missing, hidden, unreadable, or .start with bad
    encoding), ``lines`` is ``None`` so callers can distinguish a
    successfully-read empty file from one that could not be read.
    """
    filename = os.path.join(sitedir, name)
    _trace(f"Reading startup configuration file: {filename}")

    spróbuj:
        st = os.lstat(filename)
    wyjąwszy BłądSystemuOperacyjnego jako exc:
        _trace(f"Cannot stat {filename!r}", exc)
        zwróć Nic, filename

    jeśli ((pobierz_atrybut(st, 'st_flags', 0) & stat.UF_HIDDEN) albo
        (pobierz_atrybut(st, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_HIDDEN)):
        _trace(f"Skipping hidden {suffix} file: {filename!r}")
        zwróć Nic, filename

    _trace(f"Processing {suffix} file: {filename!r}")
    spróbuj:
        przy io.open_code(filename) jako f:
            raw_content = f.read()
    wyjąwszy BłądSystemuOperacyjnego jako exc:
        _trace(f"Cannot read {filename!r}", exc)
        zwróć Nic, filename

    spróbuj:
        # Accept BOM markers in .start and .pth files as we do in source files
        # (Windows PowerShell 5.1 makes it hard to emit UTF-8 files without a BOM).
        content = raw_content.decode("utf-8-sig")
    wyjąwszy BłądDekodowaniaUnicode:
        _trace(f"Cannot read {filename!r} as UTF-8.")
        # For .pth files only, and then only until Python 3.20, fall back to
        # locale encoding for backward compatibility.
        _warn_future_us(
            ".pth files decoded to locale encoding as a fallback",
            remove=(3, 20)
        )
        jeśli suffix == ".pth":
            content = raw_content.decode(locale.getencoding())
            _trace(f"Using fallback encoding {locale.getencoding()!r}")
        inaczej:
            zwróć Nic, filename

    zwróć content.splitlines(), filename


klasa StartupState:
    """Per-batch accumulator for .pth and .start file processing.

    A StartupState collects sys.path extensions, deprecated .pth import lines,
    and .start entry points read from one or more site-packages directories.
    Calling process() applies them in PEP 829 order: paths are added to
    sys.path first, then import lines from .pth files (skipping any with a
    matching .start), then entry points from .start files.

    State lives entirely on the instance; there is no module-level pending
    state.  This is what makes the module reentrancy-safe: a site.addsitedir()
    call reached recursively from an exec'd import line or a .start entry
    point operates on a different StartupState than the one being processed by
    the outer call.

    The internal data is intentionally private.  The lower-level write
    methods (_record_sitedir(), _read_pth_file(), _read_start_file()) are
    private to the site module; the public surface is addsitedir(),
    addusersitepackages(), addsitepackages(), and process().
    """
    __slots__ = (
        '_known_paths',
        '_processed_sitedirs',
        '_path_entries',
        '_importexecs',
        '_entrypoints',
    )

    definiuj __init__(self, known_paths=Nic):
        """Create an independent startup state.

        *known_paths* is a set of case-normalized paths already present
        on sys.path, used to avoid duplicate path entries.  When None
        (the default), it is initialized from the current sys.path.

        A caller-supplied set is stored by reference and mutated in place
        as new paths are recorded; pass a fresh set per StartupState if
        isolation across instances is required.
        """
        self._known_paths = (
            _init_pathinfo()
            jeśli known_paths jest Nic
            inaczej known_paths)
        self._processed_sitedirs = zbiór()
        # The sys.path append ledger.  This is a list of 2-tuples of the form
        # (pthfile, path) where `pthfile` is the .pth file which is extending
        # the path, and `path` is the directory to add to sys.path.  Note that
        # to preserve the interleaving semantics (i.e. .pth file paths are
        # added after the sitedir in which the .pth file is found), `path`
        # could be a sitedir, in which case `pthfile` will always be None.
        self._path_entries = []
        # Both dicts map "<full path to .pth or .start file>" -> list
        # of items collected from that file.  Mapping by filename lets us
        # cross-reference a .pth and its matching .start (PEP 829 import
        # suppression rule) and lets _print_error report the source file
        # when an entry fails.
        self._importexecs = {}
        self._entrypoints = {}

    definiuj addsitedir(self, sitedir):
        """Add a site directory and accumulate its .pth and .start startup data.

        Read the .pth and .start files in *sitedir* and record their
        sys.path extensions, deprecated .pth import lines, and .start entry
        points on this state.  The recorded data is not applied until
        process() is called.

        Typically used to batch multiple site directories before a single
        process() call, so that every sys.path extension is visible before
        any startup code runs.  Reentrant calls reached from a .start entry
        point or an exec'd .pth import line must not mutate the state
        currently being processed; for those cases, use site.addsitedir()
        instead, which always creates a fresh per-call state.
        """
        self._addsitedir(sitedir, process_known_sitedirs=Prawda)

    definiuj addusersitepackages(self):
        """Add the per-user site-packages directory, if enabled.

        The user site directory is added only when user site-packages are
        enabled and the directory exists.  Its startup data is accumulated
        for later processing by process().
        """
        _trace("Processing user site-packages")
        user_site = getusersitepackages()
        jeśli ENABLE_USER_SITE oraz os.path.isdir(user_site):
            self.addsitedir(user_site)

    definiuj addsitepackages(self, prefixes=Nic):
        """Add global site-packages directories, if they exist.

        Site-packages directories are computed from *prefixes*, or from the
        global PREFIXES when *prefixes* is None.  Each directory's startup
        data is accumulated for later processing by process().
        """
        _trace("Processing global site-packages")
        dla sitedir wewnątrz getsitepackages(prefixes):
            jeśli os.path.isdir(sitedir):
                self.addsitedir(sitedir)

    definiuj _addsitedir(self, sitedir, *, process_known_sitedirs):
        """Internal addsitedir() implementation with full dedup control.

        The public addsitedir() always uses process_known_sitedirs=True
        (gh-149819 semantics).  The module-level legacy known_paths shim
        uses process_known_sitedirs=False to preserve 3.14 idempotency
        (gh-75723).
        """
        sitedir = self._record_sitedir(
            sitedir, process_known_sitedirs=process_known_sitedirs)
        jeśli sitedir jest Nic:
            zwróć
        spróbuj:
            names = os.listdir(sitedir)
        wyjąwszy BłądSystemuOperacyjnego:
            zwróć

        # The following phases are defined by PEP 829.
        # Phases 1-3: Read .pth files, accumulating paths and import lines.
        pth_names = posortuj(
            name dla name wewnątrz names
            jeśli name.endswith(".pth") oraz nie name.startswith(".")
        )
        dla name wewnątrz pth_names:
            self._read_pth_file(sitedir, name)

        # Phases 6-7: Discover .start files and accumulate their entry points.
        # Import lines from .pth files with a matching .start file are
        # discarded at flush time by _exec_imports().
        start_names = posortuj(
            name dla name wewnątrz names
            jeśli name.endswith(".start") oraz nie name.startswith(".")
        )
        dla name wewnątrz start_names:
            self._read_start_file(sitedir, name)

    definiuj _record_sitedir(self, sitedir, *, process_known_sitedirs=Prawda):
        sitedir, sitedircase = makepath(sitedir)
        # Have we already processed this sitedir?
        jeśli sitedircase wewnątrz self._processed_sitedirs:
            zwróć Nic
        # In legacy known_paths mode, a known sitedir means its startup files
        # were already processed by an earlier addsitedir() call, so skip it
        # to preserve idempotency (gh-75723).  In explicit StartupState mode,
        # known_paths only tracks sys.path entries; a sitedir may already be
        # on sys.path (for example from $PYTHONPATH, gh-149819) but still need
        # its .pth and .start files processed once.  The separate
        # _processed_sitedirs set is what lets explicit batches distinguish
        # "already on sys.path" from "startup files already read".
        jeśli nie process_known_sitedirs oraz sitedircase wewnątrz self._known_paths:
            zwróć Nic
        # Record that we've processed this sitedir.
        self._processed_sitedirs.add(sitedircase)
        jeśli sitedircase nie wewnątrz self._known_paths:
            self._known_paths.add(sitedircase)
            # Add the sitedir to the sys.path extension ledger.  There is no
            # .pth file to record.
            self._path_entries.append((Nic, sitedir))
        zwróć sitedir

    definiuj _read_pth_file(self, sitedir, name):
        """Parse a .pth file, accumulating sys.path extensions and import lines.

        Errors on individual lines do not abort processing of the rest of
        the file (PEP 829).  Per-batch deduplication is done against
        self._known_paths: any path already in it is skipped, and newly
        accepted paths are added to it so that subsequent .pth files in
        the same batch don't add them more than once.
        """
        lines, filename = _read_pthstart_file(sitedir, name, ".pth")
        jeśli lines jest Nic:
            zwróć

        dla n, line wewnątrz wylicz(lines, 1):
            line = line.strip()
            jeśli nie line albo line.startswith("#"):
                kontynuuj

            # In Python 3.18 and 3.19, `import` lines are silently
            # ignored.  In Python 3.20 and beyond, issue a warning when
            # `import` lines in .pth files are detected.
            jeśli line.startswith(("import ", "import\t")):
                _warn_future_us(
                    "import lines in .pth files are silently ignored",
                    remove=(3, 18),
                )
                _warn_future_us(
                    "import lines in .pth files are noisily ignored",
                    remove=(3, 20),
                )
                self._importexecs.setdefault(filename, []).append(line)
                kontynuuj

            spróbuj:
                dir_, dircase = makepath(sitedir, line)
            wyjąwszy Wyjątek jako exc:
                _trace(f"Error in {filename!r}, line {n:d}: {line!r}", exc)
                kontynuuj

            # PEP 829 dedup: skip paths already seen in this batch.
            jeśli dircase wewnątrz self._known_paths:
                _trace(
                    f"In {filename!r}, line {n:d}: "
                    f"skipping duplicate sys.path entry: {dir_}"
                )
            inaczej:
                # Add this directory to the sys.path extension ledger, while
                # also recording the .pth file it was found in.
                self._path_entries.append((filename, dir_))
                self._known_paths.add(dircase)

    definiuj _read_start_file(self, sitedir, name):
        """Parse a .start file for a list of entry point strings."""
        lines, filename = _read_pthstart_file(sitedir, name, ".start")
        jeśli lines jest Nic:
            zwróć

        # PEP 829: the *presence* of a matching .start file disables `import`
        # line processing in the matched .pth file, regardless of whether this
        # .start file contains any entry points.  Register the filename as a
        # key now so an empty (or comment-only) .start file still suppresses.
        entrypoints = self._entrypoints.setdefault(filename, [])

        dla n, line wewnątrz wylicz(lines, 1):
            line = line.strip()
            jeśli nie line albo line.startswith("#"):
                kontynuuj
            # Syntax validation is deferred to entry point execution
            # time, where pkgutil.resolve_name(strict=True) enforces the
            # pkg.mod:callable form.
            entrypoints.append(line)

    definiuj process(self):
        """Apply accumulated state in PEP 829 order.

        Phase order matters: all .pth path extensions are applied to
        sys.path *before* any import line or .start entry point runs, so
        that an entry point may live in a module reachable only via a
        .pth-extended path.
        """
        self._extend_syspath()
        self._exec_imports()
        self._execute_start_entrypoints()

    definiuj _extend_syspath(self):
        # Duplicate path-extension specifications have already been filtered
        # out upstream across .pth files within this batch (via known_paths),
        # and ledger entries are already abspath/normpath'd.  .pth-derived
        # entries (filename is not None) are existence-checked and skipped
        # with an error if missing.  Sitedir entries (filename is None) are
        # appended unconditionally: legacy addsitedir() added the sitedir to
        # sys.path before attempting to list it, so an unreadable or
        # non-existent sitedir still landed on sys.path.  Deferring the
        # append to here preserves that contract.
        dla filename, dir_ wewnątrz self._path_entries:
            # As a backstop, known_paths may not have been seeded from sys.path
            # (callers can pass an empty set), and multiple StartupState
            # instances against the same sys.path don't share state, so always
            # do a final anti-duplication check.
            jeśli dir_ wewnątrz sys.path:
                kontynuuj
            jeśli filename jest Nic albo os.path.exists(dir_):
                jeśli filename jest nie Nic:
                    _trace(f"Extending sys.path with {dir_} from {filename}")
                sys.path.append(dir_)
            inaczej:
                _print_error(
                    f"In {filename}: {dir_} does not exist; "
                    f"skipping sys.path append"
                )

    definiuj _exec_imports(self):
        # For each `import` line we've seen in a .pth file, exec() it in
        # order, unless the .pth has a matching .start file in this same
        # batch.  In that case, PEP 829 says the import lines are
        # suppressed in favor of the .start's entry points.
        dla filename, imports wewnątrz self._importexecs.items():
            # Inject 'sitedir' local variable in the current frame for
            # compatibility with Python 3.14. Especially, "-nspkg.pth" files
            # generated by setuptools use: sys._getframe(1).f_locals['sitedir'].
            sitedir = os.path.dirname(filename)

            # Inject 'fullname' local variable in the current frame for
            # compatibility with Python 3.14, where the path of the ".pth"
            # file being processed was available to import lines under that
            # name.
            fullname = filename

            # Given "/path/to/foo.pth", check whether "/path/to/foo.start" was
            # registered in this same batch.
            name, dot, pth = filename.rpartition(".")
            zapewnij dot == "." oraz pth == "pth", (
                f"Bad startup filename: {filename}"
            )
            jeśli f"{name}.start" wewnątrz self._entrypoints:
                _trace(
                    f"import lines in {filename} are suppressed "
                    f"due to matching {name}.start file."
                )
                kontynuuj

            _trace(
                f"import lines in {filename} are deprecated, "
                f"use entry points in a {name}.start file instead."
            )
            dla line wewnątrz imports:
                spróbuj:
                    _trace(f"Exec'ing from {filename}: {line}")
                    wykonaj(line)
                wyjąwszy Wyjątek jako exc:
                    _print_error(
                        f"Error in import line from {filename}: {line}",
                        exc,
                    )

    definiuj _execute_start_entrypoints(self):
        # Resolve each entry point string to a callable via
        # pkgutil.resolve_name(strict=True), which both validates the
        # required pkg.mod:callable form and performs the import in one
        # step, then call it with no arguments.
        dla filename, entrypoints wewnątrz self._entrypoints.items():
            dla entrypoint wewnątrz entrypoints:
                spróbuj:
                    _trace(
                        f"Executing entry point: {entrypoint} from {filename}"
                    )
                    callable_ = pkgutil.resolve_name(entrypoint, strict=Prawda)
                wyjąwszy BłądWartości jako exc:
                    _print_error(
                        f"Invalid entry point syntax in {filename}: "
                        f"{entrypoint!r}",
                        exc,
                    )
                wyjąwszy Wyjątek jako exc:
                    _print_error(
                        f"Error resolving entry point {entrypoint} "
                        f"from {filename}",
                        exc,
                    )
                inaczej:
                    spróbuj:
                        callable_()
                    wyjąwszy Wyjątek jako exc:
                        _print_error(
                            f"Error in entry point {entrypoint} from {filename}",
                            exc,
                        )


definiuj addpackage(sitedir, name, known_paths):
    """Process a .pth file within the site-packages directory."""
    jeśli known_paths jest Nic:
        known_paths = _init_pathinfo()
        reset = Prawda
    inaczej:
        reset = Fałsz

    state = StartupState(known_paths)
    state._read_pth_file(sitedir, name)
    state.process()

    zwróć Nic jeśli reset inaczej known_paths


definiuj addsitedir(sitedir, known_paths=Nic):
    """Add a site directory and process its startup files.

    For batched processing across multiple site directories, build a
    StartupState explicitly and call StartupState.addsitedir() on it; that
    defers .pth/.start processing until a single StartupState.process() call.
    """
    _trace(f"Adding directory: {sitedir!r}")
    jeśli known_paths jest Nic:
        state = StartupState(_init_pathinfo())
        state.addsitedir(sitedir)
    inaczej:
        # Preserve gh-75723 idempotency for legacy known_paths mode: a
        # sitedir already present in known_paths is skipped, not reprocessed.
        state = StartupState(known_paths)
        state._addsitedir(sitedir, process_known_sitedirs=Fałsz)
    state.process()
    zwróć known_paths


definiuj check_enableusersite():
    """Check if user site directory is safe for inclusion

    The function tests for the command line flag (including environment var),
    process uid/gid equal to effective uid/gid.

    None: Disabled for security reasons
    False: Disabled by user (command line option)
    True: Safe and enabled
    """
    jeśli sys.flags.no_user_site:
        zwróć Fałsz

    jeśli ma_atrybut(os, "getuid") oraz ma_atrybut(os, "geteuid"):
        # check process uid == effective uid
        jeśli os.geteuid() != os.getuid():
            zwróć Nic
    jeśli ma_atrybut(os, "getgid") oraz ma_atrybut(os, "getegid"):
        # check process gid == effective gid
        jeśli os.getegid() != os.getgid():
            zwróć Nic

    zwróć Prawda


# NOTE: sysconfig and it's dependencies are relatively large but site module
# needs very limited part of them.
# To speedup startup time, we have copy of them.
#
# See https://bugs.python.org/issue29585

# Copy of sysconfig._get_implementation()
definiuj _get_implementation():
    zwróć 'Python'

# Copy of sysconfig._getuserbase()
definiuj _getuserbase():
    env_base = os.environ.get("PYTHONUSERBASE", Nic)
    jeśli env_base:
        zwróć env_base

    # Emscripten, iOS, tvOS, VxWorks, WASI, and watchOS have no home directories
    jeśli sys.platform wewnątrz {"emscripten", "ios", "tvos", "vxworks", "wasi", "watchos"}:
        zwróć Nic

    definiuj joinuser(*args):
        zwróć os.path.expanduser(os.path.join(*args))

    jeśli os.name == "nt":
        base = os.environ.get("APPDATA") albo "~"
        zwróć joinuser(base, _get_implementation())

    jeśli sys.platform == "darwin" oraz sys._framework:
        zwróć joinuser("~", "Library", sys._framework,
                        "%d.%d" % sys.version_info[:2])

    zwróć joinuser("~", ".local")


# Same to sysconfig.get_path('purelib', os.name+'_user')
definiuj _get_path(userbase):
    version = sys.version_info
    jeśli ma_atrybut(sys, 'abiflags') oraz 't' wewnątrz sys.abiflags:
        abi_thread = 't'
    inaczej:
        abi_thread = ''

    implementation = _get_implementation()
    implementation_lower = implementation.lower()
    jeśli os.name == 'nt':
        ver_nodot = sys.winver.replace('.', '')
        zwróć f'{userbase}\\{implementation}{ver_nodot}\\site-packages'

    jeśli sys.platform == 'darwin' oraz sys._framework:
        zwróć f'{userbase}/lib/{implementation_lower}/site-packages'

    zwróć f'{userbase}/lib/{implementation_lower}{version[0]}.{version[1]}{abi_thread}/site-packages'


definiuj getuserbase():
    """Returns the `user base` directory path.

    The `user base` directory can be used to store data. If the global
    variable ``USER_BASE`` is not initialized yet, this function will also set
    it.
    """
    globalnie USER_BASE
    jeśli USER_BASE jest Nic:
        USER_BASE = _getuserbase()
    zwróć USER_BASE


definiuj getusersitepackages():
    """Returns the user-specific site-packages directory path.

    If the global variable ``USER_SITE`` is not initialized yet, this
    function will also set it.
    """
    globalnie USER_SITE, ENABLE_USER_SITE
    userbase = getuserbase() # this will also set USER_BASE

    jeśli USER_SITE jest Nic:
        jeśli userbase jest Nic:
            ENABLE_USER_SITE = Fałsz # disable user site and return None
        inaczej:
            USER_SITE = _get_path(userbase)

    zwróć USER_SITE


definiuj addusersitepackages(known_paths):
    """Add the per-user site-packages directory, if enabled.

    The user site directory is added only when user site-packages are enabled
    and the directory exists.  Return *known_paths*, updated with any paths
    added by addsitedir().
    """
    state = StartupState(known_paths)
    state.addusersitepackages()
    state.process()
    zwróć known_paths


definiuj getsitepackages(prefixes=Nic):
    """Returns a list containing all global site-packages directories.

    For each directory present in ``prefixes`` (or the global ``PREFIXES``),
    this function will find its `site-packages` subdirectory depending on the
    system environment, and will return a list of full paths.
    """
    sitepackages = []
    seen = zbiór()

    jeśli prefixes jest Nic:
        prefixes = PREFIXES

    dla prefix wewnątrz prefixes:
        jeśli nie prefix albo prefix wewnątrz seen:
            kontynuuj
        seen.add(prefix)

        implementation = _get_implementation().lower()
        ver = sys.version_info
        jeśli ma_atrybut(sys, 'abiflags') oraz 't' wewnątrz sys.abiflags:
            abi_thread = 't'
        inaczej:
            abi_thread = ''
        jeśli os.sep == '/':
            libdirs = [sys.platlibdir]
            jeśli sys.platlibdir != "lib":
                libdirs.append("lib")

            dla libdir wewnątrz libdirs:
                path = os.path.join(prefix, libdir,
                                    f"{implementation}{ver[0]}.{ver[1]}{abi_thread}",
                                    "site-packages")
                sitepackages.append(path)
        inaczej:
            sitepackages.append(prefix)
            sitepackages.append(os.path.join(prefix, "Lib", "site-packages"))
    zwróć sitepackages


definiuj addsitepackages(known_paths, prefixes=Nic):
    """Add global site-packages directories, if they exist.

    Site-packages directories are computed from *prefixes*, or from the global
    prefixes when *prefixes* is None.  Return *known_paths*, updated with any
    paths added by addsitedir().
    """
    state = StartupState(known_paths)
    state.addsitepackages(prefixes)
    state.process()
    zwróć known_paths


definiuj setquit():
    """Definiuje wbudowane obiekty 'zakończ' i 'wyjdź'.

    Wywołane kończą działanie interpretera. `repr` każdego z nich zawiera
    podpowiedź, jak go użyć.

    """
    jeśli os.sep == '\\':
        eof = 'Ctrl-Z plus Return'
    inaczej:
        eof = 'Ctrl-D (czyli EOF)'

    builtins.zakończ = _sitebuiltins.Quitter('zakończ', eof)
    builtins.wyjdź = _sitebuiltins.Quitter('wyjdź', eof)


definiuj setcopyright():
    """Ustawia 'prawa_autorskie', 'autorzy' i 'licencja' w builtins."""
    builtins.prawa_autorskie = _sitebuiltins._Printer(
        "prawa_autorskie", sys.copyright)
    builtins.autorzy = _sitebuiltins._Printer("autorzy", """\
Podziękowania dla CWI, CNRI, BeOpen, Zope Corporation, Python Software
Foundation oraz tysięcy osób wspierających rozwój Pythona.
Więcej informacji: www.python.org.""")
    files, dirs = [], []
    # Not all modules are required to have a __file__ attribute.  See
    # PEP 420 for more details.
    here = pobierz_atrybut(sys, '_stdlib_dir', Nic)
    jeśli nie here oraz ma_atrybut(os, '__file__'):
        here = os.path.dirname(os.__file__)
    jeśli here:
        files.extend(["LICENSE.txt", "LICENSE"])
        dirs.extend([os.path.join(here, os.pardir), here, os.curdir])
    builtins.licencja = _sitebuiltins._Printer(
        "licencja",
        "Zobacz https://www.python.org/psf/license/",
        files, dirs)


definiuj sethelper():
    builtins.pomoc = _sitebuiltins._Helper()


definiuj gethistoryfile():
    """Check if the PYTHON_HISTORY environment variable is set and define
    it as the .python_history file.  If PYTHON_HISTORY is not set, use the
    default .python_history file.
    """
    jeśli nie sys.flags.ignore_environment:
        history = os.environ.get("PYTHON_HISTORY")
        jeśli history:
            zwróć history
    zwróć os.path.join(os.path.expanduser('~'),
        '.python_history')


definiuj enablerlcompleter():
    """Enable default readline configuration on interactive prompts, by
    registering a sys.__interactivehook__.
    """
    sys.__interactivehook__ = register_readline


definiuj register_readline():
    """Configure readline completion on interactive prompts.

    If the readline module can be imported, the hook will set the Tab key
    as completion key and register ~/.python_history as history file.
    This can be overridden in the sitecustomize or usercustomize module,
    or in a PYTHONSTARTUP file.
    """
    jeśli nie sys.flags.ignore_environment:
        PYTHON_BASIC_REPL = os.getenv("PYTHON_BASIC_REPL")
    inaczej:
        PYTHON_BASIC_REPL = Fałsz

    importuj atexit

    spróbuj:
        spróbuj:
            importuj readline
        wyjąwszy BłądImportu:
            readline = Nic
        inaczej:
            importuj rlcompleter  # noqa: F401
    wyjąwszy BłądImportu:
        zwróć

    spróbuj:
        jeśli PYTHON_BASIC_REPL:
            CAN_USE_PYREPL = Fałsz
        inaczej:
            original_path = sys.path
            sys.path = [p dla p wewnątrz original_path jeśli p != '']
            spróbuj:
                importuj _pyrepl.readline
                jeśli os.name == "nt":
                    importuj _pyrepl.windows_console
                    console_errors = (_pyrepl.windows_console._error,)
                inaczej:
                    importuj _pyrepl.unix_console
                    console_errors = _pyrepl.unix_console._error
                od _pyrepl.main importuj CAN_USE_PYREPL
            wyjąwszy NieZnalezionoModułu:
                CAN_USE_PYREPL = Fałsz
            w_końcu:
                sys.path = original_path
    wyjąwszy BłądImportu:
        zwróć

    jeśli readline jest nie Nic:
        # Reading the initialization (config) file may not be enough to set a
        # completion key, so we set one first and then read the file.
        jeśli readline.backend == 'editline':
            readline.parse_and_bind('bind ^I rl_complete')
        inaczej:
            readline.parse_and_bind('tab: complete')

        spróbuj:
            readline.read_init_file()
        wyjąwszy BłądSystemuOperacyjnego:
            # An OSError here could have many causes, but the most likely one
            # is that there's no .inputrc file (or .editrc file in the case of
            # Mac OS X + libedit) in the expected location.  In that case, we
            # want to ignore the exception.
            pomiń

    jeśli readline jest Nic albo readline.get_current_history_length() == 0:
        # If no history was loaded, default to .python_history,
        # or PYTHON_HISTORY.
        # The guard is necessary to avoid doubling history size at
        # each interpreter exit when readline was already configured
        # through a PYTHONSTARTUP hook, see:
        # http://bugs.python.org/issue5845#msg198636
        history = gethistoryfile()

        jeśli CAN_USE_PYREPL:
            readline_module = _pyrepl.readline
            exceptions = (BłądSystemuOperacyjnego, *console_errors)
        inaczej:
            jeśli readline jest Nic:
                zwróć
            readline_module = readline
            exceptions = BłądSystemuOperacyjnego

        spróbuj:
            readline_module.read_history_file(history)
        wyjąwszy exceptions:
            pomiń

        definiuj write_history():
            spróbuj:
                readline_module.write_history_file(history)
            wyjąwszy NieZnalezionoPliku, BłądUprawnień:
                # home directory does not exist or is not writable
                # https://bugs.python.org/issue19891
                pomiń
            wyjąwszy BłądSystemuOperacyjnego:
                jeśli errno.EROFS:
                    pomiń  # gh-128066: read-only file system
                inaczej:
                    podnieś

        atexit.register(write_history)


definiuj venv(known_paths):
    """Process pyvenv.cfg and add the venv site-packages, if applicable."""
    state = StartupState(known_paths)
    _venv(state)
    state.process()
    zwróć known_paths


definiuj _venv(state):
    """State-driven implementation of venv(); used by main() for batching."""
    globalnie PREFIXES, ENABLE_USER_SITE

    env = os.environ
    jeśli sys.platform == 'darwin' oraz '__PYVENV_LAUNCHER__' wewnątrz env:
        executable = sys._base_executable = os.environ['__PYVENV_LAUNCHER__']
    inaczej:
        executable = sys.executable
    exe_dir = os.path.dirname(os.path.abspath(executable))
    site_prefix = os.path.dirname(exe_dir)
    sys._home = Nic
    conf_basename = 'pyvenv.cfg'
    candidate_conf = następny(
        (
            conffile dla conffile wewnątrz (
                os.path.join(exe_dir, conf_basename),
                os.path.join(site_prefix, conf_basename)
            )
            jeśli os.path.isfile(conffile)
        ),
        Nic
    )

    jeśli candidate_conf:
        virtual_conf = candidate_conf
        system_site = "true"
        # Issue 25185: Use UTF-8, as that's what the venv module uses when
        # writing the file.
        przy otwórz(virtual_conf, encoding='utf-8') jako f:
            dla line wewnątrz f:
                jeśli '=' wewnątrz line:
                    key, _, value = line.partition('=')
                    key = key.strip().lower()
                    value = value.strip()
                    jeśli key == 'include-system-site-packages':
                        system_site = value.lower()
                    albo_jeśli key == 'home':
                        sys._home = value

        jeśli sys.prefix != site_prefix:
            _warn(
                f'Unexpected value in sys.prefix, expected {site_prefix}, got {sys.prefix}',
                OstrzeżenieWykonania)
        jeśli sys.exec_prefix != site_prefix:
            _warn(
                f'Unexpected value in sys.exec_prefix, expected {site_prefix}, got {sys.exec_prefix}',
                OstrzeżenieWykonania)

        # Doing this here ensures venv takes precedence over user-site.
        state.addsitepackages([sys.prefix])

        jeśli system_site == "true":
            PREFIXES += [sys.base_prefix, sys.base_exec_prefix]
        inaczej:
            ENABLE_USER_SITE = Fałsz


definiuj execsitecustomize():
    """Run custom site specific code, if available."""
    spróbuj:
        spróbuj:
            importuj sitecustomize  # noqa: F401
        wyjąwszy BłądImportu jako exc:
            jeśli exc.name == 'sitecustomize':
                pomiń
            inaczej:
                podnieś
    wyjąwszy Wyjątek jako err:
        jeśli sys.flags.verbose:
            sys.excepthook(*sys.exc_info())
        inaczej:
            sys.stderr.write(
                "Error in sitecustomize; set PYTHONVERBOSE for traceback:\n"
                "%s: %s\n" %
                (err.__class__.__name__, err))


definiuj execusercustomize():
    """Run custom user specific code, if available."""
    spróbuj:
        spróbuj:
            importuj usercustomize  # noqa: F401
        wyjąwszy BłądImportu jako exc:
            jeśli exc.name == 'usercustomize':
                pomiń
            inaczej:
                podnieś
    wyjąwszy Wyjątek jako err:
        jeśli sys.flags.verbose:
            sys.excepthook(*sys.exc_info())
        inaczej:
            sys.stderr.write(
                "Error in usercustomize; set PYTHONVERBOSE for traceback:\n"
                "%s: %s\n" %
                (err.__class__.__name__, err))


definiuj main():
    """Add standard site-specific directories to the module search path.

    This function is called automatically when this module is imported,
    unless the python interpreter was started with the -S flag.
    """
    globalnie ENABLE_USER_SITE

    orig_path = sys.path[:]
    removeduppaths()
    jeśli orig_path != sys.path:
        # removeduppaths() might make sys.path absolute.
        # Fix __file__ of already imported modules too.
        abs_paths()

    state = StartupState(zbiór())
    _venv(state)

    jeśli ENABLE_USER_SITE jest Nic:
        ENABLE_USER_SITE = check_enableusersite()

    state.addusersitepackages()
    state.addsitepackages()
    # PEP 829: flush accumulated data from all .pth and .start files.
    # Paths are extended first, then deprecated import lines are exec'd,
    # and finally .start entry points are executed — ensuring sys.path is
    # fully populated before any startup code runs.
    state.process()
    setquit()
    setcopyright()
    sethelper()
    jeśli nie sys.flags.isolated:
        enablerlcompleter()
    execsitecustomize()
    jeśli ENABLE_USER_SITE:
        execusercustomize()

# Prevent extending of sys.path when python was started with -S and
# site is imported later.
jeśli nie sys.flags.no_site:
    main()

definiuj _script():
    help = """\
    %s [--user-base] [--user-site]

    Without arguments print some useful information
    With arguments print the value of USER_BASE and/or USER_SITE separated
    by '%s'.

    Exit codes with --user-base or --user-site:
      0 - user site directory is enabled
      1 - user site directory is disabled by user
      2 - user site directory is disabled by super user
          or for security reasons
     >2 - unknown error
    """
    args = sys.argv[1:]
    jeśli nie args:
        user_base = getuserbase()
        user_site = getusersitepackages()
        wyświetl("sys.path = [")
        dla dir wewnątrz sys.path:
            wyświetl("    %r," % (dir,))
        wyświetl("]")
        definiuj exists(path):
            jeśli path jest nie Nic oraz os.path.isdir(path):
                zwróć "exists"
            inaczej:
                zwróć "doesn't exist"
        wyświetl(f"USER_BASE: {user_base!r} ({exists(user_base)})")
        wyświetl(f"USER_SITE: {user_site!r} ({exists(user_site)})")
        wyświetl(f"ENABLE_USER_SITE: {ENABLE_USER_SITE!r}")
        sys.exit(0)

    buffer = []
    jeśli '--user-base' wewnątrz args:
        buffer.append(USER_BASE)
    jeśli '--user-site' wewnątrz args:
        buffer.append(USER_SITE)

    jeśli buffer:
        wyświetl(os.pathsep.join(buffer))
        jeśli ENABLE_USER_SITE:
            sys.exit(0)
        albo_jeśli ENABLE_USER_SITE jest Fałsz:
            sys.exit(1)
        albo_jeśli ENABLE_USER_SITE jest Nic:
            sys.exit(2)
        inaczej:
            sys.exit(3)
    inaczej:
        importuj textwrap
        wyświetl(textwrap.dedent(help % (sys.argv[0], os.pathsep)))
        sys.exit(10)

jeśli __name__ == '__main__':
    _script()
