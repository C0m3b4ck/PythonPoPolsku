"""Read/write support for Maildir, mbox, MH, Babyl, and MMDF mailboxes."""

# Notes for authors of new mailbox subclasses:
#
# Remember to fsync() changes to disk before closing a modified file
# or returning from a flush() method.  See functions _sync_flush() and
# _sync_close().

importuj os
importuj time
importuj calendar
importuj socket
importuj errno
importuj copy
importuj warnings
importuj email
importuj email.message
importuj email.generator
importuj io
importuj contextlib
od types importuj GenericAlias
spróbuj:
    importuj fcntl
wyjąwszy BłądImportu:
    fcntl = Nic

__all__ = ['Mailbox', 'Maildir', 'mbox', 'MH', 'Babyl', 'MMDF',
           'Message', 'MaildirMessage', 'mboxMessage', 'MHMessage',
           'BabylMessage', 'MMDFMessage', 'Error', 'NoSuchMailboxError',
           'NotEmptyError', 'ExternalClashError', 'FormatError']

linesep = os.linesep.encode('ascii')

klasa Mailbox:
    """A group of messages in a particular place."""

    definiuj __init__(self, path, factory=Nic, create=Prawda):
        """Initialize a Mailbox instance."""
        self._path = os.path.abspath(os.path.expanduser(path))
        self._factory = factory

    definiuj __enter__(self):
        self.lock()
        zwróć self

    definiuj __exit__(self, type, value, traceback):
        self.close()

    definiuj add(self, message):
        """Add message and return assigned key."""
        podnieś BłądNiezaimplementowania('Metoda musi być zaimplementowana przez podklasę')

    definiuj remove(self, key):
        """Remove the keyed message; raise KeyError if it doesn't exist."""
        podnieś BłądNiezaimplementowania('Metoda musi być zaimplementowana przez podklasę')

    definiuj __delitem__(self, key):
        self.remove(key)

    definiuj discard(self, key):
        """If the keyed message exists, remove it."""
        spróbuj:
            self.remove(key)
        wyjąwszy BłądKlucza:
            pomiń

    definiuj __setitem__(self, key, message):
        """Replace the keyed message; raise KeyError if it doesn't exist."""
        podnieś BłądNiezaimplementowania('Metoda musi być zaimplementowana przez podklasę')

    definiuj get(self, key, default=Nic):
        """Return the keyed message, or default if it doesn't exist."""
        spróbuj:
            zwróć self.__getitem__(key)
        wyjąwszy BłądKlucza:
            zwróć default

    definiuj __getitem__(self, key):
        """Return the keyed message; raise KeyError if it doesn't exist."""
        jeśli nie self._factory:
            zwróć self.get_message(key)
        inaczej:
            przy contextlib.closing(self.get_file(key)) jako file:
                zwróć self._factory(file)

    definiuj get_message(self, key):
        """Return a Message representation or raise a KeyError."""
        podnieś BłądNiezaimplementowania('Metoda musi być zaimplementowana przez podklasę')

    definiuj get_string(self, key):
        """Return a string representation or raise a KeyError.

        Uses email.message.Message to create a 7bit clean string
        representation of the message."""
        zwróć email.message_from_bytes(self.get_bytes(key)).as_string()

    definiuj get_bytes(self, key):
        """Return a byte string representation or raise a KeyError."""
        podnieś BłądNiezaimplementowania('Metoda musi być zaimplementowana przez podklasę')

    definiuj get_file(self, key):
        """Return a file-like representation or raise a KeyError."""
        podnieś BłądNiezaimplementowania('Metoda musi być zaimplementowana przez podklasę')

    definiuj iterkeys(self):
        """Return an iterator over keys."""
        podnieś BłądNiezaimplementowania('Metoda musi być zaimplementowana przez podklasę')

    definiuj keys(self):
        """Return a list of keys."""
        zwróć lista(self.iterkeys())

    definiuj itervalues(self):
        """Return an iterator over all messages."""
        dla key wewnątrz self.iterkeys():
            spróbuj:
                value = self[key]
            wyjąwszy BłądKlucza:
                kontynuuj
            wydaj value

    definiuj __iter__(self):
        zwróć self.itervalues()

    definiuj values(self):
        """Return a list of messages. Memory intensive."""
        zwróć lista(self.itervalues())

    definiuj iteritems(self):
        """Return an iterator over (key, message) tuples."""
        dla key wewnątrz self.iterkeys():
            spróbuj:
                value = self[key]
            wyjąwszy BłądKlucza:
                kontynuuj
            wydaj (key, value)

    definiuj items(self):
        """Return a list of (key, message) tuples. Memory intensive."""
        zwróć lista(self.iteritems())

    definiuj __contains__(self, key):
        """Return True if the keyed message exists, False otherwise."""
        podnieś BłądNiezaimplementowania('Metoda musi być zaimplementowana przez podklasę')

    definiuj __len__(self):
        """Return a count of messages in the mailbox."""
        podnieś BłądNiezaimplementowania('Metoda musi być zaimplementowana przez podklasę')

    definiuj clear(self):
        """Delete all messages."""
        dla key wewnątrz self.keys():
            self.discard(key)

    definiuj pop(self, key, default=Nic):
        """Delete the keyed message and return it, or default."""
        spróbuj:
            result = self[key]
        wyjąwszy BłądKlucza:
            zwróć default
        self.discard(key)
        zwróć result

    definiuj popitem(self):
        """Delete an arbitrary (key, message) pair and return it."""
        dla key wewnątrz self.iterkeys():
            zwróć (key, self.pop(key))     # This is only run once.
        inaczej:
            podnieś BłądKlucza('Brak wiadomości w skrzynce')

    definiuj update(self, arg=Nic):
        """Change the messages that correspond to certain keys."""
        jeśli ma_atrybut(arg, 'iteritems'):
            source = arg.iteritems()
        albo_jeśli ma_atrybut(arg, 'items'):
            source = arg.items()
        inaczej:
            source = arg
        bad_key = Fałsz
        dla key, message wewnątrz source:
            spróbuj:
                self[key] = message
            wyjąwszy BłądKlucza:
                bad_key = Prawda
        jeśli bad_key:
            podnieś BłądKlucza('Brak wiadomości z kluczami')

    definiuj flush(self):
        """Write any pending changes to the disk."""
        podnieś BłądNiezaimplementowania('Metoda musi być zaimplementowana przez podklasę')

    definiuj lock(self):
        """Lock the mailbox."""
        podnieś BłądNiezaimplementowania('Metoda musi być zaimplementowana przez podklasę')

    definiuj unlock(self):
        """Unlock the mailbox if it is locked."""
        podnieś BłądNiezaimplementowania('Metoda musi być zaimplementowana przez podklasę')

    definiuj close(self):
        """Flush and close the mailbox."""
        podnieś BłądNiezaimplementowania('Metoda musi być zaimplementowana przez podklasę')

    definiuj _string_to_bytes(self, message):
        # If a message is not 7bit clean, we refuse to handle it since it
        # likely came from reading invalid messages in text mode, and that way
        # lies mojibake.
        spróbuj:
            zwróć message.encode('ascii')
        wyjąwszy BłądUnicode:
            podnieś BłądWartości("Wejście tekstowe musi zawierać tylko ASCII; użyj zamiast tego bytes albo Message")

    # Whether each message must end in a newline
    _append_newline = Fałsz

    definiuj _dump_message(self, message, target, mangle_from_=Fałsz):
        # This assumes the target file is open in binary mode.
        """Dump message contents to target file."""
        jeśli jest_instancją(message, email.message.Message):
            buffer = io.BytesIO()
            gen = email.generator.BytesGenerator(buffer, mangle_from_, 0)
            gen.flatten(message)
            buffer.seek(0)
            data = buffer.read()
            data = data.replace(b'\n', linesep)
            target.write(data)
            jeśli self._append_newline oraz nie data.endswith(linesep):
                # Make sure the message ends with a newline
                target.write(linesep)
        albo_jeśli jest_instancją(message, (tekst, bajty, io.StringIO)):
            jeśli jest_instancją(message, io.StringIO):
                warnings.warn("Użycie wejścia StringIO jest przestarzałe, użyj zamiast tego BytesIO", OstrzeżeniePrzestarzenia, 3)
                message = message.getvalue()
            jeśli jest_instancją(message, tekst):
                message = self._string_to_bytes(message)
            jeśli mangle_from_:
                message = message.replace(b'\nFrom ', b'\n>From ')
            message = message.replace(b'\n', linesep)
            target.write(message)
            jeśli self._append_newline oraz nie message.endswith(linesep):
                # Make sure the message ends with a newline
                target.write(linesep)
        albo_jeśli ma_atrybut(message, 'read'):
            jeśli ma_atrybut(message, 'buffer'):
                warnings.warn("Użycie plików w trybie tekstowym jest przestarzałe, użyj zamiast tego pliku w trybie binarnym", OstrzeżeniePrzestarzenia, 3)
                message = message.buffer
            lastline = Nic
            dopóki Prawda:
                line = message.readline()
                # Universal newline support.
                jeśli line.endswith(b'\r\n'):
                    line = line[:-2] + b'\n'
                albo_jeśli line.endswith(b'\r'):
                    line = line[:-1] + b'\n'
                jeśli nie line:
                    przerwij
                jeśli mangle_from_ oraz line.startswith(b'From '):
                    line = b'>From ' + line[5:]
                line = line.replace(b'\n', linesep)
                target.write(line)
                lastline = line
            jeśli self._append_newline oraz lastline oraz nie lastline.endswith(linesep):
                # Make sure the message ends with a newline
                target.write(linesep)
        inaczej:
            podnieś BłądTypu('Nieprawidłowy typ wiadomości: %s' % rodzaj(message))

    __class_getitem__ = metoda_klasowa(GenericAlias)


