"""Selectors module.

This module allows high-level and efficient I/O multiplexing, built upon the
`select` module primitives.
"""


od abc importuj ABCMeta, abstractmethod
od collections importuj namedtuple
od collections.abc importuj Mapping
importuj math
importuj select
importuj sys


# generic events, that must be mapped to implementation-specific ones
EVENT_READ = (1 << 0)
EVENT_WRITE = (1 << 1)


definiuj _fileobj_to_fd(fileobj):
    """Return a file descriptor from a file object.

    Parameters:
    fileobj -- file object or file descriptor

    Returns:
    corresponding file descriptor

    Raises:
    ValueError if the object is invalid
    """
    jeśli jest_instancją(fileobj, liczba_całkowita):
        fd = fileobj
    inaczej:
        spróbuj:
            fd = liczba_całkowita(fileobj.fileno())
        wyjąwszy (BłądAtrybutu, BłądTypu, BłądWartości):
            podnieś BłądWartości("Nieprawidłowy obiekt pliku: {!r}".format(fileobj)) od Nic
    jeśli fd < 0:
        podnieś BłądWartości("Nieprawidłowy deskryptor pliku: {}".format(fd))
    zwróć fd


SelectorKey = namedtuple('SelectorKey', ['fileobj', 'fd', 'events', 'data'])

SelectorKey.__doc__ = """SelectorKey(fileobj, fd, events, data)

    Object used to associate a file object to its backing
    file descriptor, selected event mask, and attached data.
"""
SelectorKey.fileobj.__doc__ = 'File object registered.'
SelectorKey.fd.__doc__ = 'Underlying file descriptor.'
SelectorKey.events.__doc__ = 'Events that must be waited for on this file object.'
SelectorKey.data.__doc__ = ('''Optional opaque data associated to this file object.
For example, this could be used to store a per-client session ID.''')


klasa _SelectorMapping(Mapping):
    """Mapping of file objects to selector keys."""

    definiuj __init__(self, selector):
        self._selector = selector

    definiuj __len__(self):
        zwróć długość(self._selector._fd_to_key)

    definiuj get(self, fileobj, default=Nic):
        fd = self._selector._fileobj_lookup(fileobj)
        zwróć self._selector._fd_to_key.get(fd, default)

    definiuj __getitem__(self, fileobj):
        fd = self._selector._fileobj_lookup(fileobj)
        key = self._selector._fd_to_key.get(fd)
        jeśli key jest Nic:
            podnieś BłądKlucza("{!r} nie jest zarejestrowany".format(fileobj))
        zwróć key

    definiuj __iter__(self):
        zwróć iterator(self._selector._fd_to_key)


