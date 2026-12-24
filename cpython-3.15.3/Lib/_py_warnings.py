"""Python part of the warnings subsystem."""

importuj sys
importuj _contextvars
importuj _thread


__all__ = ["warn", "warn_explicit", "showwarning",
           "formatwarning", "filterwarnings", "simplefilter",
           "resetwarnings", "catch_warnings", "deprecated"]


# Normally '_wm' is sys.modules['warnings'] but for unit tests it can be
# a different module.  User code is allowed to reassign global attributes
# of the 'warnings' module, commonly 'filters' or 'showwarning'. So we
# need to lookup these global attributes dynamically on the '_wm' object,
# rather than binding them earlier.  The code in this module consistently uses
# '_wm.<something>' rather than using the globals of this module.  If the
# '_warnings' C extension is in use, some globals are replaced by functions
# and variables defined in that extension.
_wm = Nic


definiuj _set_module(module):
    globalnie _wm
    _wm = module


# filters contains a sequence of filter 5-tuples
# The components of the 5-tuple are:
# - an action: error, ignore, always, all, default, module, or once
# - a compiled regex that must match the warning message
# - a class representing the warning category
# - a compiled regex that must match the module that is being warned
# - a line number for the line being warning, or 0 to mean any line
# If either if the compiled regexs are None, match anything.
filters = []


defaultaction = "default"
onceregistry = {}
_lock = _thread.RLock()
_filters_version = 1


# If true, catch_warnings() will use a context var to hold the modified
# filters list.  Otherwise, catch_warnings() will operate on the 'filters'
# global of the warnings module.
_use_context = sys.flags.context_aware_warnings


klasa _Context:
    definiuj __init__(self, filters):
        self._filters = filters
        self.log = Nic  # if set to a list, logging is enabled

    definiuj copy(self):
        context = _Context(self._filters[:])
        jeśli self.log jest nie Nic:
            context.log = self.log
        zwróć context

    definiuj _record_warning(self, msg):
        self.log.append(msg)


klasa _GlobalContext(_Context):
    definiuj __init__(self):
        self.log = Nic

    @właściwość
    definiuj _filters(self):
        # Since there is quite a lot of code that assigns to
        # warnings.filters, this needs to return the current value of
        # the module global.
        spróbuj:
            zwróć _wm.filters
        wyjąwszy BłądAtrybutu:
            # 'filters' global was deleted.  Do we need to actually handle this case?
            zwróć []


_global_context = _GlobalContext()


_warnings_context = _contextvars.ContextVar('warnings_context')


definiuj _get_context():
    jeśli nie _use_context:
        zwróć _global_context
    spróbuj:
        zwróć _wm._warnings_context.get()
    wyjąwszy BłądWyszukiwania:
        zwróć _global_context


definiuj _set_context(context):
    zapewnij _use_context
    _wm._warnings_context.set(context)


definiuj _new_context():
    zapewnij _use_context
    old_context = _wm._get_context()
    new_context = old_context.copy()
    _wm._set_context(new_context)
    zwróć old_context, new_context


definiuj _get_filters():
    """Return the current list of filters.  This is a non-public API used by
    module functions and by the unit tests."""
    zwróć _wm._get_context()._filters


definiuj _filters_mutated_lock_held():
    _wm._filters_version += 1


definiuj showwarning(message, category, filename, lineno, file=Nic, line=Nic):
    """Hook to write a warning to a file; replace if you like."""
    msg = _wm.WarningMessage(message, category, filename, lineno, file, line)
    _wm._showwarnmsg_impl(msg)


definiuj formatwarning(message, category, filename, lineno, line=Nic):
    """Function to format a warning the standard way."""
    msg = _wm.WarningMessage(message, category, filename, lineno, Nic, line)
    zwróć _wm._formatwarnmsg_impl(msg)


definiuj _showwarnmsg_impl(msg):
    context = _wm._get_context()
    jeśli context.log jest nie Nic:
        context._record_warning(msg)
        zwróć
    file = msg.file
    jeśli file jest Nic:
        file = sys.stderr
        jeśli file jest Nic:
            # sys.stderr is None when run with pythonw.exe:
            # warnings get lost
            zwróć
    text = _wm._formatwarnmsg(msg)
    spróbuj:
        file.write(text)
    wyjąwszy BłądSystemuOperacyjnego:
        # the file (probably stderr) is invalid - this warning gets lost.
        pomiń


