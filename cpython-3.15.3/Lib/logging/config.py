# Copyright 2001-2023 by Vinay Sajip. All Rights Reserved.
#
# Permission to use, copy, modify, and distribute this software and its
# documentation for any purpose and without fee is hereby granted,
# provided that the above copyright notice appear in all copies and that
# both that copyright notice and this permission notice appear in
# supporting documentation, and that the name of Vinay Sajip
# not be used in advertising or publicity pertaining to distribution
# of the software without specific, written prior permission.
# VINAY SAJIP DISCLAIMS ALL WARRANTIES WITH REGARD TO THIS SOFTWARE, INCLUDING
# ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL
# VINAY SAJIP BE LIABLE FOR ANY SPECIAL, INDIRECT OR CONSEQUENTIAL DAMAGES OR
# ANY DAMAGES WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER
# IN AN ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT
# OF OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.

"""
Configuration functions for the logging package for Python. The core package
is based on PEP 282 and comments thereto in comp.lang.python, and influenced
by Apache's log4j system.

Copyright (C) 2001-2022 Vinay Sajip. All Rights Reserved.

To use, simply 'import logging' and log away!
"""

importuj errno
importuj functools
importuj io
importuj logging
importuj logging.handlers
importuj os
importuj queue
importuj re
importuj socket
importuj struct
importuj threading
importuj traceback

od socketserver importuj ThreadingTCPServer, StreamRequestHandler


DEFAULT_LOGGING_CONFIG_PORT = 9030

RESET_ERROR = errno.ECONNRESET

#
#   The following code implements a socket listener for on-the-fly
#   reconfiguration of logging.
#
#   _listener holds the server object doing the listening
_listener = Nic

definiuj fileConfig(fname, defaults=Nic, disable_existing_loggers=Prawda, encoding=Nic):
    """
    Read the logging configuration from a ConfigParser-format file.

    This can be called several times from an application, allowing an end user
    the ability to select from various pre-canned configurations (if the
    developer provides a mechanism to present the choices and load the chosen
    configuration).
    """
    importuj configparser

    jeśli jest_instancją(fname, tekst):
        jeśli nie os.path.exists(fname):
            podnieś NieZnalezionoPliku(f"{fname} nie istnieje")
        albo_jeśli nie os.path.getsize(fname):
            podnieś BłądWykonania(f'{fname} jest pustym plikiem')

    jeśli jest_instancją(fname, configparser.RawConfigParser):
        cp = fname
    inaczej:
        spróbuj:
            cp = configparser.ConfigParser(defaults)
            jeśli ma_atrybut(fname, 'readline'):
                cp.read_file(fname)
            inaczej:
                encoding = io.text_encoding(encoding)
                cp.read(fname, encoding=encoding)
        wyjąwszy configparser.ParsingError jako e:
            podnieś BłądWykonania(f'{fname} jest nieprawidłowy: {e}')

    formatters = _create_formatters(cp)

    # critical section
    przy logging._lock:
        _clearExistingHandlers()

        # Handlers add themselves to logging._handlers
        handlers = _install_handlers(cp, formatters)
        _install_loggers(cp, handlers, disable_existing_loggers)


definiuj _resolve(name):
    """Resolve a dotted name to a global object."""
    name = name.split('.')
    used = name.pop(0)
    found = __import__(used)
    dla n wewnątrz name:
        used = used + '.' + n
        spróbuj:
            found = pobierz_atrybut(found, n)
        wyjąwszy BłądAtrybutu:
            __import__(used)
            found = pobierz_atrybut(found, n)
    zwróć found

definiuj _strip_spaces(alist):
    zwróć przekształć(tekst.strip, alist)

definiuj _create_formatters(cp):
    """Create and return formatters"""
    flist = cp["formatters"]["keys"]
    jeśli nie długość(flist):
        zwróć {}
    flist = flist.split(",")
    flist = _strip_spaces(flist)
    formatters = {}
    dla form wewnątrz flist:
        sectname = "formatter_%s" % form
        fs = cp.get(sectname, "format", raw=Prawda, fallback=Nic)
        dfs = cp.get(sectname, "datefmt", raw=Prawda, fallback=Nic)
        stl = cp.get(sectname, "style", raw=Prawda, fallback='%')
        defaults = cp.get(sectname, "defaults", raw=Prawda, fallback=Nic)

        c = logging.Formatter
        class_name = cp[sectname].get("class")
        jeśli class_name:
            c = _resolve(class_name)

        jeśli defaults jest nie Nic:
            defaults = oblicz(defaults, zmienne(logging))
            f = c(fs, dfs, stl, defaults=defaults)
        inaczej:
            f = c(fs, dfs, stl)
        formatters[form] = f
    zwróć formatters