klasa Maildir(Mailbox):
    """A qmail-style Maildir mailbox."""

    colon = ':'

    definiuj __init__(self, dirname, factory=Nic, create=Prawda):
        """Initialize a Maildir instance."""
        Mailbox.__init__(self, dirname, factory, create)
        self._paths = {
            'tmp': os.path.join(self._path, 'tmp'),
            'new': os.path.join(self._path, 'new'),
            'cur': os.path.join(self._path, 'cur'),
            }
        jeśli nie os.path.exists(self._path):
            jeśli create:
                os.mkdir(self._path, 0o700)
                dla path wewnątrz self._paths.values():
                    os.mkdir(path, 0o700)
            inaczej:
                podnieś NoSuchMailboxError(self._path)
        self._toc = {}
        self._toc_mtimes = {'cur': 0, 'new': 0}
        self._last_read = 0         # Records last time we read cur/new
        self._skewfactor = 0.1      # Adjust if os/fs clocks are skewing

    definiuj add(self, message):
        """Add message and return assigned key."""
        tmp_file = self._create_tmp()
        spróbuj:
            self._dump_message(message, tmp_file)
        wyjąwszy BłądPodstawowy:
            tmp_file.close()
            os.remove(tmp_file.name)
            podnieś
        _sync_close(tmp_file)
        jeśli jest_instancją(message, MaildirMessage):
            subdir = message.get_subdir()
            suffix = self.colon + message.get_info()
            jeśli suffix == self.colon:
                suffix = ''
        inaczej:
            subdir = 'new'
            suffix = ''
        uniq = os.path.basename(tmp_file.name).split(self.colon)[0]
        dest = os.path.join(self._path, subdir, uniq + suffix)
        jeśli jest_instancją(message, MaildirMessage):
            os.utime(tmp_file.name,
                     (os.path.getatime(tmp_file.name), message.get_date()))
        # No file modification should be done after the file is moved to its
        # final position in order to prevent race conditions with changes
        # from other programs
        spróbuj:
            spróbuj:
                os.link(tmp_file.name, dest)
            wyjąwszy (BłądAtrybutu, BłądUprawnień):
                os.rename(tmp_file.name, dest)
            inaczej:
                os.remove(tmp_file.name)
        wyjąwszy BłądSystemuOperacyjnego jako e:
            os.remove(tmp_file.name)
            jeśli e.errno == errno.EEXIST:
                podnieś ExternalClashError('Kolizja nazwy z istniejącą wiadomością: %s'
                                         % dest)
            inaczej:
                podnieś
        zwróć uniq

    definiuj remove(self, key):
        """Remove the keyed message; raise KeyError if it doesn't exist."""
        os.remove(os.path.join(self._path, self._lookup(key)))

    definiuj discard(self, key):
        """If the keyed message exists, remove it."""
        # This overrides an inapplicable implementation in the superclass.
        spróbuj:
            self.remove(key)
        wyjąwszy (BłądKlucza, NieZnalezionoPliku):
            pomiń

    definiuj __setitem__(self, key, message):
        """Replace the keyed message; raise KeyError if it doesn't exist."""
        old_subpath = self._lookup(key)
        temp_key = self.add(message)
        temp_subpath = self._lookup(temp_key)
        jeśli jest_instancją(message, MaildirMessage):
            # temp's subdir and suffix were specified by message.
            dominant_subpath = temp_subpath
        inaczej:
            # temp's subdir and suffix were defaults from add().
            dominant_subpath = old_subpath
        subdir = os.path.dirname(dominant_subpath)
        jeśli self.colon wewnątrz dominant_subpath:
            suffix = self.colon + dominant_subpath.split(self.colon)[-1]
        inaczej:
            suffix = ''
        self.discard(key)
        tmp_path = os.path.join(self._path, temp_subpath)
        new_path = os.path.join(self._path, subdir, key + suffix)
        jeśli jest_instancją(message, MaildirMessage):
            os.utime(tmp_path,
                     (os.path.getatime(tmp_path), message.get_date()))
        # No file modification should be done after the file is moved to its
        # final position in order to prevent race conditions with changes
        # from other programs
        os.rename(tmp_path, new_path)

    definiuj get_message(self, key):
        """Return a Message representation or raise a KeyError."""
        subpath = self._lookup(key)
        przy otwórz(os.path.join(self._path, subpath), 'rb') jako f:
            jeśli self._factory:
                msg = self._factory(f)
            inaczej:
                msg = MaildirMessage(f)
        subdir, name = os.path.split(subpath)
        msg.set_subdir(subdir)
        jeśli self.colon wewnątrz name:
            msg.set_info(name.split(self.colon)[-1])
        msg.set_date(os.path.getmtime(os.path.join(self._path, subpath)))
        zwróć msg

    definiuj get_bytes(self, key):
        """Return a bytes representation or raise a KeyError."""
        przy otwórz(os.path.join(self._path, self._lookup(key)), 'rb') jako f:
            zwróć f.read().replace(linesep, b'\n')

    definiuj get_file(self, key):
        """Return a file-like representation or raise a KeyError."""
        f = otwórz(os.path.join(self._path, self._lookup(key)), 'rb')
        zwróć _ProxyFile(f)

    definiuj get_info(self, key):
        """Get the keyed message's "info" as a string."""
        subpath = self._lookup(key)
        jeśli self.colon wewnątrz subpath:
            zwróć subpath.split(self.colon)[-1]
        zwróć ''

    definiuj set_info(self, key, info: tekst):
        """Set the keyed message's "info" string."""
        jeśli nie jest_instancją(info, tekst):
            podnieś BłądTypu(f'info musi być tekstem: {rodzaj(info)}')
        old_subpath = self._lookup(key)
        new_subpath = old_subpath.split(self.colon)[0]
        jeśli info:
            new_subpath += self.colon + info
        jeśli new_subpath == old_subpath:
            zwróć
        old_path = os.path.join(self._path, old_subpath)
        new_path = os.path.join(self._path, new_subpath)
        os.rename(old_path, new_path)
        self._toc[key] = new_subpath

    definiuj get_flags(self, key):
        """Return as a string the standard flags that are set on the keyed message."""
        info = self.get_info(key)
        jeśli info.startswith('2,'):
            zwróć info[2:]
        zwróć ''

    definiuj set_flags(self, key, flags: tekst):
        """Set the given flags and unset all others on the keyed message."""
        jeśli nie jest_instancją(flags, tekst):
            podnieś BłądTypu(f'flags musi być tekstem: {rodzaj(flags)}')
        # TODO: check if flags are valid standard flag characters?
        self.set_info(key, '2,' + ''.join(posortuj(zbiór(flags))))

    definiuj add_flag(self, key, flag: tekst):
        """Set the given flag(s) without changing others on the keyed message."""
        jeśli nie jest_instancją(flag, tekst):
            podnieś BłądTypu(f'flag musi być tekstem: {rodzaj(flag)}')
        # TODO: check that flag is a valid standard flag character?
        self.set_flags(key, ''.join(zbiór(self.get_flags(key)) | zbiór(flag)))

    definiuj remove_flag(self, key, flag: tekst):
        """Unset the given string flag(s) without changing others on the keyed message."""
        jeśli nie jest_instancją(flag, tekst):
            podnieś BłądTypu(f'flag musi być tekstem: {rodzaj(flag)}')
        jeśli self.get_flags(key):
            self.set_flags(key, ''.join(zbiór(self.get_flags(key)) - zbiór(flag)))

    definiuj iterkeys(self):
        """Return an iterator over keys."""
        self._refresh()
        dla key wewnątrz self._toc:
            spróbuj:
                self._lookup(key)
            wyjąwszy BłądKlucza:
                kontynuuj
            wydaj key

    definiuj __contains__(self, key):
        """Return True if the keyed message exists, False otherwise."""
        self._refresh()
        zwróć key wewnątrz self._toc

    definiuj __len__(self):
        """Return a count of messages in the mailbox."""
        self._refresh()
        zwróć długość(self._toc)

    definiuj flush(self):
        """Write any pending changes to disk."""
        # Maildir changes are always written immediately, so there's nothing
        # to do.
        pomiń

    definiuj lock(self):
        """Lock the mailbox."""
        zwróć

    definiuj unlock(self):
        """Unlock the mailbox if it is locked."""
        zwróć

    definiuj close(self):
        """Flush and close the mailbox."""
        zwróć

    definiuj list_folders(self):
        """Return a list of folder names."""
        result = []
        dla entry wewnątrz os.listdir(self._path):
            jeśli długość(entry) > 1 oraz entry[0] == '.' oraz \
               os.path.isdir(os.path.join(self._path, entry)):
                result.append(entry[1:])
        zwróć result

    definiuj get_folder(self, folder):
        """Return a Maildir instance for the named folder."""
        zwróć Maildir(os.path.join(self._path, '.' + folder),
                       factory=self._factory,
                       create=Fałsz)

    definiuj add_folder(self, folder):
        """Create a folder and return a Maildir instance representing it."""
        path = os.path.join(self._path, '.' + folder)
        result = Maildir(path, factory=self._factory)
        maildirfolder_path = os.path.join(path, 'maildirfolder')
        jeśli nie os.path.exists(maildirfolder_path):
            os.close(os.open(maildirfolder_path, os.O_CREAT | os.O_WRONLY,
                0o666))
        zwróć result

    definiuj remove_folder(self, folder):
        """Delete the named folder, which must be empty."""
        path = os.path.join(self._path, '.' + folder)
        dla entry wewnątrz os.listdir(os.path.join(path, 'new')) + \
                     os.listdir(os.path.join(path, 'cur')):
            jeśli długość(entry) < 1 albo entry[0] != '.':
                podnieś NotEmptyError('Katalog zawiera wiadomość/-e: %s' % folder)
        dla entry wewnątrz os.listdir(path):
            jeśli entry != 'new' oraz entry != 'cur' oraz entry != 'tmp' oraz \
               os.path.isdir(os.path.join(path, entry)):
                podnieś NotEmptyError("Katalog zawiera podkatalog '%s': %s" %
                                    (folder, entry))
        dla root, dirs, files wewnątrz os.walk(path, topdown=Fałsz):
            dla entry wewnątrz files:
                os.remove(os.path.join(root, entry))
            dla entry wewnątrz dirs:
                os.rmdir(os.path.join(root, entry))
        os.rmdir(path)

    definiuj clean(self):
        """Delete old files in "tmp"."""
        now = time.time()
        dla entry wewnątrz os.listdir(os.path.join(self._path, 'tmp')):
            path = os.path.join(self._path, 'tmp', entry)
            jeśli now - os.path.getatime(path) > 129600:   # 60 * 60 * 36
                os.remove(path)

    _count = 1  # This is used to generate unique file names.

    definiuj _create_tmp(self):
        """Create a file in the tmp subdirectory and open and return it."""
        now = time.time()
        hostname = socket.gethostname()
        jeśli '/' wewnątrz hostname:
            hostname = hostname.replace('/', r'\057')
        jeśli ':' wewnątrz hostname:
            hostname = hostname.replace(':', r'\072')
        uniq = "%s.M%sP%sQ%s.%s" % (liczba_całkowita(now), liczba_całkowita(now % 1 * 1e6), os.getpid(),
                                    Maildir._count, hostname)
        path = os.path.join(self._path, 'tmp', uniq)
        spróbuj:
            os.stat(path)
        wyjąwszy NieZnalezionoPliku:
            Maildir._count += 1
            spróbuj:
                zwróć _create_carefully(path)
            wyjąwszy PlikIstnieje:
                pomiń

        # Fall through to here if stat succeeded or open raised EEXIST.
        podnieś ExternalClashError('Kolizja nazw uniemożliwiła utworzenie pliku: %s' %
                                 path)

    definiuj _refresh(self):
        """Update table of contents mapping."""
        # If it has been less than two seconds since the last _refresh() call,
        # we have to unconditionally re-read the mailbox just in case it has
        # been modified, because os.path.mtime() has a 2 sec resolution in the
        # most common worst case (FAT) and a 1 sec resolution typically.  This
        # results in a few unnecessary re-reads when _refresh() is called
        # multiple times in that interval, but once the clock ticks over, we
        # will only re-read as needed.  Because the filesystem might be being
        # served by an independent system with its own clock, we record and
        # compare with the mtimes from the filesystem.  Because the other
        # system's clock might be skewing relative to our clock, we add an
        # extra delta to our wait.  The default is one tenth second, but is an
        # instance variable and so can be adjusted if dealing with a
        # particularly skewed or irregular system.
        jeśli time.time() - self._last_read > 2 + self._skewfactor:
            refresh = Fałsz
            dla subdir wewnątrz self._toc_mtimes:
                mtime = os.path.getmtime(self._paths[subdir])
                jeśli mtime > self._toc_mtimes[subdir]:
                    refresh = Prawda
                self._toc_mtimes[subdir] = mtime
            jeśli nie refresh:
                zwróć
        # Refresh toc
        self._toc = {}
        dla subdir wewnątrz self._toc_mtimes:
            path = self._paths[subdir]
            dla entry wewnątrz os.listdir(path):
                jeśli entry.startswith('.'):
                    kontynuuj
                p = os.path.join(path, entry)
                jeśli os.path.isdir(p):
                    kontynuuj
                uniq = entry.split(self.colon)[0]
                self._toc[uniq] = os.path.join(subdir, entry)
        self._last_read = time.time()

    definiuj _lookup(self, key):
        """Use TOC to return subpath for given key, or raise a KeyError."""
        spróbuj:
            jeśli os.path.exists(os.path.join(self._path, self._toc[key])):
                zwróć self._toc[key]
        wyjąwszy BłądKlucza:
            pomiń
        self._refresh()
        spróbuj:
            zwróć self._toc[key]
        wyjąwszy BłądKlucza:
            podnieś BłądKlucza('Brak wiadomości o kluczu: %s' % key) od Nic

    # This method is for backward compatibility only.
    definiuj next(self):
        """Return the next message in a one-time iteration."""
        jeśli nie ma_atrybut(self, '_onetime_keys'):
            self._onetime_keys = self.iterkeys()
        dopóki Prawda:
            spróbuj:
                zwróć self[następny(self._onetime_keys)]
            wyjąwszy ZatrzymanieIteracji:
                zwróć Nic
            wyjąwszy BłądKlucza:
                kontynuuj