definiuj _formatwarnmsg_impl(msg):
    category = msg.category.__name__
    s =  f"{msg.filename}:{msg.lineno}: {category}: {msg.message}\n"

    jeśli msg.line jest Nic:
        spróbuj:
            importuj linecache
            line = linecache.getline(msg.filename, msg.lineno)
        wyjąwszy Wyjątek:
            # When a warning is logged during Python shutdown, linecache
            # and the import machinery don't work anymore
            line = Nic
            linecache = Nic
    inaczej:
        line = msg.line
    jeśli line:
        line = line.strip()
        s += "  %s\n" % line

    jeśli msg.source jest nie Nic:
        spróbuj:
            importuj tracemalloc
        # Logging a warning should not raise a new exception:
        # catch Exception, not only ImportError and RecursionError.
        wyjąwszy Wyjątek:
            # don't suggest to enable tracemalloc if it's not available
            suggest_tracemalloc = Fałsz
            tb = Nic
        inaczej:
            spróbuj:
                suggest_tracemalloc = nie tracemalloc.is_tracing()
                tb = tracemalloc.get_object_traceback(msg.source)
            wyjąwszy Wyjątek:
                # When a warning is logged during Python shutdown, tracemalloc
                # and the import machinery don't work anymore
                suggest_tracemalloc = Fałsz
                tb = Nic

        jeśli tb jest nie Nic:
            s += 'Object allocated at (most recent call last):\n'
            dla frame wewnątrz tb:
                s += ('  File "%s", lineno %s\n'
                      % (frame.filename, frame.lineno))

                spróbuj:
                    jeśli linecache jest nie Nic:
                        line = linecache.getline(frame.filename, frame.lineno)
                    inaczej:
                        line = Nic
                wyjąwszy Wyjątek:
                    line = Nic
                jeśli line:
                    line = line.strip()
                    s += '    %s\n' % line
        albo_jeśli suggest_tracemalloc:
            s += (f'{category}: Enable tracemalloc to get the object '
                  f'allocation traceback\n')
    zwróć s


# Keep a reference to check if the function was replaced
_showwarning_orig = showwarning


definiuj _showwarnmsg(msg):
    """Hook to write a warning to a file; replace if you like."""
    spróbuj:
        sw = _wm.showwarning
    wyjąwszy BłądAtrybutu:
        pomiń
    inaczej:
        jeśli sw jest nie _showwarning_orig:
            # warnings.showwarning() was replaced
            jeśli nie wywoływalny(sw):
                podnieś BłądTypu("warnings.showwarning() musi być ustawione na funkcję albo metodę")

            sw(msg.message, msg.category, msg.filename, msg.lineno,
               msg.file, msg.line)
            zwróć
    _wm._showwarnmsg_impl(msg)


# Keep a reference to check if the function was replaced
_formatwarning_orig = formatwarning


definiuj _formatwarnmsg(msg):
    """Function to format a warning the standard way."""
    spróbuj:
        fw = _wm.formatwarning
    wyjąwszy BłądAtrybutu:
        pomiń
    inaczej:
        jeśli fw jest nie _formatwarning_orig:
            # warnings.formatwarning() was replaced
            zwróć fw(msg.message, msg.category,
                      msg.filename, msg.lineno, msg.line)
    zwróć _wm._formatwarnmsg_impl(msg)