klasa BaseSelector(metaclass=ABCMeta):
    """Selector abstract base class.

    A selector supports registering file objects to be monitored for specific
    I/O events.

    A file object is a file descriptor or any object with a `fileno()` method.
    An arbitrary object can be attached to the file object, which can be used
    for example to store context information, a callback, etc.

    A selector can use various implementations (select(), poll(), epoll()...)
    depending on the platform. The default `Selector` class uses the most
    efficient implementation on the current platform.
    """

    @abstractmethod
    definiuj register(self, fileobj, events, data=Nic):
        """Register a file object.

        Parameters:
        fileobj -- file object or file descriptor
        events  -- events to monitor (bitwise mask of EVENT_READ|EVENT_WRITE)
        data    -- attached data

        Returns:
        SelectorKey instance

        Raises:
        ValueError if events is invalid
        KeyError if fileobj is already registered
        OSError if fileobj is closed or otherwise is unacceptable to
                the underlying system call (if a system call is made)

        Note:
        OSError may or may not be raised
        """
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj unregister(self, fileobj):
        """Unregister a file object.

        Parameters:
        fileobj -- file object or file descriptor

        Returns:
        SelectorKey instance

        Raises:
        KeyError if fileobj is not registered

        Note:
        If fileobj is registered but has since been closed this does
        *not* raise OSError (even if the wrapped syscall does)
        """
        podnieś BłądNiezaimplementowania

    definiuj modify(self, fileobj, events, data=Nic):
        """Change a registered file object monitored events or attached data.

        Parameters:
        fileobj -- file object or file descriptor
        events  -- events to monitor (bitwise mask of EVENT_READ|EVENT_WRITE)
        data    -- attached data

        Returns:
        SelectorKey instance

        Raises:
        Anything that unregister() or register() raises
        """
        self.unregister(fileobj)
        zwróć self.register(fileobj, events, data)

    @abstractmethod
    definiuj select(self, timeout=Nic):
        """Perform the actual selection, until some monitored file objects are
        ready or a timeout expires.

        Parameters:
        timeout -- if timeout > 0, this specifies the maximum wait time, in
                   seconds
                   if timeout <= 0, the select() call won't block, and will
                   report the currently ready file objects
                   if timeout is None, select() will block until a monitored
                   file object becomes ready

        Returns:
        list of (key, events) for ready file objects
        `events` is a bitwise mask of EVENT_READ|EVENT_WRITE
        """
        podnieś BłądNiezaimplementowania

    definiuj close(self):
        """Close the selector.

        This must be called to make sure that any underlying resource is freed.
        """
        pomiń

    definiuj get_key(self, fileobj):
        """Return the key associated to a registered file object.

        Returns:
        SelectorKey for this file object
        """
        mapping = self.get_map()
        jeśli mapping jest Nic:
            podnieś BłądWykonania('Selektor jest zamknięty')
        spróbuj:
            zwróć mapping[fileobj]
        wyjąwszy BłądKlucza:
            podnieś BłądKlucza("{!r} nie jest zarejestrowany".format(fileobj)) od Nic

    @abstractmethod
    definiuj get_map(self):
        """Return a mapping of file objects to selector keys."""
        podnieś BłądNiezaimplementowania

    definiuj __enter__(self):
        zwróć self

    definiuj __exit__(self, *args):
        self.close()


klasa _BaseSelectorImpl(BaseSelector):
    """Base selector implementation."""

    definiuj __init__(self):
        # this maps file descriptors to keys
        self._fd_to_key = {}
        # read-only mapping returned by get_map()
        self._map = _SelectorMapping(self)

    definiuj _fileobj_lookup(self, fileobj):
        """Return a file descriptor from a file object.

        This wraps _fileobj_to_fd() to do an exhaustive search in case
        the object is invalid but we still have it in our map.  This
        is used by unregister() so we can unregister an object that
        was previously registered even if it is closed.  It is also
        used by _SelectorMapping.
        """
        spróbuj:
            zwróć _fileobj_to_fd(fileobj)
        wyjąwszy BłądWartości:
            # Do an exhaustive search.
            dla key wewnątrz self._fd_to_key.values():
                jeśli key.fileobj jest fileobj:
                    zwróć key.fd
            # Raise ValueError after all.
            podnieś

    definiuj register(self, fileobj, events, data=Nic):
        jeśli (nie events) albo (events & ~(EVENT_READ | EVENT_WRITE)):
            podnieś BłądWartości("Nieprawidłowe zdarzenia: {!r}".format(events))

        key = SelectorKey(fileobj, self._fileobj_lookup(fileobj), events, data)

        jeśli key.fd wewnątrz self._fd_to_key:
            podnieś BłądKlucza("{!r} (FD {}) jest już zarejestrowany"
                           .format(fileobj, key.fd))

        self._fd_to_key[key.fd] = key
        zwróć key

    definiuj unregister(self, fileobj):
        spróbuj:
            key = self._fd_to_key.pop(self._fileobj_lookup(fileobj))
        wyjąwszy BłądKlucza:
            podnieś BłądKlucza("{!r} nie jest zarejestrowany".format(fileobj)) od Nic
        zwróć key

    definiuj modify(self, fileobj, events, data=Nic):
        spróbuj:
            key = self._fd_to_key[self._fileobj_lookup(fileobj)]
        wyjąwszy BłądKlucza:
            podnieś BłądKlucza("{!r} nie jest zarejestrowany".format(fileobj)) od Nic
        jeśli events != key.events:
            self.unregister(fileobj)
            key = self.register(fileobj, events, data)
        albo_jeśli data != key.data:
            # Use a shortcut to update the data.
            key = key._replace(data=data)
            self._fd_to_key[key.fd] = key
        zwróć key

    definiuj close(self):
        self._fd_to_key.clear()
        self._map = Nic

    definiuj get_map(self):
        zwróć self._map



