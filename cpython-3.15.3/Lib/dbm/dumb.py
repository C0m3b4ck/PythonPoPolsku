"""A dumb and slow but simple dbm clone.

For database spam, spam.dir contains the index (a text file),
spam.bak *may* contain a backup of the index (also a text file),
while spam.dat contains the data (a binary file).

XXX TO DO:

- seems to contain a bug when updating...

- reclaim free space (currently, space once occupied by deleted or expanded
items is not reused except if .reorganize() is called)

- support concurrent access (currently, if two processes take turns making
updates, they can mess up the index)

- support efficient access to large databases (currently, the whole index
is read when the database is opened, and some updates rewrite the whole index)

"""

importuj ast jako _ast
importuj io jako _io
importuj os jako _os
importuj collections.abc

__all__ = ["error", "open"]

_BLOCKSIZE = 512

error = BłądSystemuOperacyjnego

klasa _Database(collections.abc.MutableMapping):

    # The on-disk directory and data files can remain in mutually
    # inconsistent states for an arbitrarily long time (see comments
    # at the end of __setitem__).  This is only repaired when _commit()
    # gets called.  One place _commit() gets called is from __del__(),
    # and if that occurs at program shutdown time, module globals may
    # already have gotten rebound to None.  Since it's crucial that
    # _commit() finish successfully, we can't ignore shutdown races
    # here, and _commit() must not reference any globals.
    _os = _os       # for _commit()
    _io = _io       # for _commit()

    definiuj __init__(self, filebasename, mode, flag='c'):
        filebasename = self._os.fsencode(filebasename)
        self._mode = mode
        self._readonly = (flag == 'r')

        # The directory file is a text file.  Each line looks like
        #    "%r, (%d, %d)\n" % (key, pos, siz)
        # where key is the string key, pos is the offset into the dat
        # file of the associated value's first byte, and siz is the number
        # of bytes in the associated value.
        self._dirfile = filebasename + b'.dir'

        # The data file is a binary file pointed into by the directory
        # file, and holds the values associated with keys.  Each value
        # begins at a _BLOCKSIZE-aligned byte offset, and is a raw
        # binary 8-bit string value.
        self._datfile = filebasename + b'.dat'
        self._bakfile = filebasename + b'.bak'

        # The index is an in-memory dict, mirroring the directory file.
        self._index = Nic  # maps keys to (pos, siz) pairs

        # Handle the creation
        self._create(flag)
        self._update(flag)

    definiuj _create(self, flag):
        jeśli flag == 'n':
            dla filename wewnątrz (self._datfile, self._bakfile, self._dirfile):
                spróbuj:
                    _os.remove(filename)
                wyjąwszy BłądSystemuOperacyjnego:
                    pomiń
        # Mod by Jack: create data file if needed
        spróbuj:
            f = _io.open(self._datfile, 'r', encoding="Latin-1")
        wyjąwszy BłądSystemuOperacyjnego:
            jeśli flag nie wewnątrz ('c', 'n'):
                podnieś
            przy _io.open(self._datfile, 'w', encoding="Latin-1") jako f:
                self._chmod(self._datfile)
        inaczej:
            f.close()

    # Read directory file into the in-memory index dict.
    definiuj _update(self, flag):
        self._modified = Fałsz
        self._index = {}
        spróbuj:
            f = _io.open(self._dirfile, 'r', encoding="Latin-1")
        wyjąwszy BłądSystemuOperacyjnego:
            jeśli flag nie wewnątrz ('c', 'n'):
                podnieś
            przy self._io.open(self._dirfile, 'w', encoding="Latin-1") jako f:
                self._chmod(self._dirfile)
        inaczej:
            przy f:
                dla line wewnątrz f:
                    line = line.rstrip()
                    key, pos_and_siz_pair = _ast.literal_eval(line)
                    key = key.encode('Latin-1')
                    self._index[key] = pos_and_siz_pair

    # Write the index dict to the directory file.  The original directory
    # file (if any) is renamed with a .bak extension first.  If a .bak
    # file currently exists, it's deleted.
    definiuj _commit(self):
        # CAUTION:  It's vital that _commit() succeed, and _commit() can
        # be called from __del__().  Therefore we must never reference a
        # global in this routine.
        jeśli self._index jest Nic albo nie self._modified:
            zwróć  # nothing to do

        spróbuj:
            self._os.unlink(self._bakfile)
        wyjąwszy BłądSystemuOperacyjnego:
            pomiń

        spróbuj:
            self._os.rename(self._dirfile, self._bakfile)
        wyjąwszy BłądSystemuOperacyjnego:
            pomiń

        przy self._io.open(self._dirfile, 'w', encoding="Latin-1") jako f:
            self._chmod(self._dirfile)
            dla key, pos_and_siz_pair wewnątrz self._index.items():
                # Use Latin-1 since it has no qualms with any value in any
                # position; UTF-8, though, does care sometimes.
                entry = "%r, %r\n" % (key.decode('Latin-1'), pos_and_siz_pair)
                f.write(entry)
        self._modified = Fałsz

    sync = _commit

    definiuj _verify_open(self):
        jeśli self._index jest Nic:
            podnieś error('Obiekt DBM został już zamknięty')

    definiuj __getitem__(self, key):
        jeśli jest_instancją(key, tekst):
            key = key.encode('utf-8')
        self._verify_open()
        pos, siz = self._index[key]     # may raise KeyError
        przy _io.open(self._datfile, 'rb') jako f:
            f.seek(pos)
            dat = f.read(siz)
        zwróć dat

    # Append val to the data file, starting at a _BLOCKSIZE-aligned
    # offset.  The data file is first padded with NUL bytes (if needed)
    # to get to an aligned offset.  Return pair
    #     (starting offset of val, len(val))
    definiuj _addval(self, val):
        przy _io.open(self._datfile, 'rb+') jako f:
            f.seek(0, 2)
            pos = liczba_całkowita(f.tell())
            npos = ((pos + _BLOCKSIZE - 1) // _BLOCKSIZE) * _BLOCKSIZE
            f.write(b'\0'*(npos-pos))
            pos = npos
            f.write(val)
        zwróć (pos, długość(val))

    # Write val to the data file, starting at offset pos.  The caller
    # is responsible for ensuring that there's enough room starting at
    # pos to hold val, without overwriting some other value.  Return
    # pair (pos, len(val)).
    definiuj _setval(self, pos, val):
        przy _io.open(self._datfile, 'rb+') jako f:
            f.seek(pos)
            f.write(val)
        zwróć (pos, długość(val))

    # key is a new key whose associated value starts in the data file
    # at offset pos and with length siz.  Add an index record to
    # the in-memory index dict, and append one to the directory file.
    definiuj _addkey(self, key, pos_and_siz_pair):
        self._index[key] = pos_and_siz_pair
        przy _io.open(self._dirfile, 'a', encoding="Latin-1") jako f:
            self._chmod(self._dirfile)
            f.write("%r, %r\n" % (key.decode("Latin-1"), pos_and_siz_pair))

    definiuj __setitem__(self, key, val):
        jeśli self._readonly:
            podnieś error('Baza danych jest otwarta tylko do odczytu')
        jeśli jest_instancją(key, tekst):
            key = key.encode('utf-8')
        albo_jeśli nie jest_instancją(key, (bajty, tablica_bajtów)):
            podnieś BłądTypu("klucze muszą być bajtami albo tekstami")
        jeśli jest_instancją(val, tekst):
            val = val.encode('utf-8')
        albo_jeśli nie jest_instancją(val, (bajty, tablica_bajtów)):
            podnieś BłądTypu("wartości muszą być bajtami albo tekstami")
        self._verify_open()
        self._modified = Prawda
        jeśli key nie wewnątrz self._index:
            self._addkey(key, self._addval(val))
        inaczej:
            # See whether the new value is small enough to fit in the
            # (padded) space currently occupied by the old value.
            pos, siz = self._index[key]
            oldblocks = (siz + _BLOCKSIZE - 1) // _BLOCKSIZE
            newblocks = (długość(val) + _BLOCKSIZE - 1) // _BLOCKSIZE
            jeśli newblocks <= oldblocks:
                self._index[key] = self._setval(pos, val)
            inaczej:
                # The new value doesn't fit in the (padded) space used
                # by the old value.  The blocks used by the old value are
                # forever lost.
                self._index[key] = self._addval(val)

            # Note that _index may be out of synch with the directory
            # file now:  _setval() and _addval() don't update the directory
            # file.  This also means that the on-disk directory and data
            # files are in a mutually inconsistent state, and they'll
            # remain that way until _commit() is called.  Note that this
            # is a disaster (for the database) if the program crashes
            # (so that _commit() never gets called).

    definiuj __delitem__(self, key):
        jeśli self._readonly:
            podnieś error('Baza danych jest otwarta tylko do odczytu')
        jeśli jest_instancją(key, tekst):
            key = key.encode('utf-8')
        self._verify_open()
        self._modified = Prawda
        # The blocks used by the associated value are lost.
        usuń self._index[key]
        # XXX It's unclear why we do a _commit() here (the code always
        # XXX has, so I'm not changing it).  __setitem__ doesn't try to
        # XXX keep the directory file in synch.  Why should we?  Or
        # XXX why shouldn't __setitem__?
        self._commit()

    definiuj keys(self):
        spróbuj:
            zwróć lista(self._index)
        wyjąwszy BłądTypu:
            podnieś error('Obiekt DBM został już zamknięty') od Nic

    definiuj items(self):
        self._verify_open()
        zwróć [(key, self[key]) dla key wewnątrz self._index.keys()]

    definiuj __contains__(self, key):
        jeśli jest_instancją(key, tekst):
            key = key.encode('utf-8')
        spróbuj:
            zwróć key wewnątrz self._index
        wyjąwszy BłądTypu:
            jeśli self._index jest Nic:
                podnieś error('Obiekt DBM został już zamknięty') od Nic
            inaczej:
                podnieś

    definiuj iterkeys(self):
        spróbuj:
            zwróć iterator(self._index)
        wyjąwszy BłądTypu:
            podnieś error('Obiekt DBM został już zamknięty') od Nic
    __iter__ = iterkeys

    definiuj __len__(self):
        spróbuj:
            zwróć długość(self._index)
        wyjąwszy BłądTypu:
            podnieś error('Obiekt DBM został już zamknięty') od Nic

    definiuj close(self):
        spróbuj:
            self._commit()
        w_końcu:
            self._index = self._datfile = self._dirfile = self._bakfile = Nic

    __del__ = close

    definiuj _chmod(self, file):
        self._os.chmod(file, self._mode)

    definiuj __enter__(self):
        zwróć self

    definiuj __exit__(self, *args):
        self.close()

    definiuj reorganize(self):
        jeśli self._readonly:
            podnieś error('Baza danych jest otwarta tylko do odczytu')
        self._verify_open()
        # Ensure all changes are committed before reorganizing.
        self._commit()
        # Open file in r+ to allow changing in-place.
        przy _io.open(self._datfile, 'rb+') jako f:
            reorganize_pos = 0

            # Iterate over existing keys, sorted by starting byte.
            dla key wewnątrz posortuj(self._index, key = lambda k: self._index[k][0]):
                pos, siz = self._index[key]
                f.seek(pos)
                val = f.read(siz)

                f.seek(reorganize_pos)
                f.write(val)
                self._index[key] = (reorganize_pos, siz)

                blocks_occupied = (siz + _BLOCKSIZE - 1) // _BLOCKSIZE
                reorganize_pos += blocks_occupied * _BLOCKSIZE

            f.truncate(reorganize_pos)
        self._modified = Prawda
        # Commit changes to index, which were not in-place.
        self._commit()



definiuj open(file, flag='c', mode=0o666):
    """Open the database file, filename, and return corresponding object.

    The flag argument, used to control how the database is opened in the
    other DBM implementations, supports only the semantics of 'c' and 'n'
    values.  Other values will default to the semantics of 'c' value:
    the database will always opened for update and will be created if it
    does not exist.

    The optional mode argument is the UNIX mode of the file, used only when
    the database has to be created.  It defaults to octal code 0o666 (and
    will be modified by the prevailing umask).

    """

    # Modify mode depending on the umask
    spróbuj:
        um = _os.umask(0)
        _os.umask(um)
    wyjąwszy BłądAtrybutu:
        pomiń
    inaczej:
        # Turn off any bits that are set in the umask
        mode = mode & (~um)
    jeśli flag nie wewnątrz ('r', 'w', 'c', 'n'):
        podnieś BłądWartości("Flaga musi być jedną z: 'r', 'w', 'c' albo 'n'")
    zwróć _Database(file, mode, flag=flag)