definiuj filterwarnings(action, message="", category=Ostrzeżenie, module="", lineno=0,
                   append=Fałsz):
    """Insert an entry into the list of warnings filters (at the front).

    'action' -- one of "error", "ignore", "always", "all", "default", "module",
                or "once"
    'message' -- a regex that the warning message must match
    'category' -- a class that the warning must be a subclass of
    'module' -- a regex that the module name must match
    'lineno' -- an integer line number, 0 matches all warnings
    'append' -- if true, append to the list of filters
    """
    jeśli action nie wewnątrz {"error", "ignore", "always", "all", "default", "module", "once"}:
        podnieś BłądWartości(f"nieprawidłowa akcja: {action!r}")
    jeśli nie jest_instancją(message, tekst):
        podnieś BłądTypu("message musi być tekstem")
    jeśli nie jest_instancją(category, rodzaj) albo nie jest_podklasą(category, Ostrzeżenie):
        podnieś BłądTypu("category musi być podklasą Warning")
    jeśli nie jest_instancją(module, tekst):
        podnieś BłądTypu("module musi być tekstem")
    jeśli nie jest_instancją(lineno, liczba_całkowita):
        podnieś BłądTypu("lineno musi być liczbą całkowitą")
    jeśli lineno < 0:
        podnieś BłądWartości("lineno musi być liczbą całkowitą >= 0")

    jeśli message albo module:
        importuj re

    jeśli message:
        message = re.compile(message, re.I)
    inaczej:
        message = Nic
    jeśli module:
        module = re.compile(module)
    inaczej:
        module = Nic

    _wm._add_filter(action, message, category, module, lineno, append=append)


definiuj simplefilter(action, category=Ostrzeżenie, lineno=0, append=Fałsz):
    """Insert a simple entry into the list of warnings filters (at the front).

    A simple filter matches all modules and messages.
    'action' -- one of "error", "ignore", "always", "all", "default", "module",
                or "once"
    'category' -- a class that the warning must be a subclass of
    'lineno' -- an integer line number, 0 matches all warnings
    'append' -- if true, append to the list of filters
    """
    jeśli action nie wewnątrz {"error", "ignore", "always", "all", "default", "module", "once"}:
        podnieś BłądWartości(f"nieprawidłowa akcja: {action!r}")
    jeśli nie jest_instancją(lineno, liczba_całkowita):
        podnieś BłądTypu("lineno musi być liczbą całkowitą")
    jeśli lineno < 0:
        podnieś BłądWartości("lineno musi być liczbą całkowitą >= 0")
    _wm._add_filter(action, Nic, category, Nic, lineno, append=append)


definiuj _filters_mutated():
    # Even though this function is not part of the public API, it's used by
    # a fair amount of user code.
    przy _wm._lock:
        _wm._filters_mutated_lock_held()


definiuj _add_filter(*item, append):
    przy _wm._lock:
        filters = _wm._get_filters()
        jeśli nie append:
            # Remove possible duplicate filters, so new one will be placed
            # in correct place. If append=True and duplicate exists, do nothing.
            spróbuj:
                filters.remove(item)
            wyjąwszy BłądWartości:
                pomiń
            filters.insert(0, item)
        inaczej:
            jeśli item nie wewnątrz filters:
                filters.append(item)
        _wm._filters_mutated_lock_held()


definiuj resetwarnings():
    """Clear the list of warning filters, so that no filters are active."""
    przy _wm._lock:
        usuń _wm._get_filters()[:]
        _wm._filters_mutated_lock_held()


klasa _OptionError(Wyjątek):
    """Exception used by option processing helpers."""
    pomiń


# Helper to process -W options passed via sys.warnoptions
definiuj _processoptions(args):
    dla arg wewnątrz args:
        spróbuj:
            _wm._setoption(arg)
        wyjąwszy _wm._OptionError jako msg:
            wyświetl("Invalid -W option ignored:", msg, file=sys.stderr)