klasa _singlefileMailbox(Mailbox):
    """A single-file mailbox."""

    definiuj __init__(self, path, factory=Nic, create=Prawda):
        """Initialize a single-file mailbox."""
        Mailbox.__init__(self, path, factory, create)
        spróbuj:
            f = otwórz(self._path, 'rb+')
        wyjąwszy BłądSystemuOperacyjnego jako e:
            jeśli e.errno == errno.ENOENT:
                jeśli create:
                    f = otwórz(self._path, 'wb+')
                inaczej:
                    podnieś NoSuchMailboxError(self._path)
            albo_jeśli e.errno wewnątrz (errno.EACCES, errno.EROFS):
                f = otwórz(self._path, 'rb')
            inaczej:
                podnieś
        self._file = f
        self._toc = Nic
        self._next_key = 0
        self._pending = Fałsz       # No changes require rewriting the file.
        self._pending_sync = Fałsz  # No need to sync the file
        self._locked = Fałsz
        self._file_length = Nic    # Used to record mailbox size

    definiuj add(self, message):
        """Add message and return assigned key."""
        self._lookup()
        self._toc[self._next_key] = self._append_message(message)
        self._next_key += 1
        # _append_message appends the message to the mailbox file. We
        # don't need a full rewrite + rename, sync is enough.
        self._pending_sync = Prawda
        zwróć self._next_key - 1

    definiuj remove(self, key):
        """Remove the keyed message; raise KeyError if it doesn't exist."""
        self._lookup(key)
        usuń self._toc[key]
        self._pending = Prawda

    definiuj __setitem__(self, key, message):
        """Replace the keyed message; raise KeyError if it doesn't exist."""
        self._lookup(key)
        self._toc[key] = self._append_message(message)
        self._pending = Prawda

    definiuj iterkeys(self):
        """Return an iterator over keys."""
        self._lookup()
        wydaj od self._toc.keys()

    definiuj __contains__(self, key):
        """Return True if the keyed message exists, False otherwise."""
        self._lookup()
        zwróć key wewnątrz self._toc

    definiuj __len__(self):
        """Return a count of messages in the mailbox."""
        self._lookup()
        zwróć długość(self._toc)

    definiuj lock(self):
        """Lock the mailbox."""
        jeśli nie self._locked:
            _lock_file(self._file)
            self._locked = Prawda

    definiuj unlock(self):
        """Unlock the mailbox if it is locked."""
        jeśli self._locked:
            _unlock_file(self._file)
            self._locked = Fałsz

    definiuj flush(self):
        """Write any pending changes to disk."""
        jeśli nie self._pending:
            jeśli self._pending_sync:
                # Messages have only been added, so syncing the file
                # is enough.
                _sync_flush(self._file)
                self._pending_sync = Fałsz
            zwróć

        # In order to be writing anything out at all, self._toc must
        # already have been generated (and presumably has been modified
        # by adding or deleting an item).
        zapewnij self._toc jest nie Nic

        # Check length of self._file; if it's changed, some other process
        # has modified the mailbox since we scanned it.
        self._file.seek(0, 2)
        cur_len = self._file.tell()
        jeśli cur_len != self._file_length:
            podnieś ExternalClashError('Rozmiar pliku skrzynki zmienił się (oczekiwano %i, znaleziono %i)' %
                                     (self._file_length, cur_len))

        new_file = _create_temporary(self._path)
        spróbuj:
            new_toc = {}
            self._pre_mailbox_hook(new_file)
            dla key wewnątrz posortuj(self._toc.keys()):
                start, stop = self._toc[key]
                self._file.seek(start)
                self._pre_message_hook(new_file)
                new_start = new_file.tell()
                dopóki Prawda:
                    buffer = self._file.read(minimum(4096,
                                                 stop - self._file.tell()))
                    jeśli nie buffer:
                        przerwij
                    new_file.write(buffer)
                new_toc[key] = (new_start, new_file.tell())
                self._post_message_hook(new_file)
            self._file_length = new_file.tell()
        wyjąwszy:
            new_file.close()
            os.remove(new_file.name)
            podnieś
        _sync_close(new_file)
        # self._file is about to get replaced, so no need to sync.
        self._file.close()
        # Make sure the new file's mode and owner are the same as the old file's
        info = os.stat(self._path)
        os.chmod(new_file.name, info.st_mode)
        spróbuj:
            os.chown(new_file.name, info.st_uid, info.st_gid)
        wyjąwszy (BłądAtrybutu, BłądSystemuOperacyjnego):
            pomiń
        spróbuj:
            os.rename(new_file.name, self._path)
        wyjąwszy PlikIstnieje:
            os.remove(self._path)
            os.rename(new_file.name, self._path)
        self._file = otwórz(self._path, 'rb+')
        self._toc = new_toc
        self._pending = Fałsz
        self._pending_sync = Fałsz
        jeśli self._locked:
            _lock_file(self._file, dotlock=Fałsz)

    definiuj _pre_mailbox_hook(self, f):
        """Called before writing the mailbox to file f."""
        zwróć

    definiuj _pre_message_hook(self, f):
        """Called before writing each message to file f."""
        zwróć

    definiuj _post_message_hook(self, f):
        """Called after writing each message to file f."""
        zwróć

    definiuj close(self):
        """Flush and close the mailbox."""
        spróbuj:
            self.flush()
        w_końcu:
            spróbuj:
                jeśli self._locked:
                    self.unlock()
            w_końcu:
                self._file.close()  # Sync has been done by self.flush() above.

    definiuj _lookup(self, key=Nic):
        """Return (start, stop) or raise KeyError."""
        jeśli self._toc jest Nic:
            self._generate_toc()
        jeśli key jest nie Nic:
            spróbuj:
                zwróć self._toc[key]
            wyjąwszy BłądKlucza:
                podnieś BłądKlucza('Brak wiadomości o kluczu: %s' % key) od Nic

    definiuj _append_message(self, message):
        """Append message to mailbox and return (start, stop) offsets."""
        self._file.seek(0, 2)
        before = self._file.tell()
        jeśli długość(self._toc) == 0 oraz nie self._pending:
            # This is the first message, and the _pre_mailbox_hook
            # hasn't yet been called. If self._pending is True,
            # messages have been removed, so _pre_mailbox_hook must
            # have been called already.
            self._pre_mailbox_hook(self._file)
        spróbuj:
            self._pre_message_hook(self._file)
            offsets = self._install_message(message)
            self._post_message_hook(self._file)
        wyjąwszy BłądPodstawowy:
            self._file.truncate(before)
            podnieś
        self._file.flush()
        self._file_length = self._file.tell()  # Record current length of mailbox
        zwróć offsets



