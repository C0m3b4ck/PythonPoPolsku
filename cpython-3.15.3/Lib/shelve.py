"""Manage shelves of pickled objects.

A "shelf" is a persistent, dictionary-like object.  The difference
with dbm databases is that the values (not the keys!) in a shelf can
be essentially arbitrary Python objects -- anything that the "pickle"
module can handle.  This includes most class instances, recursive data
types, and objects containing lots of shared sub-objects.  The keys
are ordinary strings.

To summarize the interface (key is a string, data is an arbitrary
object):

        import shelve
        d = shelve.open(filename) # open, with (g)dbm filename -- no suffix

        d[key] = data   # store data at key (overwrites old data if
                        # using an existing key)
        data = d[key]   # retrieve a COPY of the data at key (raise
                        # KeyError if no such key) -- NOTE that this
                        # access returns a *copy* of the entry!
        del d[key]      # delete data stored at key (raises KeyError
                        # if no such key)
        flag = key in d # true if the key exists
        list = d.keys() # a list of all existing keys (slow!)

        d.close()       # close it

Dependent on the implementation, closing a persistent dictionary may
or may not be necessary to flush changes to disk.

Normally, d[key] returns a COPY of the entry.  This needs care when
mutable entries are mutated: for example, if d[key] is a list,
        d[key].append(anitem)
does NOT modify the entry d[key] itself, as stored in the persistent
mapping -- it only modifies the copy, which is then immediately
discarded, so that the append has NO effect whatsoever.  To append an
item to d[key] in a way that will affect the persistent mapping, use:
        data = d[key]
        data.append(anitem)
        d[key] = data

To avoid the problem with mutable entries, you may pass the keyword
argument writeback=True in the call to shelve.open.  When you use:
        d = shelve.open(filename, writeback=True)
then d keeps a cache of all entries you access, and writes them all back
to the persistent mapping when you call d.close().  This ensures that
such usage as d[key].append(anitem) works as intended.

However, using keyword argument writeback=True may consume vast amount
of memory for the cache, and it may make d.close() very slow, if you
access many of d's entries after opening it in this way: d has no way to
check which of the entries you access are mutable and/or which ones you
actually mutate, so it must cache, and write back at close, all of the
entries that you access.  You can call d.sync() to write back all the
entries in the cache, and empty the cache (d.sync() also synchronizes
the persistent dictionary on disk, if feasible).
"""

od pickle importuj DEFAULT_PROTOCOL, dumps, loads

importuj collections.abc

__all__ = ["ShelveError", "Shelf", "BsdDbShelf", "DbfilenameShelf", "open"]


klasa ShelveError(Wyjątek):
    pomiń


klasa _ClosedDict(collections.abc.MutableMapping):
    'Marker for a closed dict.  Access attempts raise a ValueError.'

    definiuj closed(self, *args):
        podnieś BłądWartości('nieprawidłowa operacja na zamkniętym shelve')
    __iter__ = __len__ = __getitem__ = __setitem__ = __delitem__ = keys = closed

    definiuj __repr__(self):
        zwróć '<Closed Dictionary>'