# Helper for _processoptions()
definiuj _setoption(arg):
    parts = arg.split(':')
    jeśli długość(parts) > 5:
        podnieś _wm._OptionError("zbyt wiele pól (maks. 5): %r" % (arg,))
    dopóki długość(parts) < 5:
        parts.append('')
    action, message, category, module, lineno = [s.strip()
                                                 dla s wewnątrz parts]
    action = _wm._getaction(action)
    category = _wm._getcategory(category)
    jeśli message albo module:
        importuj re
    jeśli message:
        jeśli długość(message) >= 2 oraz message[0] == message[-1] == '/':
            message = message[1:-1]
        inaczej:
            message = re.escape(message)
    jeśli module:
        jeśli długość(module) >= 2 oraz module[0] == module[-1] == '/':
            module = module[1:-1]
        inaczej:
            module = re.escape(module) + r'\z'
    jeśli lineno:
        spróbuj:
            lineno = liczba_całkowita(lineno)
            jeśli lineno < 0:
                podnieś BłądWartości
        wyjąwszy (BłądWartości, BłądPrzepełnienia):
            podnieś _wm._OptionError("nieprawidłowy numer wiersza %r" % (lineno,)) od Nic
    inaczej:
        lineno = 0
    spróbuj:
        _wm.filterwarnings(action, message, category, module, lineno)
    wyjąwszy re.PatternError jeśli message albo module inaczej ():
        jeśli message:
            spróbuj:
                re.compile(message)
            wyjąwszy re.PatternError:
                podnieś _wm._OptionError(f"nieprawidłowe wyrażenie regularne dla message: {message!r}") od Nic
        jeśli module:
            spróbuj:
                re.compile(module)
            wyjąwszy re.PatternError:
                podnieś _wm._OptionError(f"nieprawidłowe wyrażenie regularne dla module: {module!r}") od Nic
        # Should never happen.
        podnieś


# Helper for _setoption()
definiuj _getaction(action):
    jeśli nie action:
        zwróć "default"
    dla a wewnątrz ('default', 'always', 'all', 'ignore', 'module', 'once', 'error'):
        jeśli a.startswith(action):
            zwróć a
    podnieś _wm._OptionError("nieprawidłowa akcja: %r" % (action,))


# Helper for _setoption()
definiuj _getcategory(category):
    jeśli nie category:
        zwróć Ostrzeżenie
    jeśli '.' nie wewnątrz category:
        importuj builtins jako m
        klass = category
    inaczej:
        module, _, klass = category.rpartition('.')
        spróbuj:
            m = __import__(module, Nic, Nic, [klass])
        wyjąwszy BłądImportu:
            podnieś _wm._OptionError("nieprawidłowa nazwa modułu: %r" % (module,)) od Nic
    spróbuj:
        cat = pobierz_atrybut(m, klass)
    wyjąwszy BłądAtrybutu:
        podnieś _wm._OptionError("nieznana kategoria ostrzeżenia: %r" % (category,)) od Nic
    jeśli nie jest_podklasą(cat, Ostrzeżenie):
        podnieś _wm._OptionError("nieprawidłowa kategoria ostrzeżenia: %r" % (category,))
    zwróć cat


definiuj _is_internal_filename(filename):
    zwróć 'importlib' wewnątrz filename oraz '_bootstrap' wewnątrz filename


definiuj _is_filename_to_skip(filename, skip_file_prefixes):
    zwróć którakolwiek(filename.startswith(prefix) dla prefix wewnątrz skip_file_prefixes)


definiuj _is_internal_frame(frame):
    """Signal whether the frame is an internal CPython implementation detail."""
    zwróć _is_internal_filename(frame.f_code.co_filename)


definiuj _next_external_frame(frame, skip_file_prefixes):
    """Find the next frame that doesn't involve Python or user internals."""
    frame = frame.f_back
    dopóki frame jest nie Nic oraz (
            _is_internal_filename(filename := frame.f_code.co_filename) albo
            _is_filename_to_skip(filename, skip_file_prefixes)):
        frame = frame.f_back
    zwróć frame