klasa _mboxMMDF(_singlefileMailbox):
    """An mbox or MMDF mailbox."""

    _mangle_from_ = Prawda

    definiuj get_message(self, key):
        """Return a Message representation or raise a KeyError."""
        start, stop = self._lookup(key)
        self._file.seek(start)
        from_line = self._file.readline().replace(linesep, b'').decode('ascii')
        string = self._file.read(stop - self._file.tell())
        msg = self._message_factory(string.replace(linesep, b'\n'))
        msg.set_unixfrom(from_line)
        msg.set_from(from_line[5:])
        zwróć msg

    definiuj get_string(self, key, from_=Fałsz):
        """Return a string representation or raise a KeyError."""
        zwróć email.message_from_bytes(
            self.get_bytes(key, from_)).as_string(unixfrom=from_)

    definiuj get_bytes(self, key, from_=Fałsz):
        """Return a string representation or raise a KeyError."""
        start, stop = self._lookup(key)
        self._file.seek(start)
        jeśli nie from_:
            self._file.readline()
        string = self._file.read(stop - self._file.tell())
        zwróć string.replace(linesep, b'\n')

    definiuj get_file(self, key, from_=Fałsz):
        """Return a file-like representation or raise a KeyError."""
        start, stop = self._lookup(key)
        self._file.seek(start)
        jeśli nie from_:
            self._file.readline()
        zwróć _PartialFile(self._file, self._file.tell(), stop)

    definiuj _install_message(self, message):
        """Format a message and blindly write to self._file."""
        from_line = Nic
        jeśli jest_instancją(message, tekst):
            message = self._string_to_bytes(message)
        jeśli jest_instancją(message, bajty) oraz message.startswith(b'From '):
            newline = message.find(b'\n')
            jeśli newline != -1:
                from_line = message[:newline]
                message = message[newline + 1:]
            inaczej:
                from_line = message
                message = b''
        albo_jeśli jest_instancją(message, _mboxMMDFMessage):
            author = message.get_from().encode('ascii')
            from_line = b'From ' + author
        albo_jeśli jest_instancją(message, email.message.Message):
            from_line = message.get_unixfrom()  # May be None.
            jeśli from_line jest nie Nic:
                from_line = from_line.encode('ascii')
        jeśli from_line jest Nic:
            from_line = b'From MAILER-DAEMON ' + time.asctime(time.gmtime()).encode()
        start = self._file.tell()
        self._file.write(from_line + linesep)
        self._dump_message(message, self._file, self._mangle_from_)
        stop = self._file.tell()
        zwróć (start, stop)


klasa mbox(_mboxMMDF):
    """A classic mbox mailbox."""

    _mangle_from_ = Prawda

    # All messages must end in a newline character, and
    # _post_message_hooks outputs an empty line between messages.
    _append_newline = Prawda

    definiuj __init__(self, path, factory=Nic, create=Prawda):
        """Initialize an mbox mailbox."""
        self._message_factory = mboxMessage
        _mboxMMDF.__init__(self, path, factory, create)

    definiuj _post_message_hook(self, f):
        """Called after writing each message to file f."""
        f.write(linesep)

    definiuj _generate_toc(self):
        """Generate key-to-(start, stop) table of contents."""
        starts, stops = [], []
        last_was_empty = Fałsz
        self._file.seek(0)
        dopóki Prawda:
            line_pos = self._file.tell()
            line = self._file.readline()
            jeśli line.startswith(b'From '):
                jeśli długość(stops) < długość(starts):
                    jeśli last_was_empty:
                        stops.append(line_pos - długość(linesep))
                    inaczej:
                        # The last line before the "From " line wasn't
                        # blank, but we consider it a start of a
                        # message anyway.
                        stops.append(line_pos)
                starts.append(line_pos)
                last_was_empty = Fałsz
            albo_jeśli nie line:
                jeśli last_was_empty:
                    stops.append(line_pos - długość(linesep))
                inaczej:
                    stops.append(line_pos)
                przerwij
            albo_jeśli line == linesep:
                last_was_empty = Prawda
            inaczej:
                last_was_empty = Fałsz
        self._toc = słownik(wylicz(spakuj(starts, stops)))
        self._next_key = długość(self._toc)
        self._file_length = self._file.tell()


klasa MMDF(_mboxMMDF):
    """An MMDF mailbox."""

    definiuj __init__(self, path, factory=Nic, create=Prawda):
        """Initialize an MMDF mailbox."""
        self._message_factory = MMDFMessage
        _mboxMMDF.__init__(self, path, factory, create)

    definiuj _pre_message_hook(self, f):
        """Called before writing each message to file f."""
        f.write(b'\001\001\001\001' + linesep)

    definiuj _post_message_hook(self, f):
        """Called after writing each message to file f."""
        f.write(linesep + b'\001\001\001\001' + linesep)

    definiuj _generate_toc(self):
        """Generate key-to-(start, stop) table of contents."""
        starts, stops = [], []
        self._file.seek(0)
        next_pos = 0
        dopóki Prawda:
            line_pos = next_pos
            line = self._file.readline()
            next_pos = self._file.tell()
            jeśli line.startswith(b'\001\001\001\001' + linesep):
                starts.append(next_pos)
                dopóki Prawda:
                    line_pos = next_pos
                    line = self._file.readline()
                    next_pos = self._file.tell()
                    jeśli line == b'\001\001\001\001' + linesep:
                        stops.append(line_pos - długość(linesep))
                        przerwij
                    albo_jeśli nie line:
                        stops.append(line_pos)
                        przerwij
            albo_jeśli nie line:
                przerwij
        self._toc = słownik(wylicz(spakuj(starts, stops)))
        self._next_key = długość(self._toc)
        self._file.seek(0, 2)
        self._file_length = self._file.tell()