klasa SelectSelector(_BaseSelectorImpl):
    """Select-based selector."""

    definiuj __init__(self):
        nadklasa().__init__()
        self._readers = zbiór()
        self._writers = zbiór()

    definiuj register(self, fileobj, events, data=Nic):
        key = nadklasa().register(fileobj, events, data)
        jeśli events & EVENT_READ:
            self._readers.add(key.fd)
        jeśli events & EVENT_WRITE:
            self._writers.add(key.fd)
        zwróć key

    definiuj unregister(self, fileobj):
        key = nadklasa().unregister(fileobj)
        self._readers.discard(key.fd)
        self._writers.discard(key.fd)
        zwróć key

    jeśli sys.platform == 'win32':
        definiuj _select(self, r, w, _, timeout=Nic):
            r, w, x = select.select(r, w, w, timeout)
            zwróć r, w + x, []
    inaczej:
        _select = select.select

    definiuj select(self, timeout=Nic):
        timeout = Nic jeśli timeout jest Nic inaczej maksimum(timeout, 0)
        ready = []
        spróbuj:
            r, w, _ = self._select(self._readers, self._writers, [], timeout)
        wyjąwszy BłądPrzerwania:
            zwróć ready
        r = zbiór_stały(r)
        w = zbiór_stały(w)
        rw = r | w
        fd_to_key_get = self._fd_to_key.get
        dla fd wewnątrz rw:
            key = fd_to_key_get(fd)
            jeśli key:
                events = ((fd wewnątrz r oraz EVENT_READ)
                          | (fd wewnątrz w oraz EVENT_WRITE))
                ready.append((key, events & key.events))
        zwróć ready


klasa _PollLikeSelector(_BaseSelectorImpl):
    """Base class shared between poll, epoll and devpoll selectors."""
    _selector_cls = Nic
    _EVENT_READ = Nic
    _EVENT_WRITE = Nic

    definiuj __init__(self):
        nadklasa().__init__()
        self._selector = self._selector_cls()

    definiuj register(self, fileobj, events, data=Nic):
        key = nadklasa().register(fileobj, events, data)
        poller_events = ((events & EVENT_READ oraz self._EVENT_READ)
                         | (events & EVENT_WRITE oraz self._EVENT_WRITE) )
        spróbuj:
            self._selector.register(key.fd, poller_events)
        wyjąwszy:
            nadklasa().unregister(fileobj)
            podnieś
        zwróć key

    definiuj unregister(self, fileobj):
        key = nadklasa().unregister(fileobj)
        spróbuj:
            self._selector.unregister(key.fd)
        wyjąwszy BłądSystemuOperacyjnego:
            # This can happen if the FD was closed since it
            # was registered.
            pomiń
        zwróć key

    definiuj modify(self, fileobj, events, data=Nic):
        spróbuj:
            key = self._fd_to_key[self._fileobj_lookup(fileobj)]
        wyjąwszy BłądKlucza:
            podnieś BłądKlucza(f"{fileobj!r} nie jest zarejestrowany") od Nic

        changed = Fałsz
        jeśli events != key.events:
            selector_events = ((events & EVENT_READ oraz self._EVENT_READ)
                               | (events & EVENT_WRITE oraz self._EVENT_WRITE))
            spróbuj:
                self._selector.modify(key.fd, selector_events)
            wyjąwszy:
                nadklasa().unregister(fileobj)
                podnieś
            changed = Prawda
        jeśli data != key.data:
            changed = Prawda

        jeśli changed:
            key = key._replace(events=events, data=data)
            self._fd_to_key[key.fd] = key
        zwróć key

    definiuj select(self, timeout=Nic):
        # This is shared between poll() and epoll().
        # epoll() has a different signature and handling of timeout parameter.
        jeśli timeout jest Nic:
            timeout = Nic
        albo_jeśli timeout <= 0:
            timeout = 0
        inaczej:
            # poll() has a resolution of 1 millisecond, round away from
            # zero to wait *at least* timeout seconds.
            timeout = math.ceil(timeout * 1e3)
        ready = []
        spróbuj:
            fd_event_list = self._selector.poll(timeout)
        wyjąwszy BłądPrzerwania:
            zwróć ready

        fd_to_key_get = self._fd_to_key.get
        dla fd, event wewnątrz fd_event_list:
            key = fd_to_key_get(fd)
            jeśli key:
                events = ((event & ~self._EVENT_READ oraz EVENT_WRITE)
                           | (event & ~self._EVENT_WRITE oraz EVENT_READ))
                ready.append((key, events & key.events))
        zwróć ready