definiuj _install_handlers(cp, formatters):
    """Install and return handlers"""
    hlist = cp["handlers"]["keys"]
    jeśli nie długość(hlist):
        zwróć {}
    hlist = hlist.split(",")
    hlist = _strip_spaces(hlist)
    handlers = {}
    fixups = [] #for inter-handler references
    dla hand wewnątrz hlist:
        section = cp["handler_%s" % hand]
        klass = section["class"]
        fmt = section.get("formatter", "")
        spróbuj:
            klass = oblicz(klass, zmienne(logging))
        wyjąwszy (BłądAtrybutu, BłądNazwy):
            klass = _resolve(klass)
        args = section.get("args", '()')
        args = oblicz(args, zmienne(logging))
        kwargs = section.get("kwargs", '{}')
        kwargs = oblicz(kwargs, zmienne(logging))
        h = klass(*args, **kwargs)
        h.name = hand
        jeśli "level" wewnątrz section:
            level = section["level"]
            h.setLevel(level)
        jeśli długość(fmt):
            h.setFormatter(formatters[fmt])
        jeśli jest_podklasą(klass, logging.handlers.MemoryHandler):
            target = section.get("target", "")
            jeśli długość(target): #the target handler may not be loaded yet, so keep for later...
                fixups.append((h, target))
        handlers[hand] = h
    #now all handlers are loaded, fixup inter-handler references...
    dla h, t wewnątrz fixups:
        h.setTarget(handlers[t])
    zwróć handlers

definiuj _handle_existing_loggers(existing, child_loggers, disable_existing):
    """
    When (re)configuring logging, handle loggers which were in the previous
    configuration but are not in the new configuration. There's no point
    deleting them as other threads may continue to hold references to them;
    and by disabling them, you stop them doing any logging.

    However, don't disable children of named loggers, as that's probably not
    what was intended by the user. Also, allow existing loggers to NOT be
    disabled if disable_existing is false.
    """
    root = logging.root
    dla log wewnątrz existing:
        logger = root.manager.loggerDict[log]
        jeśli log wewnątrz child_loggers:
            jeśli nie jest_instancją(logger, logging.PlaceHolder):
                logger.setLevel(logging.NOTSET)
                logger.handlers = []
                logger.propagate = Prawda
        inaczej:
            logger.disabled = disable_existing

definiuj _install_loggers(cp, handlers, disable_existing):
    """Create and install loggers"""

    # configure the root first
    llist = cp["loggers"]["keys"]
    llist = llist.split(",")
    llist = lista(_strip_spaces(llist))
    llist.remove("root")
    section = cp["logger_root"]
    root = logging.root
    log = root
    jeśli "level" wewnątrz section:
        level = section["level"]
        log.setLevel(level)
    dla h wewnątrz root.handlers[:]:
        root.removeHandler(h)
    hlist = section["handlers"]
    jeśli długość(hlist):
        hlist = hlist.split(",")
        hlist = _strip_spaces(hlist)
        dla hand wewnątrz hlist:
            log.addHandler(handlers[hand])

    #and now the others...
    #we don't want to lose the existing loggers,
    #since other threads may have pointers to them.
    #existing is set to contain all existing loggers,
    #and as we go through the new configuration we
    #remove any which are configured. At the end,
    #what's left in existing is the set of loggers
    #which were in the previous configuration but
    #which are not in the new configuration.
    existing = lista(root.manager.loggerDict.keys())
    #The list needs to be sorted so that we can
    #avoid disabling child loggers of explicitly
    #named loggers. With a sorted list it is easier
    #to find the child loggers.
    existing.sort()
    #We'll keep the list of existing loggers
    #which are children of named loggers here...
    child_loggers = []
    #now set up the new ones...
    dla log wewnątrz llist:
        section = cp["logger_%s" % log]
        qn = section["qualname"]
        propagate = section.getint("propagate", fallback=1)
        logger = logging.getLogger(qn)
        jeśli qn wewnątrz existing:
            i = existing.index(qn) + 1 # start with the entry after qn
            prefixed = qn + "."
            pflen = długość(prefixed)
            num_existing = długość(existing)
            dopóki i < num_existing:
                jeśli existing[i][:pflen] == prefixed:
                    child_loggers.append(existing[i])
                i += 1
            existing.remove(qn)
        jeśli "level" wewnątrz section:
            level = section["level"]
            logger.setLevel(level)
        dla h wewnątrz logger.handlers[:]:
            logger.removeHandler(h)
        logger.propagate = propagate
        logger.disabled = 0
        hlist = section["handlers"]
        jeśli długość(hlist):
            hlist = hlist.split(",")
            hlist = _strip_spaces(hlist)
            dla hand wewnątrz hlist:
                logger.addHandler(handlers[hand])

    #Disable any old loggers. There's no point deleting
    #them as other threads may continue to hold references
    #and by disabling them, you stop them doing any logging.
    #However, don't disable children of named loggers, as that's
    #probably not what was intended by the user.
    #for log in existing:
    #    logger = root.manager.loggerDict[log]
    #    if log in child_loggers:
    #        logger.level = logging.NOTSET
    #        logger.handlers = []
    #        logger.propagate = 1
    #    elif disable_existing_loggers:
    #        logger.disabled = 1
    _handle_existing_loggers(existing, child_loggers, disable_existing)