klasa Shelf(collections.abc.MutableMapping):
    """Base class for shelf implementations.

    This is initialized with a dictionary-like object.
    See the module's __doc__ string for an overview of the interface.
    """

    definiuj __init__(self, dict, protocol=Nic, writeback=Fałsz,
                 keyencoding="utf-8", *, serializer=Nic, deserializer=Nic):
        self.dict = dict
        jeśli protocol jest Nic:
            protocol = DEFAULT_PROTOCOL
        self._protocol = protocol
        self.writeback = writeback
        self.cache = {}
        self.keyencoding = keyencoding

        jeśli serializer jest Nic oraz deserializer jest Nic:
            self.serializer = dumps
            self.deserializer = loads
        albo_jeśli (serializer jest Nic) ^ (deserializer jest Nic):
            podnieś ShelveError("serializer i deserializer muszą być zdefiniowane razem")
        inaczej:
            self.serializer = serializer
            self.deserializer = deserializer

    definiuj __iter__(self):
        dla k wewnątrz self.dict.keys():
            wydaj k.decode(self.keyencoding)

    definiuj __len__(self):
        zwróć długość(self.dict)

    definiuj __contains__(self, key):
        zwróć key.encode(self.keyencoding) wewnątrz self.dict

    definiuj get(self, key, default=Nic):
        jeśli key.encode(self.keyencoding) wewnątrz self.dict:
            zwróć self[key]
        zwróć default

    definiuj __getitem__(self, key):
        spróbuj:
            value = self.cache[key]
        wyjąwszy BłądKlucza:
            f = self.dict[key.encode(self.keyencoding)]
            value = self.deserializer(f)
            jeśli self.writeback:
                self.cache[key] = value
        zwróć value

    definiuj __setitem__(self, key, value):
        jeśli self.writeback:
            self.cache[key] = value
        serialized_value = self.serializer(value, self._protocol)
        self.dict[key.encode(self.keyencoding)] = serialized_value

    definiuj __delitem__(self, key):
        usuń self.dict[key.encode(self.keyencoding)]
        spróbuj:
            usuń self.cache[key]
        wyjąwszy BłądKlucza:
            pomiń

    definiuj __enter__(self):
        zwróć self

    definiuj __exit__(self, type, value, traceback):
        self.close()

    definiuj close(self):
        jeśli self.dict jest Nic:
            zwróć
        spróbuj:
            self.sync()
            spróbuj:
                self.dict.close()
            wyjąwszy BłądAtrybutu:
                pomiń
        w_końcu:
            # Catch errors that may happen when close is called from __del__
            # because CPython is in interpreter shutdown.
            spróbuj:
                self.dict = _ClosedDict()
            wyjąwszy:
                self.dict = Nic

    definiuj __del__(self):
        jeśli nie ma_atrybut(self, 'writeback'):
            # __init__ didn't succeed, so don't bother closing
            # see http://bugs.python.org/issue1339007 for details
            zwróć
        self.close()

    definiuj sync(self):
        jeśli self.writeback oraz self.cache:
            self.writeback = Fałsz
            dla key, entry wewnątrz self.cache.items():
                self[key] = entry
            self.writeback = Prawda
            self.cache = {}
        jeśli ma_atrybut(self.dict, 'sync'):
            self.dict.sync()

    definiuj reorganize(self):
        self.sync()
        jeśli ma_atrybut(self.dict, 'reorganize'):
            self.dict.reorganize()


klasa BsdDbShelf(Shelf):
    """Shelf implementation using the "BSD" db interface.

    This adds methods first(), next(), previous(), last() and
    set_location() that have no counterpart in [g]dbm databases.

    The actual database must be opened using one of the "bsddb"
    modules "open" routines (i.e. bsddb.hashopen, bsddb.btopen or
    bsddb.rnopen) and passed to the constructor.

    See the module's __doc__ string for an overview of the interface.
    """

    definiuj __init__(self, dict, protocol=Nic, writeback=Fałsz,
                 keyencoding="utf-8", *, serializer=Nic, deserializer=Nic):
        Shelf.__init__(self, dict, protocol, writeback, keyencoding,
                       serializer=serializer, deserializer=deserializer)

    definiuj set_location(self, key):
        (key, value) = self.dict.set_location(key)
        zwróć (key.decode(self.keyencoding), self.deserializer(value))

    definiuj next(self):
        (key, value) = następny(self.dict)
        zwróć (key.decode(self.keyencoding), self.deserializer(value))

    definiuj previous(self):
        (key, value) = self.dict.previous()
        zwróć (key.decode(self.keyencoding), self.deserializer(value))

    definiuj first(self):
        (key, value) = self.dict.first()
        zwróć (key.decode(self.keyencoding), self.deserializer(value))

    definiuj last(self):
        (key, value) = self.dict.last()
        zwróć (key.decode(self.keyencoding), self.deserializer(value))


klasa DbfilenameShelf(Shelf):
    """Shelf implementation using the "dbm" generic dbm interface.

    This is initialized with the filename for the dbm database.
    See the module's __doc__ string for an overview of the interface.
    """

    definiuj __init__(self, filename, flag='c', protocol=Nic, writeback=Fałsz, *,
                 serializer=Nic, deserializer=Nic):
        importuj dbm
        Shelf.__init__(self, dbm.open(filename, flag), protocol, writeback,
                       serializer=serializer, deserializer=deserializer)

    definiuj clear(self):
        """Remove all items from the shelf."""
        # Call through to the clear method on dbm-backed shelves.
        # see https://github.com/python/cpython/issues/107089
        self.cache.clear()
        self.dict.clear()

definiuj open(filename, flag='c', protocol=Nic, writeback=Fałsz, *,
         serializer=Nic, deserializer=Nic):
    """Open a persistent dictionary for reading and writing.

    The filename parameter is the base filename for the underlying
    database.  As a side-effect, an extension may be added to the
    filename and more than one file may be created.  The optional flag
    parameter has the same interpretation as the flag parameter of
    dbm.open(). The optional protocol parameter specifies the
    version of the pickle protocol.

    See the module's __doc__ string for an overview of the interface.
    """

    zwróć DbfilenameShelf(filename, flag, protocol, writeback,
                           serializer=serializer, deserializer=deserializer)