klasa MH(Mailbox):
    """An MH mailbox."""

    definiuj __init__(self, path, factory=Nic, create=Prawda):
        """Initialize an MH instance."""
        Mailbox.__init__(self, path, factory, create)
        jeśli nie os.path.exists(self._path):
            jeśli create:
                os.mkdir(self._path, 0o700)
                os.close(os.open(os.path.join(self._path, '.mh_sequences'),
                                 os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
            inaczej:
                podnieś NoSuchMailboxError(self._path)
        self._locked = Fałsz

    definiuj add(self, message):
        """Add message and return assigned key."""
        keys = self.keys()
        jeśli długość(keys) == 0:
            new_key = 1
        inaczej:
            new_key = maksimum(keys) + 1
        new_path = os.path.join(self._path, tekst(new_key))
        f = _create_carefully(new_path)
        closed = Fałsz
        spróbuj:
            jeśli self._locked:
                _lock_file(f)
            spróbuj:
                spróbuj:
                    self._dump_message(message, f)
                wyjąwszy BłądPodstawowy:
                    # Unlock and close so it can be deleted on Windows
                    jeśli self._locked:
                        _unlock_file(f)
                    _sync_close(f)
                    closed = Prawda
                    os.remove(new_path)
                    podnieś
                jeśli jest_instancją(message, MHMessage):
                    self._dump_sequences(message, new_key)
            w_końcu:
                jeśli self._locked:
                    _unlock_file(f)
        w_końcu:
            jeśli nie closed:
                _sync_close(f)
        zwróć new_key

    definiuj remove(self, key):
        """Remove the keyed message; raise KeyError if it doesn't exist."""
        path = os.path.join(self._path, tekst(key))
        spróbuj:
            f = otwórz(path, 'rb+')
        wyjąwszy BłądSystemuOperacyjnego jako e:
            jeśli e.errno == errno.ENOENT:
                podnieś BłądKlucza('Brak wiadomości o kluczu: %s' % key)
            inaczej:
                podnieś
        inaczej:
            f.close()
            os.remove(path)

    definiuj __setitem__(self, key, message):
        """Replace the keyed message; raise KeyError if it doesn't exist."""
        path = os.path.join(self._path, tekst(key))
        spróbuj:
            f = otwórz(path, 'rb+')
        wyjąwszy BłądSystemuOperacyjnego jako e:
            jeśli e.errno == errno.ENOENT:
                podnieś BłądKlucza('Brak wiadomości o kluczu: %s' % key)
            inaczej:
                podnieś
        spróbuj:
            jeśli self._locked:
                _lock_file(f)
            spróbuj:
                os.close(os.open(path, os.O_WRONLY | os.O_TRUNC))
                self._dump_message(message, f)
                jeśli jest_instancją(message, MHMessage):
                    self._dump_sequences(message, key)
            w_końcu:
                jeśli self._locked:
                    _unlock_file(f)
        w_końcu:
            _sync_close(f)

    definiuj get_message(self, key):
        """Return a Message representation or raise a KeyError."""
        spróbuj:
            jeśli self._locked:
                f = otwórz(os.path.join(self._path, tekst(key)), 'rb+')
            inaczej:
                f = otwórz(os.path.join(self._path, tekst(key)), 'rb')
        wyjąwszy BłądSystemuOperacyjnego jako e:
            jeśli e.errno == errno.ENOENT:
                podnieś BłądKlucza('Brak wiadomości o kluczu: %s' % key)
            inaczej:
                podnieś
        przy f:
            jeśli self._locked:
                _lock_file(f)
            spróbuj:
                msg = MHMessage(f)
            w_końcu:
                jeśli self._locked:
                    _unlock_file(f)
        dla name, key_list wewnątrz self.get_sequences().items():
            jeśli key wewnątrz key_list:
                msg.add_sequence(name)
        zwróć msg

    definiuj get_bytes(self, key):
        """Return a bytes representation or raise a KeyError."""
        spróbuj:
            jeśli self._locked:
                f = otwórz(os.path.join(self._path, tekst(key)), 'rb+')
            inaczej:
                f = otwórz(os.path.join(self._path, tekst(key)), 'rb')
        wyjąwszy BłądSystemuOperacyjnego jako e:
            jeśli e.errno == errno.ENOENT:
                podnieś BłądKlucza('Brak wiadomości o kluczu: %s' % key)
            inaczej:
                podnieś
        przy f:
            jeśli self._locked:
                _lock_file(f)
            spróbuj:
                zwróć f.read().replace(linesep, b'\n')
            w_końcu:
                jeśli self._locked:
                    _unlock_file(f)

    definiuj get_file(self, key):
        """Return a file-like representation or raise a KeyError."""
        spróbuj:
            f = otwórz(os.path.join(self._path, tekst(key)), 'rb')
        wyjąwszy BłądSystemuOperacyjnego jako e:
            jeśli e.errno == errno.ENOENT:
                podnieś BłądKlucza('Brak wiadomości o kluczu: %s' % key)
            inaczej:
                podnieś
        zwróć _ProxyFile(f)

    definiuj iterkeys(self):
        """Return an iterator over keys."""
        zwróć iterator(posortuj(liczba_całkowita(entry) dla entry wewnątrz os.listdir(self._path)
                                      jeśli entry.isdigit()))

    definiuj __contains__(self, key):
        """Return True if the keyed message exists, False otherwise."""
        zwróć os.path.exists(os.path.join(self._path, tekst(key)))

    definiuj __len__(self):
        """Return a count of messages in the mailbox."""
        zwróć długość(lista(self.iterkeys()))

    definiuj _open_mh_sequences_file(self, text):
        mode = '' jeśli text inaczej 'b'
        kwargs = {'encoding': 'ASCII'} jeśli text inaczej {}
        path = os.path.join(self._path, '.mh_sequences')
        dopóki Prawda:
            spróbuj:
                zwróć otwórz(path, 'r+' + mode, **kwargs)
            wyjąwszy NieZnalezionoPliku:
                pomiń
            spróbuj:
                zwróć otwórz(path, 'x+' + mode, **kwargs)
            wyjąwszy PlikIstnieje:
                pomiń

    definiuj lock(self):
        """Lock the mailbox."""
        jeśli nie self._locked:
            self._file = self._open_mh_sequences_file(text=Fałsz)
            _lock_file(self._file)
            self._locked = Prawda

    definiuj unlock(self):
        """Unlock the mailbox if it is locked."""
        jeśli self._locked:
            _unlock_file(self._file)
            _sync_close(self._file)
            usuń self._file
            self._locked = Fałsz

    definiuj flush(self):
        """Write any pending changes to the disk."""
        zwróć

    definiuj close(self):
        """Flush and close the mailbox."""
        jeśli self._locked:
            self.unlock()

    definiuj list_folders(self):
        """Return a list of folder names."""
        result = []
        dla entry wewnątrz os.listdir(self._path):
            jeśli os.path.isdir(os.path.join(self._path, entry)):
                result.append(entry)
        zwróć result

    definiuj get_folder(self, folder):
        """Return an MH instance for the named folder."""
        zwróć MH(os.path.join(self._path, folder),
                  factory=self._factory, create=Fałsz)

    definiuj add_folder(self, folder):
        """Create a folder and return an MH instance representing it."""
        zwróć MH(os.path.join(self._path, folder),
                  factory=self._factory)

    definiuj remove_folder(self, folder):
        """Delete the named folder, which must be empty."""
        path = os.path.join(self._path, folder)
        entries = os.listdir(path)
        jeśli entries == ['.mh_sequences']:
            os.remove(os.path.join(path, '.mh_sequences'))
        albo_jeśli entries == []:
            pomiń
        inaczej:
            podnieś NotEmptyError('Katalog nie jest pusty: %s' % self._path)
        os.rmdir(path)

    definiuj get_sequences(self):
        """Return a name-to-key-list dictionary to define each sequence."""
        results = {}
        spróbuj:
            f = otwórz(os.path.join(self._path, '.mh_sequences'), 'r', encoding='ASCII')
        wyjąwszy NieZnalezionoPliku:
            zwróć results
        przy f:
            all_keys = zbiór(self.keys())
            dla line wewnątrz f:
                spróbuj:
                    name, contents = line.split(':')
                    keys = zbiór()
                    dla spec wewnątrz contents.split():
                        jeśli spec.isdigit():
                            keys.add(liczba_całkowita(spec))
                        inaczej:
                            start, stop = (liczba_całkowita(x) dla x wewnątrz spec.split('-'))
                            keys.update(zakres(start, stop + 1))
                    results[name] = [key dla key wewnątrz posortuj(keys) \
                                         jeśli key wewnątrz all_keys]
                    jeśli długość(results[name]) == 0:
                        usuń results[name]
                wyjąwszy BłądWartości:
                    podnieś FormatError('Nieprawidłowa specyfikacja sekwencji: %s' %
                                      line.rstrip())
        zwróć results

    definiuj set_sequences(self, sequences):
        """Set sequences using the given name-to-key-list dictionary."""
        f = self._open_mh_sequences_file(text=Prawda)
        spróbuj:
            os.close(os.open(f.name, os.O_WRONLY | os.O_TRUNC))
            dla name, keys wewnątrz sequences.items():
                jeśli długość(keys) == 0:
                    kontynuuj
                f.write(name + ':')
                prev = Nic
                completing = Fałsz
                dla key wewnątrz posortuj(zbiór(keys)):
                    jeśli key - 1 == prev:
                        jeśli nie completing:
                            completing = Prawda
                            f.write('-')
                    albo_jeśli completing:
                        completing = Fałsz
                        f.write('%s %s' % (prev, key))
                    inaczej:
                        f.write(' %s' % key)
                    prev = key
                jeśli completing:
                    f.write(tekst(prev) + '\n')
                inaczej:
                    f.write('\n')
        w_końcu:
            _sync_close(f)

    definiuj pack(self):
        """Re-name messages to eliminate numbering gaps. Invalidates keys."""
        sequences = self.get_sequences()
        prev = 0
        changes = []
        dla key wewnątrz self.iterkeys():
            jeśli key - 1 != prev:
                changes.append((key, prev + 1))
                spróbuj:
                    os.link(os.path.join(self._path, tekst(key)),
                            os.path.join(self._path, tekst(prev + 1)))
                wyjąwszy (BłądAtrybutu, BłądUprawnień):
                    os.rename(os.path.join(self._path, tekst(key)),
                              os.path.join(self._path, tekst(prev + 1)))
                inaczej:
                    os.unlink(os.path.join(self._path, tekst(key)))
            prev += 1
        self._next_key = prev + 1
        jeśli długość(changes) == 0:
            zwróć
        dla name, key_list wewnątrz sequences.items():
            dla old, new wewnątrz changes:
                jeśli old wewnątrz key_list:
                    key_list[key_list.index(old)] = new
        self.set_sequences(sequences)

    definiuj _dump_sequences(self, message, key):
        """Inspect a new MHMessage and update sequences appropriately."""
        pending_sequences = message.get_sequences()
        all_sequences = self.get_sequences()
        dla name, key_list wewnątrz all_sequences.items():
            jeśli name wewnątrz pending_sequences:
                key_list.append(key)
            albo_jeśli key wewnątrz key_list:
                usuń key_list[key_list.index(key)]
        dla sequence wewnątrz pending_sequences:
            jeśli sequence nie wewnątrz all_sequences:
                all_sequences[sequence] = [key]
        self.set_sequences(all_sequences)


klasa Babyl(_singlefileMailbox):
    """An Rmail-style Babyl mailbox."""

    _special_labels = zbiór_stały({'unseen', 'deleted', 'filed', 'answered',
                                 'forwarded', 'edited', 'resent'})

    definiuj __init__(self, path, factory=Nic, create=Prawda):
        """Initialize a Babyl mailbox."""
        _singlefileMailbox.__init__(self, path, factory, create)
        self._labels = {}

    definiuj add(self, message):
        """Add message and return assigned key."""
        key = _singlefileMailbox.add(self, message)
        jeśli jest_instancją(message, BabylMessage):
            self._labels[key] = message.get_labels()
        zwróć key

    definiuj remove(self, key):
        """Remove the keyed message; raise KeyError if it doesn't exist."""
        _singlefileMailbox.remove(self, key)
        jeśli key wewnątrz self._labels:
            usuń self._labels[key]

    definiuj __setitem__(self, key, message):
        """Replace the keyed message; raise KeyError if it doesn't exist."""
        _singlefileMailbox.__setitem__(self, key, message)
        jeśli jest_instancją(message, BabylMessage):
            self._labels[key] = message.get_labels()

    definiuj get_message(self, key):
        """Return a Message representation or raise a KeyError."""
        start, stop = self._lookup(key)
        self._file.seek(start)
        self._file.readline()   # Skip b'1,' line specifying labels.
        original_headers = io.BytesIO()
        dopóki Prawda:
            line = self._file.readline()
            jeśli line == b'*** EOOH ***' + linesep albo nie line:
                przerwij
            original_headers.write(line.replace(linesep, b'\n'))
        visible_headers = io.BytesIO()
        dopóki Prawda:
            line = self._file.readline()
            jeśli line == linesep albo nie line:
                przerwij
            visible_headers.write(line.replace(linesep, b'\n'))
        # Read up to the stop, or to the end
        n = stop - self._file.tell()
        zapewnij n >= 0
        body = self._file.read(n)
        body = body.replace(linesep, b'\n')
        msg = BabylMessage(original_headers.getvalue() + body)
        msg.set_visible(visible_headers.getvalue())
        jeśli key wewnątrz self._labels:
            msg.set_labels(self._labels[key])
        zwróć msg

    definiuj get_bytes(self, key):
        """Return a string representation or raise a KeyError."""
        start, stop = self._lookup(key)
        self._file.seek(start)
        self._file.readline()   # Skip b'1,' line specifying labels.
        original_headers = io.BytesIO()
        dopóki Prawda:
            line = self._file.readline()
            jeśli line == b'*** EOOH ***' + linesep albo nie line:
                przerwij
            original_headers.write(line.replace(linesep, b'\n'))
        dopóki Prawda:
            line = self._file.readline()
            jeśli line == linesep albo nie line:
                przerwij
        headers = original_headers.getvalue()
        n = stop - self._file.tell()
        zapewnij n >= 0
        data = self._file.read(n)
        data = data.replace(linesep, b'\n')
        zwróć headers + data

    definiuj get_file(self, key):
        """Return a file-like representation or raise a KeyError."""
        zwróć io.BytesIO(self.get_bytes(key).replace(b'\n', linesep))

    definiuj get_labels(self):
        """Return a list of user-defined labels in the mailbox."""
        self._lookup()
        labels = zbiór()
        dla label_list wewnątrz self._labels.values():
            labels.update(label_list)
        labels.difference_update(self._special_labels)
        zwróć lista(labels)

    definiuj _generate_toc(self):
        """Generate key-to-(start, stop) table of contents."""
        starts, stops = [], []
        self._file.seek(0)
        next_pos = 0
        label_lists = []
        dopóki Prawda:
            line_pos = next_pos
            line = self._file.readline()
            next_pos = self._file.tell()
            jeśli line == b'\037\014' + linesep:
                jeśli długość(stops) < długość(starts):
                    stops.append(line_pos - długość(linesep))
                starts.append(next_pos)
                labels = [label.strip() dla label
                                        wewnątrz self._file.readline()[1:].split(b',')
                                        jeśli label.strip()]
                label_lists.append(labels)
            albo_jeśli line == b'\037' albo line == b'\037' + linesep:
                jeśli długość(stops) < długość(starts):
                    stops.append(line_pos - długość(linesep))
            albo_jeśli nie line:
                stops.append(line_pos - długość(linesep))
                przerwij
        self._toc = słownik(wylicz(spakuj(starts, stops)))
        self._labels = słownik(wylicz(label_lists))
        self._next_key = długość(self._toc)
        self._file.seek(0, 2)
        self._file_length = self._file.tell()

    definiuj _pre_mailbox_hook(self, f):
        """Called before writing the mailbox to file f."""
        babyl = b'BABYL OPTIONS:' + linesep
        babyl += b'Version: 5' + linesep
        labels = self.get_labels()
        labels = (label.encode() dla label wewnątrz labels)
        babyl += b'Labels:' + b','.join(labels) + linesep
        babyl += b'\037'
        f.write(babyl)

    definiuj _pre_message_hook(self, f):
        """Called before writing each message to file f."""
        f.write(b'\014' + linesep)

    definiuj _post_message_hook(self, f):
        """Called after writing each message to file f."""
        f.write(linesep + b'\037')

    definiuj _install_message(self, message):
        """Write message contents and return (start, stop)."""
        start = self._file.tell()
        jeśli jest_instancją(message, BabylMessage):
            special_labels = []
            labels = []
            dla label wewnątrz message.get_labels():
                jeśli label wewnątrz self._special_labels:
                    special_labels.append(label)
                inaczej:
                    labels.append(label)
            self._file.write(b'1')
            dla label wewnątrz special_labels:
                self._file.write(b', ' + label.encode())
            self._file.write(b',,')
            dla label wewnątrz labels:
                self._file.write(b' ' + label.encode() + b',')
            self._file.write(linesep)
        inaczej:
            self._file.write(b'1,,' + linesep)
        jeśli jest_instancją(message, email.message.Message):
            orig_buffer = io.BytesIO()
            orig_generator = email.generator.BytesGenerator(orig_buffer, Fałsz, 0)
            orig_generator.flatten(message)
            orig_buffer.seek(0)
            dopóki Prawda:
                line = orig_buffer.readline()
                self._file.write(line.replace(b'\n', linesep))
                jeśli line == b'\n' albo nie line:
                    przerwij
            self._file.write(b'*** EOOH ***' + linesep)
            jeśli jest_instancją(message, BabylMessage):
                vis_buffer = io.BytesIO()
                vis_generator = email.generator.BytesGenerator(vis_buffer, Fałsz, 0)
                vis_generator.flatten(message.get_visible())
                vis_buffer.seek(0)
                dopóki Prawda:
                    line = vis_buffer.readline()
                    self._file.write(line.replace(b'\n', linesep))
                    jeśli line == b'\n' albo nie line:
                        przerwij
            inaczej:
                orig_buffer.seek(0)
                dopóki Prawda:
                    line = orig_buffer.readline()
                    self._file.write(line.replace(b'\n', linesep))
                    jeśli line == b'\n' albo nie line:
                        przerwij
            dopóki Prawda:
                buffer = orig_buffer.read(4096) # Buffer size is arbitrary.
                jeśli nie buffer:
                    przerwij
                self._file.write(buffer.replace(b'\n', linesep))
        albo_jeśli jest_instancją(message, (bajty, tekst, io.StringIO)):
            jeśli jest_instancją(message, io.StringIO):
                warnings.warn("Użycie wejścia StringIO jest przestarzałe, użyj zamiast tego BytesIO", OstrzeżeniePrzestarzenia, 3)
                message = message.getvalue()
            jeśli jest_instancją(message, tekst):
                message = self._string_to_bytes(message)
            body_start = message.find(b'\n\n') + 2
            jeśli body_start - 2 != -1:
                self._file.write(message[:body_start].replace(b'\n', linesep))
                self._file.write(b'*** EOOH ***' + linesep)
                self._file.write(message[:body_start].replace(b'\n', linesep))
                self._file.write(message[body_start:].replace(b'\n', linesep))
            inaczej:
                self._file.write(b'*** EOOH ***' + linesep + linesep)
                self._file.write(message.replace(b'\n', linesep))
        albo_jeśli ma_atrybut(message, 'readline'):
            jeśli ma_atrybut(message, 'buffer'):
                warnings.warn("Użycie plików w trybie tekstowym jest przestarzałe, użyj zamiast tego pliku w trybie binarnym", OstrzeżeniePrzestarzenia, 3)
                message = message.buffer
            original_pos = message.tell()
            first_pass = Prawda
            dopóki Prawda:
                line = message.readline()
                # Universal newline support.
                jeśli line.endswith(b'\r\n'):
                    line = line[:-2] + b'\n'
                albo_jeśli line.endswith(b'\r'):
                    line = line[:-1] + b'\n'
                self._file.write(line.replace(b'\n', linesep))
                jeśli line == b'\n' albo nie line:
                    jeśli first_pass:
                        first_pass = Fałsz
                        self._file.write(b'*** EOOH ***' + linesep)
                        message.seek(original_pos)
                    inaczej:
                        przerwij
            dopóki Prawda:
                line = message.readline()
                jeśli nie line:
                    przerwij
                # Universal newline support.
                jeśli line.endswith(b'\r\n'):
                    line = line[:-2] + linesep
                albo_jeśli line.endswith(b'\r'):
                    line = line[:-1] + linesep
                albo_jeśli line.endswith(b'\n'):
                    line = line[:-1] + linesep
                self._file.write(line)
        inaczej:
            podnieś BłądTypu('Nieprawidłowy typ wiadomości: %s' % rodzaj(message))
        stop = self._file.tell()
        zwróć (start, stop)


klasa Message(email.message.Message):
    """Message with mailbox-format-specific properties."""

    definiuj __init__(self, message=Nic):
        """Initialize a Message instance."""
        jeśli jest_instancją(message, email.message.Message):
            self._become_message(copy.deepcopy(message))
            jeśli jest_instancją(message, Message):
                message._explain_to(self)
        albo_jeśli jest_instancją(message, bajty):
            self._become_message(email.message_from_bytes(message))
        albo_jeśli jest_instancją(message, tekst):
            self._become_message(email.message_from_string(message))
        albo_jeśli jest_instancją(message, io.TextIOWrapper):
            self._become_message(email.message_from_file(message))
        albo_jeśli ma_atrybut(message, "read"):
            self._become_message(email.message_from_binary_file(message))
        albo_jeśli message jest Nic:
            email.message.Message.__init__(self)
        inaczej:
            podnieś BłądTypu('Nieprawidłowy typ wiadomości: %s' % rodzaj(message))

    definiuj _become_message(self, message):
        """Assume the non-format-specific state of message."""
        type_specific = pobierz_atrybut(message, '_type_specific_attributes', [])
        dla name wewnątrz message.__dict__:
            jeśli name nie wewnątrz type_specific:
                self.__dict__[name] = message.__dict__[name]

    definiuj _explain_to(self, message):
        """Copy format-specific state to message insofar as possible."""
        jeśli jest_instancją(message, Message):
            zwróć  # There's nothing format-specific to explain.
        inaczej:
            podnieś BłądTypu('Nie można przekonwertować do żądanego typu')


klasa MaildirMessage(Message):
    """Message with Maildir-specific properties."""

    _type_specific_attributes = ['_subdir', '_info', '_date']

    definiuj __init__(self, message=Nic):
        """Initialize a MaildirMessage instance."""
        self._subdir = 'new'
        self._info = ''
        self._date = time.time()
        Message.__init__(self, message)

    definiuj get_subdir(self):
        """Return 'new' or 'cur'."""
        zwróć self._subdir

    definiuj set_subdir(self, subdir):
        """Set subdir to 'new' or 'cur'."""
        jeśli subdir == 'new' albo subdir == 'cur':
            self._subdir = subdir
        inaczej:
            podnieś BłądWartości("subdir musi być 'new' lub 'cur': %s" % subdir)

    definiuj get_flags(self):
        """Return as a string the flags that are set."""
        jeśli self._info.startswith('2,'):
            zwróć self._info[2:]
        inaczej:
            zwróć ''

    definiuj set_flags(self, flags):
        """Set the given flags and unset all others."""
        self._info = '2,' + ''.join(posortuj(flags))

    definiuj add_flag(self, flag):
        """Set the given flag(s) without changing others."""
        self.set_flags(''.join(zbiór(self.get_flags()) | zbiór(flag)))

    definiuj remove_flag(self, flag):
        """Unset the given string flag(s) without changing others."""
        jeśli self.get_flags():
            self.set_flags(''.join(zbiór(self.get_flags()) - zbiór(flag)))

    definiuj get_date(self):
        """Return delivery date of message, in seconds since the epoch."""
        zwróć self._date

    definiuj set_date(self, date):
        """Set delivery date of message, in seconds since the epoch."""
        spróbuj:
            self._date = liczba_zmiennoprzecinkowa(date)
        wyjąwszy BłądWartości:
            podnieś BłądTypu("nie można przekonwertować na liczbę zmiennoprzecinkową: %s" % date) od Nic

    definiuj get_info(self):
        """Get the message's "info" as a string."""
        zwróć self._info

    definiuj set_info(self, info):
        """Set the message's "info" string."""
        jeśli jest_instancją(info, tekst):
            self._info = info
        inaczej:
            podnieś BłądTypu('info musi być tekstem: %s' % rodzaj(info))

    definiuj _explain_to(self, message):
        """Copy Maildir-specific state to message insofar as possible."""
        jeśli jest_instancją(message, MaildirMessage):
            message.set_flags(self.get_flags())
            message.set_subdir(self.get_subdir())
            message.set_date(self.get_date())
        albo_jeśli jest_instancją(message, _mboxMMDFMessage):
            flags = zbiór(self.get_flags())
            jeśli 'S' wewnątrz flags:
                message.add_flag('R')
            jeśli self.get_subdir() == 'cur':
                message.add_flag('O')
            jeśli 'T' wewnątrz flags:
                message.add_flag('D')
            jeśli 'F' wewnątrz flags:
                message.add_flag('F')
            jeśli 'R' wewnątrz flags:
                message.add_flag('A')
            message.set_from('MAILER-DAEMON', time.gmtime(self.get_date()))
        albo_jeśli jest_instancją(message, MHMessage):
            flags = zbiór(self.get_flags())
            jeśli 'S' nie wewnątrz flags:
                message.add_sequence('unseen')
            jeśli 'R' wewnątrz flags:
                message.add_sequence('replied')
            jeśli 'F' wewnątrz flags:
                message.add_sequence('flagged')
        albo_jeśli jest_instancją(message, BabylMessage):
            flags = zbiór(self.get_flags())
            jeśli 'S' nie wewnątrz flags:
                message.add_label('unseen')
            jeśli 'T' wewnątrz flags:
                message.add_label('deleted')
            jeśli 'R' wewnątrz flags:
                message.add_label('answered')
            jeśli 'P' wewnątrz flags:
                message.add_label('forwarded')
        albo_jeśli jest_instancją(message, Message):
            pomiń
        inaczej:
            podnieś BłądTypu('Nie można przekształcić na żądany typ: %s' %
                            rodzaj(message))


klasa _mboxMMDFMessage(Message):
    """Message with mbox- or MMDF-specific properties."""

    _type_specific_attributes = ['_from']

    definiuj __init__(self, message=Nic):
        """Initialize an mboxMMDFMessage instance."""
        self.set_from('MAILER-DAEMON', Prawda)
        jeśli jest_instancją(message, email.message.Message):
            unixfrom = message.get_unixfrom()
            jeśli unixfrom jest nie Nic oraz unixfrom.startswith('From '):
                self.set_from(unixfrom[5:])
        Message.__init__(self, message)

    definiuj get_from(self):
        """Return contents of "From " line."""
        zwróć self._from

    definiuj set_from(self, from_, time_=Nic):
        """Set "From " line, formatting and appending time_ if specified."""
        jeśli time_ jest nie Nic:
            jeśli time_ jest Prawda:
                time_ = time.gmtime()
            from_ += ' ' + time.asctime(time_)
        self._from = from_

    definiuj get_flags(self):
        """Return as a string the flags that are set."""
        zwróć self.get('Status', '') + self.get('X-Status', '')

    definiuj set_flags(self, flags):
        """Set the given flags and unset all others."""
        flags = zbiór(flags)
        status_flags, xstatus_flags = '', ''
        dla flag wewnątrz ('R', 'O'):
            jeśli flag wewnątrz flags:
                status_flags += flag
                flags.remove(flag)
        dla flag wewnątrz ('D', 'F', 'A'):
            jeśli flag wewnątrz flags:
                xstatus_flags += flag
                flags.remove(flag)
        xstatus_flags += ''.join(posortuj(flags))
        spróbuj:
            self.replace_header('Status', status_flags)
        wyjąwszy BłądKlucza:
            self.add_header('Status', status_flags)
        spróbuj:
            self.replace_header('X-Status', xstatus_flags)
        wyjąwszy BłądKlucza:
            self.add_header('X-Status', xstatus_flags)

    definiuj add_flag(self, flag):
        """Set the given flag(s) without changing others."""
        self.set_flags(''.join(zbiór(self.get_flags()) | zbiór(flag)))

    definiuj remove_flag(self, flag):
        """Unset the given string flag(s) without changing others."""
        jeśli 'Status' wewnątrz self albo 'X-Status' wewnątrz self:
            self.set_flags(''.join(zbiór(self.get_flags()) - zbiór(flag)))

    definiuj _explain_to(self, message):
        """Copy mbox- or MMDF-specific state to message insofar as possible."""
        jeśli jest_instancją(message, MaildirMessage):
            flags = zbiór(self.get_flags())
            jeśli 'O' wewnątrz flags:
                message.set_subdir('cur')
            jeśli 'F' wewnątrz flags:
                message.add_flag('F')
            jeśli 'A' wewnątrz flags:
                message.add_flag('R')
            jeśli 'R' wewnątrz flags:
                message.add_flag('S')
            jeśli 'D' wewnątrz flags:
                message.add_flag('T')
            usuń message['status']
            usuń message['x-status']
            maybe_date = ' '.join(self.get_from().split()[-5:])
            spróbuj:
                message.set_date(calendar.timegm(time.strptime(maybe_date,
                                                      '%a %b %d %H:%M:%S %Y')))
            wyjąwszy (BłądWartości, BłądPrzepełnienia):
                pomiń
        albo_jeśli jest_instancją(message, _mboxMMDFMessage):
            message.set_flags(self.get_flags())
            message.set_from(self.get_from())
        albo_jeśli jest_instancją(message, MHMessage):
            flags = zbiór(self.get_flags())
            jeśli 'R' nie wewnątrz flags:
                message.add_sequence('unseen')
            jeśli 'A' wewnątrz flags:
                message.add_sequence('replied')
            jeśli 'F' wewnątrz flags:
                message.add_sequence('flagged')
            usuń message['status']
            usuń message['x-status']
        albo_jeśli jest_instancją(message, BabylMessage):
            flags = zbiór(self.get_flags())
            jeśli 'R' nie wewnątrz flags:
                message.add_label('unseen')
            jeśli 'D' wewnątrz flags:
                message.add_label('deleted')
            jeśli 'A' wewnątrz flags:
                message.add_label('answered')
            usuń message['status']
            usuń message['x-status']
        albo_jeśli jest_instancją(message, Message):
            pomiń
        inaczej:
            podnieś BłądTypu('Nie można przekształcić na żądany typ: %s' %
                            rodzaj(message))


klasa mboxMessage(_mboxMMDFMessage):
    """Message with mbox-specific properties."""


klasa MHMessage(Message):
    """Message with MH-specific properties."""

    _type_specific_attributes = ['_sequences']

    definiuj __init__(self, message=Nic):
        """Initialize an MHMessage instance."""
        self._sequences = []
        Message.__init__(self, message)

    definiuj get_sequences(self):
        """Return a list of sequences that include the message."""
        zwróć self._sequences[:]

    definiuj set_sequences(self, sequences):
        """Set the list of sequences that include the message."""
        self._sequences = lista(sequences)

    definiuj add_sequence(self, sequence):
        """Add sequence to list of sequences including the message."""
        jeśli jest_instancją(sequence, tekst):
            jeśli nie sequence wewnątrz self._sequences:
                self._sequences.append(sequence)
        inaczej:
            podnieś BłądTypu('typ sekwencji musi być tekstem: %s' % rodzaj(sequence))

    definiuj remove_sequence(self, sequence):
        """Remove sequence from the list of sequences including the message."""
        spróbuj:
            self._sequences.remove(sequence)
        wyjąwszy BłądWartości:
            pomiń

    definiuj _explain_to(self, message):
        """Copy MH-specific state to message insofar as possible."""
        jeśli jest_instancją(message, MaildirMessage):
            sequences = zbiór(self.get_sequences())
            jeśli 'unseen' wewnątrz sequences:
                message.set_subdir('cur')
            inaczej:
                message.set_subdir('cur')
                message.add_flag('S')
            jeśli 'flagged' wewnątrz sequences:
                message.add_flag('F')
            jeśli 'replied' wewnątrz sequences:
                message.add_flag('R')
        albo_jeśli jest_instancją(message, _mboxMMDFMessage):
            sequences = zbiór(self.get_sequences())
            jeśli 'unseen' nie wewnątrz sequences:
                message.add_flag('RO')
            inaczej:
                message.add_flag('O')
            jeśli 'flagged' wewnątrz sequences:
                message.add_flag('F')
            jeśli 'replied' wewnątrz sequences:
                message.add_flag('A')
        albo_jeśli jest_instancją(message, MHMessage):
            dla sequence wewnątrz self.get_sequences():
                message.add_sequence(sequence)
        albo_jeśli jest_instancją(message, BabylMessage):
            sequences = zbiór(self.get_sequences())
            jeśli 'unseen' wewnątrz sequences:
                message.add_label('unseen')
            jeśli 'replied' wewnątrz sequences:
                message.add_label('answered')
        albo_jeśli jest_instancją(message, Message):
            pomiń
        inaczej:
            podnieś BłądTypu('Nie można przekształcić na żądany typ: %s' %
                            rodzaj(message))


klasa BabylMessage(Message):
    """Message with Babyl-specific properties."""

    _type_specific_attributes = ['_labels', '_visible']

    definiuj __init__(self, message=Nic):
        """Initialize a BabylMessage instance."""
        self._labels = []
        self._visible = Message()
        Message.__init__(self, message)

    definiuj get_labels(self):
        """Return a list of labels on the message."""
        zwróć self._labels[:]

    definiuj set_labels(self, labels):
        """Set the list of labels on the message."""
        self._labels = lista(labels)

    definiuj add_label(self, label):
        """Add label to list of labels on the message."""
        jeśli jest_instancją(label, tekst):
            jeśli label nie wewnątrz self._labels:
                self._labels.append(label)
        inaczej:
            podnieś BłądTypu('label musi być tekstem: %s' % rodzaj(label))

    definiuj remove_label(self, label):
        """Remove label from the list of labels on the message."""
        spróbuj:
            self._labels.remove(label)
        wyjąwszy BłądWartości:
            pomiń

    definiuj get_visible(self):
        """Return a Message representation of visible headers."""
        zwróć Message(self._visible)

    definiuj set_visible(self, visible):
        """Set the Message representation of visible headers."""
        self._visible = Message(visible)

    definiuj update_visible(self):
        """Update and/or sensibly generate a set of visible headers."""
        dla header wewnątrz self._visible.keys():
            jeśli header wewnątrz self:
                self._visible.replace_header(header, self[header])
            inaczej:
                usuń self._visible[header]
        dla header wewnątrz ('Date', 'From', 'Reply-To', 'To', 'CC', 'Subject'):
            jeśli header wewnątrz self oraz header nie wewnątrz self._visible:
                self._visible[header] = self[header]

    definiuj _explain_to(self, message):
        """Copy Babyl-specific state to message insofar as possible."""
        jeśli jest_instancją(message, MaildirMessage):
            labels = zbiór(self.get_labels())
            jeśli 'unseen' wewnątrz labels:
                message.set_subdir('cur')
            inaczej:
                message.set_subdir('cur')
                message.add_flag('S')
            jeśli 'forwarded' wewnątrz labels albo 'resent' wewnątrz labels:
                message.add_flag('P')
            jeśli 'answered' wewnątrz labels:
                message.add_flag('R')
            jeśli 'deleted' wewnątrz labels:
                message.add_flag('T')
        albo_jeśli jest_instancją(message, _mboxMMDFMessage):
            labels = zbiór(self.get_labels())
            jeśli 'unseen' nie wewnątrz labels:
                message.add_flag('RO')
            inaczej:
                message.add_flag('O')
            jeśli 'deleted' wewnątrz labels:
                message.add_flag('D')
            jeśli 'answered' wewnątrz labels:
                message.add_flag('A')
        albo_jeśli jest_instancją(message, MHMessage):
            labels = zbiór(self.get_labels())
            jeśli 'unseen' wewnątrz labels:
                message.add_sequence('unseen')
            jeśli 'answered' wewnątrz labels:
                message.add_sequence('replied')
        albo_jeśli jest_instancją(message, BabylMessage):
            message.set_visible(self.get_visible())
            dla label wewnątrz self.get_labels():
                message.add_label(label)
        albo_jeśli jest_instancją(message, Message):
            pomiń
        inaczej:
            podnieś BłądTypu('Nie można przekształcić na żądany typ: %s' %
                            rodzaj(message))


klasa MMDFMessage(_mboxMMDFMessage):
    """Message with MMDF-specific properties."""


klasa _ProxyFile:
    """A read-only wrapper of a file."""

    definiuj __init__(self, f, pos=Nic):
        """Initialize a _ProxyFile."""
        self._file = f
        jeśli pos jest Nic:
            self._pos = f.tell()
        inaczej:
            self._pos = pos

    definiuj read(self, size=Nic):
        """Read bytes."""
        zwróć self._read(size, self._file.read)

    definiuj read1(self, size=Nic):
        """Read bytes."""
        zwróć self._read(size, self._file.read1)

    definiuj readline(self, size=Nic):
        """Read a line."""
        zwróć self._read(size, self._file.readline)

    definiuj readlines(self, sizehint=Nic):
        """Read multiple lines."""
        result = []
        dla line wewnątrz self:
            result.append(line)
            jeśli sizehint jest nie Nic:
                sizehint -= długość(line)
                jeśli sizehint <= 0:
                    przerwij
        zwróć result

    definiuj __iter__(self):
        """Iterate over lines."""
        dopóki line := self.readline():
            wydaj line

    definiuj tell(self):
        """Return the position."""
        zwróć self._pos

    definiuj seek(self, offset, whence=0):
        """Change position."""
        jeśli whence == 1:
            self._file.seek(self._pos)
        self._file.seek(offset, whence)
        self._pos = self._file.tell()

    definiuj close(self):
        """Close the file."""
        jeśli ma_atrybut(self, '_file'):
            spróbuj:
                jeśli ma_atrybut(self._file, 'close'):
                    self._file.close()
            w_końcu:
                usuń self._file

    definiuj _read(self, size, read_method):
        """Read size bytes using read_method."""
        jeśli size jest Nic:
            size = -1
        self._file.seek(self._pos)
        result = read_method(size)
        self._pos = self._file.tell()
        zwróć result

    definiuj __enter__(self):
        """Context management protocol support."""
        zwróć self

    definiuj __exit__(self, *exc):
        self.close()

    definiuj readable(self):
        zwróć self._file.readable()

    definiuj writable(self):
        zwróć self._file.writable()

    definiuj seekable(self):
        zwróć self._file.seekable()

    definiuj flush(self):
        zwróć self._file.flush()

    @właściwość
    definiuj closed(self):
        jeśli nie ma_atrybut(self, '_file'):
            zwróć Prawda
        jeśli nie ma_atrybut(self._file, 'closed'):
            zwróć Fałsz
        zwróć self._file.closed


klasa _PartialFile(_ProxyFile):
    """A read-only wrapper of part of a file."""

    definiuj __init__(self, f, start=Nic, stop=Nic):
        """Initialize a _PartialFile."""
        _ProxyFile.__init__(self, f, start)
        self._start = start
        self._stop = stop

    definiuj tell(self):
        """Return the position with respect to start."""
        zwróć _ProxyFile.tell(self) - self._start

    definiuj seek(self, offset, whence=0):
        """Change position, possibly with respect to start or stop."""
        jeśli whence == 0:
            self._pos = self._start
            whence = 1
        albo_jeśli whence == 2:
            self._pos = self._stop
            whence = 1
        _ProxyFile.seek(self, offset, whence)

    definiuj _read(self, size, read_method):
        """Read size bytes using read_method, honoring start and stop."""
        remaining = self._stop - self._pos
        jeśli remaining <= 0:
            zwróć b''
        jeśli size jest Nic albo size < 0 albo size > remaining:
            size = remaining
        zwróć _ProxyFile._read(self, size, read_method)

    definiuj close(self):
        # do *not* close the underlying file object for partial files,
        # since it's global to the mailbox object
        jeśli ma_atrybut(self, '_file'):
            usuń self._file


definiuj _lock_file(f, dotlock=Prawda):
    """Lock file f using lockf and dot locking."""
    dotlock_done = Fałsz
    spróbuj:
        jeśli fcntl:
            spróbuj:
                fcntl.lockf(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            wyjąwszy BłądSystemuOperacyjnego jako e:
                jeśli e.errno wewnątrz (errno.EAGAIN, errno.EACCES, errno.EROFS):
                    podnieś ExternalClashError('lockf: blokada niedostępna: %s' %
                                             f.name)
                inaczej:
                    podnieś
        jeśli dotlock:
            spróbuj:
                pre_lock = _create_temporary(f.name + '.lock')
                pre_lock.close()
            wyjąwszy BłądSystemuOperacyjnego jako e:
                jeśli e.errno wewnątrz (errno.EACCES, errno.EROFS):
                    zwróć  # Without write access, just skip dotlocking.
                inaczej:
                    podnieś
            spróbuj:
                spróbuj:
                    os.link(pre_lock.name, f.name + '.lock')
                    dotlock_done = Prawda
                wyjąwszy (BłądAtrybutu, BłądUprawnień):
                    os.rename(pre_lock.name, f.name + '.lock')
                    dotlock_done = Prawda
                inaczej:
                    os.unlink(pre_lock.name)
            wyjąwszy PlikIstnieje:
                os.remove(pre_lock.name)
                podnieś ExternalClashError('blokada dot niedostępna: %s' %
                                         f.name)
    wyjąwszy:
        jeśli fcntl:
            fcntl.lockf(f, fcntl.LOCK_UN)
        jeśli dotlock_done:
            os.remove(f.name + '.lock')
        podnieś

definiuj _unlock_file(f):
    """Unlock file f using lockf and dot locking."""
    jeśli fcntl:
        fcntl.lockf(f, fcntl.LOCK_UN)
    jeśli os.path.exists(f.name + '.lock'):
        os.remove(f.name + '.lock')

definiuj _create_carefully(path):
    """Create a file if it doesn't exist and open for reading and writing."""
    zwróć otwórz(path, 'xb+')

definiuj _create_temporary(path):
    """Create a temp file based on path and open for reading and writing."""
    zwróć _create_carefully('%s.%s.%s.%s' % (path, liczba_całkowita(time.time()),
                                              socket.gethostname(),
                                              os.getpid()))

definiuj _sync_flush(f):
    """Ensure changes to file f are physically on disk."""
    f.flush()
    jeśli ma_atrybut(os, 'fsync'):
        os.fsync(f.fileno())

definiuj _sync_close(f):
    """Close file f, ensuring all changes are physically on disk."""
    _sync_flush(f)
    f.close()


klasa Error(Wyjątek):
    """Raised for module-specific errors."""

klasa NoSuchMailboxError(Error):
    """The specified mailbox does not exist and won't be created."""

klasa NotEmptyError(Error):
    """The specified mailbox is not empty and deletion was requested."""

klasa ExternalClashError(Error):
    """Another process caused an action to fail."""

klasa FormatError(Error):
    """A file appears to have an invalid format."""