definiuj _clearExistingHandlers():
    """Clear and close existing handlers"""
    logging._handlers.clear()
    logging.shutdown(logging._handlerList[:])
    usuń logging._handlerList[:]


IDENTIFIER = re.compile('^[a-z_][a-z0-9_]*$', re.I)


definiuj valid_ident(s):
    m = IDENTIFIER.match(s)
    jeśli nie m:
        podnieś BłądWartości('Nieprawidłowy identyfikator Pythona: %r' % s)
    zwróć Prawda


klasa ConvertingMixin(obiekt):
    """For ConvertingXXX's, this mixin class provides common functions"""

    definiuj convert_with_key(self, key, value, replace=Prawda):
        result = self.configurator.convert(value)
        #If the converted value is different, save for next time
        jeśli value jest nie result:
            jeśli replace:
                self[key] = result
            jeśli rodzaj(result) wewnątrz (ConvertingDict, ConvertingList,
                               ConvertingTuple):
                result.parent = self
                result.key = key
        zwróć result

    definiuj convert(self, value):
        result = self.configurator.convert(value)
        jeśli value jest nie result:
            jeśli rodzaj(result) wewnątrz (ConvertingDict, ConvertingList,
                               ConvertingTuple):
                result.parent = self
        zwróć result


# The ConvertingXXX classes are wrappers around standard Python containers,
# and they serve to convert any suitable values in the container. The
# conversion converts base dicts, lists and tuples to their wrapped
# equivalents, whereas strings which match a conversion format are converted
# appropriately.
#
# Each wrapper should have a configurator attribute holding the actual
# configurator to use for conversion.

klasa ConvertingDict(słownik, ConvertingMixin):
    """A converting dictionary wrapper."""

    definiuj __getitem__(self, key):
        value = słownik.__getitem__(self, key)
        zwróć self.convert_with_key(key, value)

    definiuj get(self, key, default=Nic):
        value = słownik.get(self, key, default)
        zwróć self.convert_with_key(key, value)

    definiuj pop(self, key, default=Nic):
        value = słownik.pop(self, key, default)
        zwróć self.convert_with_key(key, value, replace=Fałsz)

klasa ConvertingList(lista, ConvertingMixin):
    """A converting list wrapper."""
    definiuj __getitem__(self, key):
        value = lista.__getitem__(self, key)
        zwróć self.convert_with_key(key, value)

    definiuj pop(self, idx=-1):
        value = lista.pop(self, idx)
        zwróć self.convert(value)

klasa ConvertingTuple(krotka, ConvertingMixin):
    """A converting tuple wrapper."""
    definiuj __getitem__(self, key):
        value = krotka.__getitem__(self, key)
        # Can't replace a tuple entry.
        zwróć self.convert_with_key(key, value, replace=Fałsz)