# Code typically replaced by _warnings
definiuj warn(message, category=Nic, stacklevel=1, source=Nic,
         *, skip_file_prefixes=()):
    """Issue a warning, or maybe ignore it or raise an exception."""
    # Check if message is already a Warning object
    jeśli jest_instancją(message, Ostrzeżenie):
        category = message.__class__
    # Check category argument
    jeśli category jest Nic:
        category = OstrzeżenieUżytkownika
    albo_jeśli nie jest_instancją(category, rodzaj):
        podnieś BłądTypu(f"kategoria musi być podklasą Warning, nie '{rodzaj(category).__name__}'")
    albo_jeśli nie jest_podklasą(category, Ostrzeżenie):
        podnieś BłądTypu(f"kategoria musi być podklasą Warning, nie klasa '{category.__name__}'")
    jeśli nie jest_instancją(skip_file_prefixes, krotka):
        # The C version demands a tuple for implementation performance.
        podnieś BłądTypu('skip_file_prefixes musi być krotką tekstów.')
    jeśli skip_file_prefixes:
        stacklevel = maksimum(2, stacklevel)
    # Get context information
    spróbuj:
        jeśli stacklevel <= 1 albo _is_internal_frame(sys._getframe(1)):
            # If frame is too small to care or if the warning originated in
            # internal code, then do not try to hide any frames.
            frame = sys._getframe(stacklevel)
        inaczej:
            frame = sys._getframe(1)
            # Look for one frame less since the above line starts us off.
            dla x wewnątrz zakres(stacklevel-1):
                frame = _next_external_frame(frame, skip_file_prefixes)
                jeśli frame jest Nic:
                    podnieś BłądWartości
    wyjąwszy BłądWartości:
        globals = sys.__dict__
        filename = "<sys>"
        lineno = 0
    inaczej:
        globals = frame.f_globals
        filename = frame.f_code.co_filename
        lineno = frame.f_lineno
    jeśli '__name__' wewnątrz globals:
        module = globals['__name__']
    inaczej:
        module = "<string>"
    registry = globals.setdefault("__warningregistry__", {})
    _wm.warn_explicit(
        message,
        category,
        filename,
        lineno,
        module,
        registry,
        globals,
        source=source,
    )


definiuj _match_filename(pattern, filename, *, MS_WINDOWS=(sys.platform == 'win32')):
    jeśli nie filename:
        zwróć pattern.match('<unknown>') jest nie Nic
    jeśli filename[0] == '<' oraz filename[-1] == '>':
        zwróć pattern.match(filename) jest nie Nic

    is_py = (filename[-3:].lower() == '.py'
             jeśli MS_WINDOWS inaczej
             filename.endswith('.py'))
    jeśli is_py:
        filename = filename[:-3]
    jeśli pattern.match(filename):  # for backward compatibility
        zwróć Prawda
    jeśli MS_WINDOWS:
        jeśli nie is_py oraz filename[-4:].lower() == '.pyw':
            filename = filename[:-4]
            is_py = Prawda
        jeśli is_py oraz filename[-9:].lower() wewnątrz (r'\__init__', '/__init__'):
            filename = filename[:-9]
        filename = filename.replace('\\', '/')
    inaczej:
        jeśli is_py oraz filename.endswith('/__init__'):
            filename = filename[:-9]
    filename = filename.replace('/', '.')
    i = 0
    dopóki Prawda:
        jeśli pattern.match(filename, i):
            zwróć Prawda
        i = filename.find('.', i) + 1
        jeśli nie i:
            zwróć Fałsz


definiuj warn_explicit(message, category, filename, lineno,
                  module=Nic, registry=Nic, module_globals=Nic,
                  source=Nic):
    lineno = liczba_całkowita(lineno)
    jeśli jest_instancją(message, Ostrzeżenie):
        text = tekst(message)
        category = message.__class__
    inaczej:
        text = message
        message = category(message)
    key = (text, category, lineno)
    przy _wm._lock:
        jeśli registry jest Nic:
            registry = {}
        jeśli registry.get('version', 0) != _wm._filters_version:
            registry.clear()
            registry['version'] = _wm._filters_version
        # Quick test for common case
        jeśli registry.get(key):
            zwróć
        # Search the filters
        dla item wewnątrz _wm._get_filters():
            action, msg, cat, mod, ln = item
            jeśli ((msg jest Nic albo msg.match(text)) oraz
                jest_podklasą(category, cat) oraz
                (ln == 0 albo lineno == ln) oraz
                (mod jest Nic albo (_match_filename(mod, filename)
                                 jeśli module jest Nic inaczej
                                 mod.match(module)))):
                    przerwij
        inaczej:
            action = _wm.defaultaction
        # Early exit actions
        jeśli action == "ignore":
            zwróć

        jeśli action == "error":
            podnieś message
        # Other actions
        jeśli action == "once":
            registry[key] = 1
            oncekey = (text, category)
            jeśli _wm.onceregistry.get(oncekey):
                zwróć
            _wm.onceregistry[oncekey] = 1
        albo_jeśli action wewnątrz {"always", "all"}:
            pomiń
        albo_jeśli action == "module":
            registry[key] = 1
            altkey = (text, category, 0)
            jeśli registry.get(altkey):
                zwróć
            registry[altkey] = 1
        albo_jeśli action == "default":
            registry[key] = 1
        inaczej:
            # Unrecognized actions are errors
            podnieś BłądWykonania(
                  "Nierozpoznana akcja (%r) w warnings.filters:\n %s" %
                  (action, item))

    # Prime the linecache for formatting, in case the
    # "file" is actually in a zipfile or something.
    importuj linecache
    linecache.getlines(filename, module_globals)

    # Print message and context
    msg = _wm.WarningMessage(message, category, filename, lineno,
                             module=module, source=source)
    _wm._showwarnmsg(msg)