jeśli ma_atrybut(select, 'poll'):

    klasa PollSelector(_PollLikeSelector):
        """Poll-based selector."""
        _selector_cls = select.poll
        _EVENT_READ = select.POLLIN
        _EVENT_WRITE = select.POLLOUT


jeśli ma_atrybut(select, 'epoll'):

    _NOT_EPOLLIN = ~select.EPOLLIN
    _NOT_EPOLLOUT = ~select.EPOLLOUT

    klasa EpollSelector(_PollLikeSelector):
        """Epoll-based selector."""
        _selector_cls = select.epoll
        _EVENT_READ = select.EPOLLIN
        _EVENT_WRITE = select.EPOLLOUT

        definiuj fileno(self):
            zwróć self._selector.fileno()

        definiuj select(self, timeout=Nic):
            jeśli timeout jest Nic:
                timeout = -1
            albo_jeśli timeout <= 0:
                timeout = 0
            inaczej:
                # epoll_wait() has a resolution of 1 millisecond, round away
                # from zero to wait *at least* timeout seconds.
                timeout = math.ceil(timeout * 1e3) * 1e-3

            # epoll_wait() expects `maxevents` to be greater than zero;
            # we want to make sure that `select()` can be called when no
            # FD is registered.
            max_ev = długość(self._fd_to_key) albo 1

            ready = []
            spróbuj:
                fd_event_list = self._selector.poll(timeout, max_ev)
            wyjąwszy BłądPrzerwania:
                zwróć ready

            fd_to_key = self._fd_to_key
            dla fd, event wewnątrz fd_event_list:
                key = fd_to_key.get(fd)
                jeśli key:
                    events = ((event & _NOT_EPOLLIN oraz EVENT_WRITE)
                              | (event & _NOT_EPOLLOUT oraz EVENT_READ))
                    ready.append((key, events & key.events))
            zwróć ready

        definiuj close(self):
            self._selector.close()
            nadklasa().close()


jeśli ma_atrybut(select, 'devpoll'):

    klasa DevpollSelector(_PollLikeSelector):
        """Solaris /dev/poll selector."""
        _selector_cls = select.devpoll
        _EVENT_READ = select.POLLIN
        _EVENT_WRITE = select.POLLOUT

        definiuj fileno(self):
            zwróć self._selector.fileno()

        definiuj close(self):
            self._selector.close()
            nadklasa().close()