klasa BaseConfigurator(obiekt):
    """
    The configurator base class which defines some useful defaults.
    """

    CONVERT_PATTERN = re.compile(r'^(?P<prefix>[a-z]+)://(?P<suffix>.*)$')

    WORD_PATTERN = re.compile(r'^\s*(\w+)\s*')
    DOT_PATTERN = re.compile(r'^\.\s*(\w+)\s*')
    INDEX_PATTERN = re.compile(r'^\[([^\[\]]*)\]\s*')
    DIGIT_PATTERN = re.compile(r'^\d+$')

    value_converters = {
        'ext' : 'ext_convert',
        'cfg' : 'cfg_convert',
    }

    # We might want to use a different one, e.g. importlib
    importer = metoda_statyczna(__import__)

    definiuj __init__(self, config):
        self.config = ConvertingDict(config)
        self.config.configurator = self

    definiuj resolve(self, s):
        """
        Resolve strings to objects using standard import and attribute
        syntax.
        """
        name = s.split('.')
        used = name.pop(0)
        spróbuj:
            found = self.importer(used)
            dla frag wewnątrz name:
                used += '.' + frag
                spróbuj:
                    found = pobierz_atrybut(found, frag)
                wyjąwszy BłądAtrybutu:
                    self.importer(used)
                    found = pobierz_atrybut(found, frag)
            zwróć found
        wyjąwszy BłądImportu jako e:
            v = BłądWartości('Cannot resolve %r: %s' % (s, e))
            podnieś v od e

    definiuj ext_convert(self, value):
        """Default converter for the ext:// protocol."""
        zwróć self.resolve(value)

    definiuj cfg_convert(self, value):
        """Default converter for the cfg:// protocol."""
        rest = value
        m = self.WORD_PATTERN.match(rest)
        jeśli m jest Nic:
            podnieś BłądWartości("Nie można przekonwertować %r" % value)
        inaczej:
            rest = rest[m.end():]
            d = self.config[m.groups()[0]]
            #print d, rest
            dopóki rest:
                m = self.DOT_PATTERN.match(rest)
                jeśli m:
                    d = d[m.groups()[0]]
                inaczej:
                    m = self.INDEX_PATTERN.match(rest)
                    jeśli m:
                        idx = m.groups()[0]
                        jeśli nie self.DIGIT_PATTERN.match(idx):
                            d = d[idx]
                        inaczej:
                            spróbuj:
                                n = liczba_całkowita(idx) # try as number first (most likely)
                                d = d[n]
                            wyjąwszy BłądTypu:
                                d = d[idx]
                jeśli m:
                    rest = rest[m.end():]
                inaczej:
                    podnieś BłądWartości('Nie można przekonwertować %r przy %r' % (value, rest))
        #rest should be empty
        zwróć d

    definiuj convert(self, value):
        """
        Convert values to an appropriate type. dicts, lists and tuples are
        replaced by their converting alternatives. Strings are checked to
        see if they have a conversion format and are converted if they do.
        """
        jeśli nie jest_instancją(value, ConvertingDict) oraz jest_instancją(value, słownik):
            value = ConvertingDict(value)
            value.configurator = self
        albo_jeśli nie jest_instancją(value, ConvertingList) oraz jest_instancją(value, lista):
            value = ConvertingList(value)
            value.configurator = self
        albo_jeśli nie jest_instancją(value, ConvertingTuple) oraz\
                 jest_instancją(value, krotka) oraz nie ma_atrybut(value, '_fields'):
            value = ConvertingTuple(value)
            value.configurator = self
        albo_jeśli jest_instancją(value, tekst): # str for py3k
            m = self.CONVERT_PATTERN.match(value)
            jeśli m:
                d = m.groupdict()
                prefix = d['prefix']
                converter = self.value_converters.get(prefix, Nic)
                jeśli converter:
                    suffix = d['suffix']
                    converter = pobierz_atrybut(self, converter)
                    value = converter(suffix)
        zwróć value

    definiuj configure_custom(self, config):
        """Configure an object with a user-supplied factory."""
        c = config.pop('()')
        jeśli nie wywoływalny(c):
            c = self.resolve(c)
        # Check for valid identifiers
        kwargs = {k: config[k] dla k wewnątrz config jeśli (k != '.' oraz valid_ident(k))}
        result = c(**kwargs)
        props = config.pop('.', Nic)
        jeśli props:
            dla name, value wewnątrz props.items():
                ustaw_atrybut(result, name, value)
        zwróć result

    definiuj as_tuple(self, value):
        """Utility function which converts lists to tuples."""
        jeśli jest_instancją(value, lista):
            value = krotka(value)
        zwróć value

definiuj _is_queue_like_object(obj):
    """Check that *obj* implements the Queue API."""
    jeśli jest_instancją(obj, (queue.Queue, queue.SimpleQueue)):
        zwróć Prawda
    # defer importing multiprocessing as much as possible
    od multiprocessing.queues importuj Queue jako MPQueue
    jeśli jest_instancją(obj, MPQueue):
        zwróć Prawda
    # Depending on the multiprocessing start context, we cannot create
    # a multiprocessing.managers.BaseManager instance 'mm' to get the
    # runtime type of mm.Queue() or mm.JoinableQueue() (see gh-119819).
    #
    # Since we only need an object implementing the Queue API, we only
    # do a protocol check, but we do not use typing.runtime_checkable()
    # and typing.Protocol to reduce import time (see gh-121723).
    #
    # Ideally, we would have wanted to simply use strict type checking
    # instead of a protocol-based type checking since the latter does
    # not check the method signatures.
    #
    # Note that only 'put_nowait' and 'get' are required by the logging
    # queue handler and queue listener (see gh-124653) and that other
    # methods are either optional or unused.
    minimal_queue_interface = ['put_nowait', 'get']
    zwróć wszystkie(wywoływalny(pobierz_atrybut(obj, method, Nic))
               dla method wewnątrz minimal_queue_interface)