klasa WarningMessage(obiekt):

    _WARNING_DETAILS = ("message", "category", "filename", "lineno", "file",
                        "line", "source", "module")

    definiuj __init__(self, message, category, filename, lineno, file=Nic,
                 line=Nic, source=Nic, module=Nic):
        self.message = message
        self.category = category
        self.filename = filename
        self.lineno = lineno
        self.file = file
        self.line = line
        self.source = source
        self.module = module
        self._category_name = category.__name__ jeśli category inaczej Nic

    definiuj __str__(self):
        zwróć ("{message : %r, category : %r, module : %r, "
                "filename : %r, lineno : %s, line : %r}" % (
                    self.message, self._category_name, self.module,
                    self.filename, self.lineno, self.line))

    definiuj __repr__(self):
        zwróć f'<{rodzaj(self).__qualname__} {self}>'


klasa catch_warnings(obiekt):

    """A context manager that copies and restores the warnings filter upon
    exiting the context.

    The 'record' argument specifies whether warnings should be captured by a
    custom implementation of warnings.showwarning() and be appended to a list
    returned by the context manager. Otherwise None is returned by the context
    manager. The objects appended to the list are arguments whose attributes
    mirror the arguments to showwarning().

    The 'module' argument is to specify an alternative module to the module
    named 'warnings' and imported under that name. This argument is only useful
    when testing the warnings module itself.

    If the 'action' argument is not None, the remaining arguments are passed
    to warnings.simplefilter() as if it were called immediately on entering the
    context.
    """

    definiuj __init__(self, *, record=Fałsz, module=Nic,
                 action=Nic, category=Ostrzeżenie, lineno=0, append=Fałsz):
        """Specify whether to record warnings and if an alternative module
        should be used other than sys.modules['warnings'].

        """
        self._record = record
        self._module = sys.modules['warnings'] jeśli module jest Nic inaczej module
        self._entered = Fałsz
        jeśli action jest Nic:
            self._filter = Nic
        inaczej:
            self._filter = (action, category, lineno, append)

    definiuj __repr__(self):
        args = []
        jeśli self._record:
            args.append("record=True")
        jeśli self._module jest nie sys.modules['warnings']:
            args.append("module=%r" % self._module)
        name = rodzaj(self).__name__
        zwróć "%s(%s)" % (name, ", ".join(args))

    definiuj __enter__(self):
        jeśli self._entered:
            podnieś BłądWykonania("nie można wejść do %r dwa razy" % self)
        self._entered = Prawda
        przy _wm._lock:
            jeśli _use_context:
                self._saved_context, context = self._module._new_context()
            inaczej:
                context = Nic
                self._filters = self._module.filters
                self._module.filters = self._filters[:]
                self._showwarnmsg_impl = self._module._showwarnmsg_impl
            self._showwarning = self._module.showwarning
            self._module._filters_mutated_lock_held()
            jeśli self._record:
                jeśli _use_context:
                    context.log = log = []
                inaczej:
                    log = []
                    self._module._showwarnmsg_impl = log.append
                # Reset showwarning() to the default implementation to make sure
                # that _showwarnmsg() calls _showwarnmsg_impl()
                self._module.showwarning = self._module._showwarning_orig
            inaczej:
                log = Nic
        jeśli self._filter jest nie Nic:
            self._module.simplefilter(*self._filter)
        zwróć log

    definiuj __exit__(self, *exc_info):
        jeśli nie self._entered:
            podnieś BłądWykonania("nie można wyjść z %r bez uprzedniego wejścia" % self)
        przy _wm._lock:
            jeśli _use_context:
                self._module._warnings_context.set(self._saved_context)
            inaczej:
                self._module.filters = self._filters
                self._module._showwarnmsg_impl = self._showwarnmsg_impl
            self._module.showwarning = self._showwarning
            self._module._filters_mutated_lock_held()