jeśli ma_atrybut(select, 'kqueue'):

    klasa KqueueSelector(_BaseSelectorImpl):
        """Kqueue-based selector."""

        definiuj __init__(self):
            nadklasa().__init__()
            self._selector = select.kqueue()
            self._max_events = 0

        definiuj fileno(self):
            zwróć self._selector.fileno()

        definiuj register(self, fileobj, events, data=Nic):
            key = nadklasa().register(fileobj, events, data)
            spróbuj:
                jeśli events & EVENT_READ:
                    kev = select.kevent(key.fd, select.KQ_FILTER_READ,
                                        select.KQ_EV_ADD)
                    self._selector.control([kev], 0, 0)
                    self._max_events += 1
                jeśli events & EVENT_WRITE:
                    kev = select.kevent(key.fd, select.KQ_FILTER_WRITE,
                                        select.KQ_EV_ADD)
                    self._selector.control([kev], 0, 0)
                    self._max_events += 1
            wyjąwszy:
                nadklasa().unregister(fileobj)
                podnieś
            zwróć key

        definiuj unregister(self, fileobj):
            key = nadklasa().unregister(fileobj)
            jeśli key.events & EVENT_READ:
                kev = select.kevent(key.fd, select.KQ_FILTER_READ,
                                    select.KQ_EV_DELETE)
                self._max_events -= 1
                spróbuj:
                    self._selector.control([kev], 0, 0)
                wyjąwszy BłądSystemuOperacyjnego:
                    # This can happen if the FD was closed since it
                    # was registered.
                    pomiń
            jeśli key.events & EVENT_WRITE:
                kev = select.kevent(key.fd, select.KQ_FILTER_WRITE,
                                    select.KQ_EV_DELETE)
                self._max_events -= 1
                spróbuj:
                    self._selector.control([kev], 0, 0)
                wyjąwszy BłądSystemuOperacyjnego:
                    # See comment above.
                    pomiń
            zwróć key

        definiuj select(self, timeout=Nic):
            timeout = Nic jeśli timeout jest Nic inaczej maksimum(timeout, 0)
            # If max_ev is 0, kqueue will ignore the timeout. For consistent
            # behavior with the other selector classes, we prevent that here
            # (using max). See https://bugs.python.org/issue29255
            max_ev = self._max_events albo 1
            ready = []
            spróbuj:
                kev_list = self._selector.control(Nic, max_ev, timeout)
            wyjąwszy BłądPrzerwania:
                zwróć ready

            fd_to_key_get = self._fd_to_key.get
            dla kev wewnątrz kev_list:
                fd = kev.ident
                flag = kev.filter
                key = fd_to_key_get(fd)
                jeśli key:
                    events = ((flag == select.KQ_FILTER_READ oraz EVENT_READ)
                              | (flag == select.KQ_FILTER_WRITE oraz EVENT_WRITE))
                    ready.append((key, events & key.events))
            zwróć ready

        definiuj close(self):
            self._selector.close()
            nadklasa().close()


definiuj _can_use(method):
    """Check if we can use the selector depending upon the
    operating system. """
    # Implementation based upon https://github.com/sethmlarson/selectors2/blob/master/selectors2.py
    selector = pobierz_atrybut(select, method, Nic)
    jeśli selector jest Nic:
        # select module does not implement method
        zwróć Fałsz
    # check if the OS and Kernel actually support the method. Call may fail with
    # OSError: [Errno 38] Function not implemented
    spróbuj:
        selector_obj = selector()
        jeśli method == 'poll':
            # check that poll actually works
            selector_obj.poll(0)
        inaczej:
            # close epoll, kqueue, and devpoll fd
            selector_obj.close()
        zwróć Prawda
    wyjąwszy BłądSystemuOperacyjnego:
        zwróć Fałsz


# Choose the best implementation, roughly:
#    epoll|kqueue|devpoll > poll > select.
# select() also can't accept a FD > FD_SETSIZE (usually around 1024)
jeśli _can_use('kqueue'):
    DefaultSelector = KqueueSelector
albo_jeśli _can_use('epoll'):
    DefaultSelector = EpollSelector
albo_jeśli _can_use('devpoll'):
    DefaultSelector = DevpollSelector
albo_jeśli _can_use('poll'):
    DefaultSelector = PollSelector
inaczej:
    DefaultSelector = SelectSelector