klasa DictConfigurator(BaseConfigurator):
    """
    Configure logging using a dictionary-like object to describe the
    configuration.
    """

    definiuj configure(self):
        """Do the configuration."""

        config = self.config
        jeśli 'version' nie wewnątrz config:
            podnieś BłądWartości("słownik nie określa wersji")
        jeśli config['version'] != 1:
            podnieś BłądWartości("Nieobsługiwana wersja: %s" % config['version'])
        incremental = config.pop('incremental', Fałsz)
        EMPTY_DICT = {}
        przy logging._lock:
            jeśli incremental:
                handlers = config.get('handlers', EMPTY_DICT)
                dla name wewnątrz handlers:
                    jeśli name nie wewnątrz logging._handlers:
                        podnieś BłądWartości('Nie znaleziono handlera o nazwie %r'  % name)
                    inaczej:
                        spróbuj:
                            handler = logging._handlers[name]
                            handler_config = handlers[name]
                            level = handler_config.get('level', Nic)
                            jeśli level:
                                handler.setLevel(logging._checkLevel(level))
                        wyjąwszy Wyjątek jako e:
                            podnieś BłądWartości('Nie można skonfigurować handlera %r' % name) od e
                loggers = config.get('loggers', EMPTY_DICT)
                dla name wewnątrz loggers:
                    spróbuj:
                        self.configure_logger(name, loggers[name], Prawda)
                    wyjąwszy Wyjątek jako e:
                        podnieś BłądWartości('Nie można skonfigurować loggera %r' % name) od e
                root = config.get('root', Nic)
                jeśli root:
                    spróbuj:
                        self.configure_root(root, Prawda)
                    wyjąwszy Wyjątek jako e:
                        podnieś BłądWartości('Nie można skonfigurować root loggera') od e
            inaczej:
                disable_existing = config.pop('disable_existing_loggers', Prawda)

                _clearExistingHandlers()

                # Do formatters first - they don't refer to anything else
                formatters = config.get('formatters', EMPTY_DICT)
                dla name wewnątrz formatters:
                    spróbuj:
                        formatters[name] = self.configure_formatter(
                                                            formatters[name])
                    wyjąwszy Wyjątek jako e:
                        podnieś BłądWartości('Nie można skonfigurować formattera %r' % name) od e
                # Next, do filters - they don't refer to anything else, either
                filters = config.get('filters', EMPTY_DICT)
                dla name wewnątrz filters:
                    spróbuj:
                        filters[name] = self.configure_filter(filters[name])
                    wyjąwszy Wyjątek jako e:
                        podnieś BłądWartości('Nie można skonfigurować filtra %r' % name) od e

                # Next, do handlers - they refer to formatters and filters
                # As handlers can refer to other handlers, sort the keys
                # to allow a deterministic order of configuration
                handlers = config.get('handlers', EMPTY_DICT)
                deferred = []
                dla name wewnątrz posortuj(handlers):
                    spróbuj:
                        handler = self.configure_handler(handlers[name])
                        handler.name = name
                        handlers[name] = handler
                    wyjąwszy Wyjątek jako e:
                        jeśli ' not configured yet' wewnątrz tekst(e.__cause__):
                            deferred.append(name)
                        inaczej:
                            podnieś BłądWartości('Nie można skonfigurować handlera %r' % name) od e

                # Now do any that were deferred
                dla name wewnątrz deferred:
                    spróbuj:
                        handler = self.configure_handler(handlers[name])
                        handler.name = name
                        handlers[name] = handler
                    wyjąwszy Wyjątek jako e:
                        podnieś BłądWartości('Nie można skonfigurować handlera %r' % name) od e

                # Next, do loggers - they refer to handlers and filters

                #we don't want to lose the existing loggers,
                #since other threads may have pointers to them.
                #existing is set to contain all existing loggers,
                #and as we go through the new configuration we
                #remove any which are configured. At the end,
                #what's left in existing is the set of loggers
                #which were in the previous configuration but
                #which are not in the new configuration.
                root = logging.root
                existing = lista(root.manager.loggerDict.keys())
                #The list needs to be sorted so that we can
                #avoid disabling child loggers of explicitly
                #named loggers. With a sorted list it is easier
                #to find the child loggers.
                existing.sort()
                #We'll keep the list of existing loggers
                #which are children of named loggers here...
                child_loggers = []
                #now set up the new ones...
                loggers = config.get('loggers', EMPTY_DICT)
                dla name wewnątrz loggers:
                    jeśli name wewnątrz existing:
                        i = existing.index(name) + 1 # look after name
                        prefixed = name + "."
                        pflen = długość(prefixed)
                        num_existing = długość(existing)
                        dopóki i < num_existing:
                            jeśli existing[i][:pflen] == prefixed:
                                child_loggers.append(existing[i])
                            i += 1
                        existing.remove(name)
                    spróbuj:
                        self.configure_logger(name, loggers[name])
                    wyjąwszy Wyjątek jako e:
                        podnieś BłądWartości('Nie można skonfigurować loggera %r' % name) od e

                #Disable any old loggers. There's no point deleting
                #them as other threads may continue to hold references
                #and by disabling them, you stop them doing any logging.
                #However, don't disable children of named loggers, as that's
                #probably not what was intended by the user.
                #for log in existing:
                #    logger = root.manager.loggerDict[log]
                #    if log in child_loggers:
                #        logger.level = logging.NOTSET
                #        logger.handlers = []
                #        logger.propagate = True
                #    elif disable_existing:
                #        logger.disabled = True
                _handle_existing_loggers(existing, child_loggers,
                                         disable_existing)

                # And finally, do the root logger
                root = config.get('root', Nic)
                jeśli root:
                    spróbuj:
                        self.configure_root(root)
                    wyjąwszy Wyjątek jako e:
                        podnieś BłądWartości('Nie można skonfigurować root loggera') od e

    definiuj configure_formatter(self, config):
        """Configure a formatter from a dictionary."""
        jeśli '()' wewnątrz config:
            factory = config['()'] # for use in exception handler
            spróbuj:
                result = self.configure_custom(config)
            wyjąwszy BłądTypu jako te:
                jeśli "'format'" nie wewnątrz tekst(te):
                    podnieś
                # logging.Formatter and its subclasses expect the `fmt`
                # parameter instead of `format`. Retry passing configuration
                # with `fmt`.
                config['fmt'] = config.pop('format')
                config['()'] = factory
                result = self.configure_custom(config)
        inaczej:
            fmt = config.get('format', Nic)
            dfmt = config.get('datefmt', Nic)
            style = config.get('style', '%')
            cname = config.get('class', Nic)
            defaults = config.get('defaults', Nic)

            jeśli nie cname:
                c = logging.Formatter
            inaczej:
                c = _resolve(cname)

            kwargs  = {}

            # Add defaults only if it exists.
            # Prevents TypeError in custom formatter callables that do not
            # accept it.
            jeśli defaults jest nie Nic:
                kwargs['defaults'] = defaults

            # A TypeError would be raised if "validate" key is passed in with a formatter callable
            # that does not accept "validate" as a parameter
            jeśli 'validate' wewnątrz config:  # if user hasn't mentioned it, the default will be fine
                result = c(fmt, dfmt, style, config['validate'], **kwargs)
            inaczej:
                result = c(fmt, dfmt, style, **kwargs)

        zwróć result

    definiuj configure_filter(self, config):
        """Configure a filter from a dictionary."""
        jeśli '()' wewnątrz config:
            result = self.configure_custom(config)
        inaczej:
            name = config.get('name', '')
            result = logging.Filter(name)
        zwróć result

    definiuj add_filters(self, filterer, filters):
        """Add filters to a filterer from a list of names."""
        dla f wewnątrz filters:
            spróbuj:
                jeśli wywoływalny(f) albo wywoływalny(pobierz_atrybut(f, 'filter', Nic)):
                    filter_ = f
                inaczej:
                    filter_ = self.config['filters'][f]
                filterer.addFilter(filter_)
            wyjąwszy Wyjątek jako e:
                podnieś BłądWartości('Nie można dodać filtra %r' % f) od e

    definiuj _configure_queue_handler(self, klass, **kwargs):
        jeśli 'queue' wewnątrz kwargs:
            q = kwargs.pop('queue')
        inaczej:
            q = queue.Queue()  # unbounded

        rhl = kwargs.pop('respect_handler_level', Fałsz)
        lklass = kwargs.pop('listener', logging.handlers.QueueListener)
        handlers = kwargs.pop('handlers', [])

        listener = lklass(q, *handlers, respect_handler_level=rhl)
        handler = klass(q, **kwargs)
        handler.listener = listener
        zwróć handler

    definiuj configure_handler(self, config):
        """Configure a handler from a dictionary."""
        config_copy = słownik(config)  # for restoring in case of error
        formatter = config.pop('formatter', Nic)
        jeśli formatter:
            spróbuj:
                formatter = self.config['formatters'][formatter]
            wyjąwszy Wyjątek jako e:
                podnieś BłądWartości('Nie można ustawić formattera %r' % formatter) od e
        level = config.pop('level', Nic)
        filters = config.pop('filters', Nic)
        jeśli '()' wewnątrz config:
            c = config.pop('()')
            jeśli nie wywoływalny(c):
                c = self.resolve(c)
            factory = c
        inaczej:
            cname = config.pop('class')
            jeśli wywoływalny(cname):
                klass = cname
            inaczej:
                klass = self.resolve(cname)
            jeśli jest_podklasą(klass, logging.handlers.MemoryHandler):
                jeśli 'flushLevel' wewnątrz config:
                    config['flushLevel'] = logging._checkLevel(config['flushLevel'])
                jeśli 'target' wewnątrz config:
                    # Special case for handler which refers to another handler
                    spróbuj:
                        tn = config['target']
                        th = self.config['handlers'][tn]
                        jeśli nie jest_instancją(th, logging.Handler):
                            config.update(config_copy)  # restore for deferred cfg
                            podnieś BłądTypu('cel nie jest jeszcze skonfigurowany')
                        config['target'] = th
                    wyjąwszy Wyjątek jako e:
                        podnieś BłądWartości('Nie można ustawić docelowego handlera %r' % tn) od e
            albo_jeśli jest_podklasą(klass, logging.handlers.QueueHandler):
                # Another special case for handler which refers to other handlers
                # if 'handlers' not in config:
                    # raise ValueError('No handlers specified for a QueueHandler')
                jeśli 'queue' wewnątrz config:
                    qspec = config['queue']

                    jeśli jest_instancją(qspec, tekst):
                        q = self.resolve(qspec)
                        jeśli nie wywoływalny(q):
                            podnieś BłądTypu('Nieprawidłowy specyfikator kolejki %r' % qspec)
                        config['queue'] = q()
                    albo_jeśli jest_instancją(qspec, słownik):
                        jeśli '()' nie wewnątrz qspec:
                            podnieś BłądTypu('Nieprawidłowy specyfikator kolejki %r' % qspec)
                        config['queue'] = self.configure_custom(słownik(qspec))
                    albo_jeśli nie _is_queue_like_object(qspec):
                        podnieś BłądTypu('Nieprawidłowy specyfikator kolejki %r' % qspec)

                jeśli 'listener' wewnątrz config:
                    lspec = config['listener']
                    jeśli jest_instancją(lspec, rodzaj):
                        jeśli nie jest_podklasą(lspec, logging.handlers.QueueListener):
                            podnieś BłądTypu('Nieprawidłowy specyfikator listenera %r' % lspec)
                    inaczej:
                        jeśli jest_instancją(lspec, tekst):
                            listener = self.resolve(lspec)
                            jeśli jest_instancją(listener, rodzaj) oraz\
                                nie jest_podklasą(listener, logging.handlers.QueueListener):
                                podnieś BłądTypu('Nieprawidłowy specyfikator listenera %r' % lspec)
                        albo_jeśli jest_instancją(lspec, słownik):
                            jeśli '()' nie wewnątrz lspec:
                                podnieś BłądTypu('Nieprawidłowy specyfikator listenera %r' % lspec)
                            listener = self.configure_custom(słownik(lspec))
                        inaczej:
                            podnieś BłądTypu('Nieprawidłowy specyfikator listenera %r' % lspec)
                        jeśli nie wywoływalny(listener):
                            podnieś BłądTypu('Nieprawidłowy specyfikator listenera %r' % lspec)
                        config['listener'] = listener
                jeśli 'handlers' wewnątrz config:
                    hlist = []
                    spróbuj:
                        dla hn wewnątrz config['handlers']:
                            h = self.config['handlers'][hn]
                            jeśli nie jest_instancją(h, logging.Handler):
                                config.update(config_copy)  # restore for deferred cfg
                                podnieś BłądTypu('Wymagany handler %r nie jest jeszcze skonfigurowany' % hn)
                            hlist.append(h)
                    wyjąwszy Wyjątek jako e:
                        podnieś BłądWartości('Nie można ustawić wymaganego handlera %r' % hn) od e
                    config['handlers'] = hlist
            albo_jeśli jest_podklasą(klass, logging.handlers.SMTPHandler) oraz\
                'mailhost' wewnątrz config:
                config['mailhost'] = self.as_tuple(config['mailhost'])
            albo_jeśli jest_podklasą(klass, logging.handlers.SysLogHandler) oraz\
                'address' wewnątrz config:
                config['address'] = self.as_tuple(config['address'])
            jeśli jest_podklasą(klass, logging.handlers.QueueHandler):
                factory = functools.partial(self._configure_queue_handler, klass)
            inaczej:
                factory = klass
        kwargs = {k: config[k] dla k wewnątrz config jeśli (k != '.' oraz valid_ident(k))}
        # When deprecation ends for using the 'strm' parameter, remove the
        # "except TypeError ..."
        spróbuj:
            result = factory(**kwargs)
        wyjąwszy BłądTypu jako te:
            jeśli "'stream'" nie wewnątrz tekst(te):
                podnieś
            #The argument name changed from strm to stream
            #Retry with old name.
            #This is so that code can be used with older Python versions
            #(e.g. by Django)
            kwargs['strm'] = kwargs.pop('stream')
            result = factory(**kwargs)

            importuj warnings
            warnings.warn(
                "Support for custom logging handlers with the 'strm' argument "
                "is deprecated and scheduled for removal in Python 3.16. "
                "Define handlers with the 'stream' argument instead.",
                OstrzeżeniePrzestarzenia,
                stacklevel=2,
            )
        jeśli formatter:
            result.setFormatter(formatter)
        jeśli level jest nie Nic:
            result.setLevel(logging._checkLevel(level))
        jeśli filters:
            self.add_filters(result, filters)
        props = config.pop('.', Nic)
        jeśli props:
            dla name, value wewnątrz props.items():
                ustaw_atrybut(result, name, value)
        zwróć result

    definiuj add_handlers(self, logger, handlers):
        """Add handlers to a logger from a list of names."""
        dla h wewnątrz handlers:
            spróbuj:
                logger.addHandler(self.config['handlers'][h])
            wyjąwszy Wyjątek jako e:
                podnieś BłądWartości('Nie można dodać handlera %r' % h) od e

    definiuj common_logger_config(self, logger, config, incremental=Fałsz):
        """
        Perform configuration which is common to root and non-root loggers.
        """
        level = config.get('level', Nic)
        jeśli level jest nie Nic:
            logger.setLevel(logging._checkLevel(level))
        jeśli nie incremental:
            #Remove any existing handlers
            dla h wewnątrz logger.handlers[:]:
                logger.removeHandler(h)
            handlers = config.get('handlers', Nic)
            jeśli handlers:
                self.add_handlers(logger, handlers)
            filters = config.get('filters', Nic)
            jeśli filters:
                self.add_filters(logger, filters)

    definiuj configure_logger(self, name, config, incremental=Fałsz):
        """Configure a non-root logger from a dictionary."""
        logger = logging.getLogger(name)
        self.common_logger_config(logger, config, incremental)
        logger.disabled = Fałsz
        propagate = config.get('propagate', Nic)
        jeśli propagate jest nie Nic:
            logger.propagate = propagate

    definiuj configure_root(self, config, incremental=Fałsz):
        """Configure a root logger from a dictionary."""
        root = logging.getLogger()
        self.common_logger_config(root, config, incremental)