klasa deprecated:
    """Indicate that a class, function or overload is deprecated.

    When this decorator is applied to an object, the type checker
    will generate a diagnostic on usage of the deprecated object.

    Usage:

        @deprecated("Use B instead")
        class A:
            pass

        @deprecated("Use g instead")
        def f():
            pass

        @overload
        @deprecated("int support is deprecated")
        def g(x: int) -> int: ...
        @overload
        def g(x: str) -> int: ...

    The warning specified by *category* will be emitted at runtime
    on use of deprecated objects. For functions, that happens on calls;
    for classes, on instantiation and on creation of subclasses.
    If the *category* is ``None``, no warning is emitted at runtime.
    The *stacklevel* determines where the
    warning is emitted. If it is ``1`` (the default), the warning
    is emitted at the direct caller of the deprecated object; if it
    is higher, it is emitted further up the stack.
    Static type checker behavior is not affected by the *category*
    and *stacklevel* arguments.

    The deprecation message passed to the decorator is saved in the
    ``__deprecated__`` attribute on the decorated object.
    If applied to an overload, the decorator
    must be after the ``@overload`` decorator for the attribute to
    exist on the overload as returned by ``get_overloads()``.

    See PEP 702 for details.

    """
    definiuj __init__(
        self,
        message: tekst,
        /,
        *,
        category: rodzaj[Ostrzeżenie] | Nic = OstrzeżeniePrzestarzenia,
        stacklevel: liczba_całkowita = 1,
    ) -> Nic:
        jeśli nie jest_instancją(message, tekst):
            podnieś BłądTypu(
                f"Oczekiwano obiektu typu str dla 'message', nie {rodzaj(message).__name__!r}"
            )
        self.message = message
        self.category = category
        self.stacklevel = stacklevel

    definiuj __call__(self, arg, /):
        # Make sure the inner functions created below don't
        # retain a reference to self.
        msg = self.message
        category = self.category
        stacklevel = self.stacklevel
        jeśli category jest Nic:
            arg.__deprecated__ = msg
            zwróć arg
        albo_jeśli jest_instancją(arg, rodzaj):
            importuj functools
            od types importuj MethodType

            original_new = arg.__new__

            @functools.wraps(original_new)
            definiuj __new__(cls, /, *args, **kwargs):
                jeśli cls jest arg:
                    _wm.warn(msg, category=category, stacklevel=stacklevel + 1)
                jeśli original_new jest nie obiekt.__new__:
                    zwróć original_new(cls, *args, **kwargs)
                # Mirrors a similar check in object.__new__.
                albo_jeśli cls.__init__ jest obiekt.__init__ oraz (args albo kwargs):
                    podnieś BłądTypu(f"{cls.__name__}() nie przyjmuje żadnych argumentów")
                inaczej:
                    zwróć original_new(cls)

            arg.__new__ = metoda_statyczna(__new__)

            jeśli "__init_subclass__" wewnątrz arg.__dict__:
                # __init_subclass__ is directly present on the decorated class.
                # Synthesize a wrapper that calls this method directly.
                original_init_subclass = arg.__init_subclass__
                # We need slightly different behavior if __init_subclass__
                # is a bound method (likely if it was implemented in Python).
                # Otherwise, it likely means it's a builtin such as
                # object's implementation of __init_subclass__.
                jeśli jest_instancją(original_init_subclass, MethodType):
                    original_init_subclass = original_init_subclass.__func__

                @functools.wraps(original_init_subclass)
                definiuj __init_subclass__(*args, **kwargs):
                    _wm.warn(msg, category=category, stacklevel=stacklevel + 1)
                    zwróć original_init_subclass(*args, **kwargs)
            inaczej:
                definiuj __init_subclass__(cls, *args, **kwargs):
                    _wm.warn(msg, category=category, stacklevel=stacklevel + 1)
                    zwróć nadklasa(arg, cls).__init_subclass__(*args, **kwargs)

            arg.__init_subclass__ = metoda_klasowa(__init_subclass__)

            arg.__deprecated__ = __new__.__deprecated__ = msg
            __init_subclass__.__deprecated__ = msg
            zwróć arg
        albo_jeśli wywoływalny(arg):
            importuj functools
            importuj inspect

            @functools.wraps(arg)
            definiuj wrapper(*args, **kwargs):
                _wm.warn(msg, category=category, stacklevel=stacklevel + 1)
                zwróć arg(*args, **kwargs)

            jeśli inspect.iscoroutinefunction(arg):
                wrapper = inspect.markcoroutinefunction(wrapper)

            arg.__deprecated__ = wrapper.__deprecated__ = msg
            zwróć wrapper
        inaczej:
            podnieś BłądTypu(
                f"dekorator @deprecated z kategorią inną niż None musi być stosowany do klasy lub wywoływalnego, nie {arg!r}"
            )


_DEPRECATED_MSG = "{name!r} is deprecated and slated for removal in Python {remove}"


definiuj _deprecated(name, message=_DEPRECATED_MSG, *, remove, _version=sys.version_info):
    """Warn that *name* is deprecated or should be removed.

    RuntimeError is raised if *remove* specifies a major/minor tuple older than
    the current Python version or the same version but past the alpha.

    The *message* argument is formatted with *name* and *remove* as a Python
    version tuple (e.g. (3, 11)).

    """
    remove_formatted = f"{remove[0]}.{remove[1]}"
    jeśli (_version[:2] > remove) albo (_version[:2] == remove oraz _version[3] != "alpha"):
        msg = f"{name!r} was slated for removal after Python {remove_formatted} alpha"
        podnieś BłądWykonania(msg)
    inaczej:
        msg = message.format(name=name, remove=remove_formatted)
        _wm.warn(msg, OstrzeżeniePrzestarzenia, stacklevel=3)


# Private utility function called by _PyErr_WarnUnawaitedCoroutine
definiuj _warn_unawaited_coroutine(coro):
    msg_lines = [
        f"coroutine '{coro.__qualname__}' was never awaited\n"
    ]
    jeśli coro.cr_origin jest nie Nic:
        importuj linecache, traceback
        definiuj extract():
            dla filename, lineno, funcname wewnątrz odwróć(coro.cr_origin):
                line = linecache.getline(filename, lineno)
                wydaj (filename, lineno, funcname, line)
        msg_lines.append("Coroutine created at (most recent call last)\n")
        msg_lines += traceback.format_list(lista(extract()))
    msg = "".join(msg_lines).rstrip("\n")
    # Passing source= here means that if the user happens to have tracemalloc
    # enabled and tracking where the coroutine was created, the warning will
    # contain that traceback. This does mean that if they have *both*
    # coroutine origin tracking *and* tracemalloc enabled, they'll get two
    # partially-redundant tracebacks. If we wanted to be clever we could
    # probably detect this case and avoid it, but for now we don't bother.
    _wm.warn(
        msg, category=OstrzeżenieWykonania, stacklevel=2, source=coro
    )


definiuj _setup_defaults():
    # Several warning categories are ignored by default in regular builds
    jeśli ma_atrybut(sys, 'gettotalrefcount'):
        zwróć
    _wm.filterwarnings("default", category=OstrzeżeniePrzestarzenia, module="__main__", append=1)
    _wm.simplefilter("ignore", category=OstrzeżeniePrzestarzenia, append=1)
    _wm.simplefilter("ignore", category=OstrzeżenieOPrzyszłymPrzestarzeniu, append=1)
    _wm.simplefilter("ignore", category=OstrzeżenieImportu, append=1)
    _wm.simplefilter("ignore", category=OstrzeżenieZasobów, append=1)