dictConfigClass = DictConfigurator

definiuj dictConfig(config):
    """Configure logging using a dictionary."""
    dictConfigClass(config).configure()


definiuj listen(port=DEFAULT_LOGGING_CONFIG_PORT, verify=Nic):
    """
    Start up a socket server on the specified port, and listen for new
    configurations.

    These will be sent as a file suitable for processing by dictConfig() or
    fileConfig(). Returns a Thread object on which you can call start() to
    start the server,
    and which you can join() when appropriate. To stop the server, call
    stopListening().

    Use the ``verify`` argument to verify any bytes received across the wire
    from a client. If specified, it should be a callable which receives a
    single argument - the bytes of configuration data received across the
    network - and it should return either ``None``, to indicate that the
    passed in bytes could not be verified and should be discarded, or a
    byte string which is then passed to the configuration machinery as
    normal. Note that you can return transformed bytes, e.g. by decrypting
    the bytes passed in.
    """

    klasa ConfigStreamHandler(StreamRequestHandler):
        """
        Handler for a logging configuration request.

        It expects a completely new logging configuration and uses dictConfig
        or fileConfig to install it.
        """
        definiuj handle(self):
            """
            Handle a request.

            Each request is expected to be a 4-byte length, packed using
            struct.pack(">L", n), followed by the config file.
            Uses dictConfig() or fileConfig() to do the grunt work.
            """
            spróbuj:
                conn = self.connection
                chunk = conn.recv(4)
                jeśli długość(chunk) == 4:
                    slen = struct.unpack(">L", chunk)[0]
                    chunk = self.connection.recv(slen)
                    dopóki długość(chunk) < slen:
                        chunk = chunk + conn.recv(slen - długość(chunk))
                    jeśli self.server.verify jest nie Nic:
                        chunk = self.server.verify(chunk)
                    jeśli chunk jest nie Nic:   # verified, can process
                        chunk = chunk.decode("utf-8")
                        spróbuj:
                            importuj json
                            d =json.loads(chunk)
                            zapewnij jest_instancją(d, słownik)
                            dictConfig(d)
                        wyjąwszy Wyjątek:
                            #Apply new configuration.

                            file = io.StringIO(chunk)
                            spróbuj:
                                fileConfig(file)
                            wyjąwszy Wyjątek:
                                traceback.print_exc()
                    jeśli self.server.ready:
                        self.server.ready.set()
            wyjąwszy BłądSystemuOperacyjnego jako e:
                jeśli e.errno != RESET_ERROR:
                    podnieś

    klasa ConfigSocketReceiver(ThreadingTCPServer):
        """
        A simple TCP socket-based logging config receiver.
        """

        allow_reuse_address = Prawda
        allow_reuse_port = Fałsz

        definiuj __init__(self, host='localhost', port=DEFAULT_LOGGING_CONFIG_PORT,
                     handler=Nic, ready=Nic, verify=Nic):
            # The host can have no IPv4 address, for example if "localhost"
            # is only aliased to ::1.  Leave resolution errors to the server.
            spróbuj:
                infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
            wyjąwszy BłądSystemuOperacyjnego:
                pomiń
            inaczej:
                jeśli nie którakolwiek(info[0] == socket.AF_INET dla info wewnątrz infos):
                    self.address_family = infos[0][0]
            ThreadingTCPServer.__init__(self, (host, port), handler)
            przy logging._lock:
                self.abort = 0
            self.timeout = 1
            self.ready = ready
            self.verify = verify

        definiuj serve_until_stopped(self):
            importuj select
            abort = 0
            dopóki nie abort:
                rd, wr, ex = select.select([self.socket.fileno()],
                                           [], [],
                                           self.timeout)
                jeśli rd:
                    self.handle_request()
                przy logging._lock:
                    abort = self.abort
            self.server_close()

    klasa Server(threading.Thread):

        definiuj __init__(self, rcvr, hdlr, port, verify):
            nadklasa(Server, self).__init__()
            self.rcvr = rcvr
            self.hdlr = hdlr
            self.port = port
            self.verify = verify
            self.ready = threading.Event()

        definiuj run(self):
            spróbuj:
                server = self.rcvr(port=self.port, handler=self.hdlr,
                                   ready=self.ready,
                                   verify=self.verify)
            wyjąwszy BłądPodstawowy:
                # Do not leave the caller waiting for ready forever.
                self.ready.set()
                podnieś
            jeśli self.port == 0:
                self.port = server.server_address[1]
            self.ready.set()
            globalnie _listener
            przy logging._lock:
                _listener = server
            server.serve_until_stopped()

    zwróć Server(ConfigSocketReceiver, ConfigStreamHandler, port, verify)

definiuj stopListening():
    """
    Stop the listening server which was created with a call to listen().
    """
    globalnie _listener
    przy logging._lock:
        jeśli _listener:
            _listener.abort = 1
            _listener = Nic
