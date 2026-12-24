#
# Module which supports allocation of memory from an mmap
#
# multiprocessing/heap.py
#
# Copyright (c) 2006-2008, R Oudkerk
# Licensed to PSF under a Contributor Agreement.
#

importuj bisect
od collections importuj defaultdict
importuj mmap
importuj os
importuj sys
importuj tempfile
importuj threading

od .context importuj reduction, assert_spawning
od . importuj util

__all__ = ['BufferWrapper']

#
# Inheritable class which wraps an mmap, and from which blocks can be allocated
#

jeśli sys.platform == 'win32':

    importuj _winapi

    klasa Arena(obiekt):
        """
        A shared memory area backed by anonymous memory (Windows).
        """

        _rand = tempfile._RandomNameSequence()

        definiuj __init__(self, size):
            self.size = size
            dla i wewnątrz zakres(100):
                name = 'pym-%d-%s' % (os.getpid(), następny(self._rand))
                buf = mmap.mmap(-1, size, tagname=name)
                jeśli _winapi.GetLastError() == 0:
                    przerwij
                # We have reopened a preexisting mmap.
                buf.close()
            inaczej:
                podnieś PlikIstnieje('nie można znaleźć nazwy dla nowego mmap')
            self.name = name
            self.buffer = buf
            self._state = (self.size, self.name)

        definiuj __getstate__(self):
            assert_spawning(self)
            zwróć self._state

        definiuj __setstate__(self, state):
            self.size, self.name = self._state = state
            # Reopen existing mmap
            self.buffer = mmap.mmap(-1, self.size, tagname=self.name)
            # XXX Temporarily preventing buildbot failures while determining
            # XXX the correct long-term fix. See issue 23060
            #assert _winapi.GetLastError() == _winapi.ERROR_ALREADY_EXISTS

inaczej:

    klasa Arena(obiekt):
        """
        A shared memory area backed by a temporary file (POSIX).
        """

        jeśli sys.platform == 'linux':
            _dir_candidates = ['/dev/shm']
        inaczej:
            _dir_candidates = []

        definiuj __init__(self, size, fd=-1):
            self.size = size
            self.fd = fd
            jeśli fd == -1:
                # Arena is created anew (if fd != -1, it means we're coming
                # from rebuild_arena() below)
                self.fd, name = tempfile.mkstemp(
                     prefix='pym-%d-'%os.getpid(),
                     dir=self._choose_dir(size))
                os.unlink(name)
                util.Finalize(self, os.close, (self.fd,))
                os.ftruncate(self.fd, size)
            self.buffer = mmap.mmap(self.fd, self.size)

        definiuj _choose_dir(self, size):
            # Choose a non-storage backed directory if possible,
            # to improve performance
            dla d wewnątrz self._dir_candidates:
                st = os.statvfs(d)
                jeśli st.f_bavail * st.f_frsize >= size:  # enough free space?
                    zwróć d
            zwróć util.get_temp_dir()

    definiuj reduce_arena(a):
        jeśli a.fd == -1:
            podnieś BłądWartości('Arena nie jest picklowalna, ponieważ podczas jej tworzenia włączono forking')
        zwróć rebuild_arena, (a.size, reduction.DupFd(a.fd))

    definiuj rebuild_arena(size, dupfd):
        zwróć Arena(size, dupfd.detach())

    reduction.register(Arena, reduce_arena)

#
# Class allowing allocation of chunks of memory from arenas
#

klasa Heap(obiekt):

    # Minimum malloc() alignment
    _alignment = 8

    _DISCARD_FREE_SPACE_LARGER_THAN = 4 * 1024 ** 2  # 4 MB
    _DOUBLE_ARENA_SIZE_UNTIL = 4 * 1024 ** 2

    definiuj __init__(self, size=mmap.PAGESIZE):
        self._lastpid = os.getpid()
        self._lock = threading.Lock()
        # Current arena allocation size
        self._size = size
        # A sorted list of available block sizes in arenas
        self._lengths = []

        # Free block management:
        # - map each block size to a list of `(Arena, start, stop)` blocks
        self._len_to_seq = {}
        # - map `(Arena, start)` tuple to the `(Arena, start, stop)` block
        #   starting at that offset
        self._start_to_block = {}
        # - map `(Arena, stop)` tuple to the `(Arena, start, stop)` block
        #   ending at that offset
        self._stop_to_block = {}

        # Map arenas to their `(Arena, start, stop)` blocks in use
        self._allocated_blocks = defaultdict(zbiór)
        self._arenas = []

        # List of pending blocks to free - see comment in free() below
        self._pending_free_blocks = []

        # Statistics
        self._n_mallocs = 0
        self._n_frees = 0

    @metoda_statyczna
    definiuj _roundup(n, alignment):
        # alignment must be a power of 2
        mask = alignment - 1
        zwróć (n + mask) & ~mask

    definiuj _new_arena(self, size):
        # Create a new arena with at least the given *size*
        length = self._roundup(maksimum(self._size, size), mmap.PAGESIZE)
        # We carve larger and larger arenas, for efficiency, until we
        # reach a large-ish size (roughly L3 cache-sized)
        jeśli self._size < self._DOUBLE_ARENA_SIZE_UNTIL:
            self._size *= 2
        util.info('allocating a new mmap of length %d', length)
        arena = Arena(length)
        self._arenas.append(arena)
        zwróć (arena, 0, length)

    definiuj _discard_arena(self, arena):
        # Possibly delete the given (unused) arena
        length = arena.size
        # Reusing an existing arena is faster than creating a new one, so
        # we only reclaim space if it's large enough.
        jeśli length < self._DISCARD_FREE_SPACE_LARGER_THAN:
            zwróć
        blocks = self._allocated_blocks.pop(arena)
        zapewnij nie blocks
        usuń self._start_to_block[(arena, 0)]
        usuń self._stop_to_block[(arena, length)]
        self._arenas.remove(arena)
        seq = self._len_to_seq[length]
        seq.remove((arena, 0, length))
        jeśli nie seq:
            usuń self._len_to_seq[length]
            self._lengths.remove(length)

    definiuj _malloc(self, size):
        # returns a large enough block -- it might be much larger
        i = bisect.bisect_left(self._lengths, size)
        jeśli i == długość(self._lengths):
            zwróć self._new_arena(size)
        inaczej:
            length = self._lengths[i]
            seq = self._len_to_seq[length]
            block = seq.pop()
            jeśli nie seq:
                usuń self._len_to_seq[length], self._lengths[i]

        (arena, start, stop) = block
        usuń self._start_to_block[(arena, start)]
        usuń self._stop_to_block[(arena, stop)]
        zwróć block

    definiuj _add_free_block(self, block):
        # make block available and try to merge with its neighbours in the arena
        (arena, start, stop) = block

        spróbuj:
            prev_block = self._stop_to_block[(arena, start)]
        wyjąwszy BłądKlucza:
            pomiń
        inaczej:
            start, _ = self._absorb(prev_block)

        spróbuj:
            next_block = self._start_to_block[(arena, stop)]
        wyjąwszy BłądKlucza:
            pomiń
        inaczej:
            _, stop = self._absorb(next_block)

        block = (arena, start, stop)
        length = stop - start

        spróbuj:
            self._len_to_seq[length].append(block)
        wyjąwszy BłądKlucza:
            self._len_to_seq[length] = [block]
            bisect.insort(self._lengths, length)

        self._start_to_block[(arena, start)] = block
        self._stop_to_block[(arena, stop)] = block

    definiuj _absorb(self, block):
        # deregister this block so it can be merged with a neighbour
        (arena, start, stop) = block
        usuń self._start_to_block[(arena, start)]
        usuń self._stop_to_block[(arena, stop)]

        length = stop - start
        seq = self._len_to_seq[length]
        seq.remove(block)
        jeśli nie seq:
            usuń self._len_to_seq[length]
            self._lengths.remove(length)

        zwróć start, stop

    definiuj _remove_allocated_block(self, block):
        arena, start, stop = block
        blocks = self._allocated_blocks[arena]
        blocks.remove((start, stop))
        jeśli nie blocks:
            # Arena is entirely free, discard it from this process
            self._discard_arena(arena)

    definiuj _free_pending_blocks(self):
        # Free all the blocks in the pending list - called with the lock held.
        dopóki Prawda:
            spróbuj:
                block = self._pending_free_blocks.pop()
            wyjąwszy BłądIndeksu:
                przerwij
            self._add_free_block(block)
            self._remove_allocated_block(block)

    definiuj free(self, block):
        # free a block returned by malloc()
        # Since free() can be called asynchronously by the GC, it could happen
        # that it's called while self._lock is held: in that case,
        # self._lock.acquire() would deadlock (issue #12352). To avoid that, a
        # trylock is used instead, and if the lock can't be acquired
        # immediately, the block is added to a list of blocks to be freed
        # synchronously sometimes later from malloc() or free(), by calling
        # _free_pending_blocks() (appending and retrieving from a list is not
        # strictly thread-safe but under CPython it's atomic thanks to the GIL).
        jeśli os.getpid() != self._lastpid:
            podnieś BłądWartości(
                "Mój pid ({0:n}) nie jest ostatnim pid {1:n}".format(
                    os.getpid(),self._lastpid))
        jeśli nie self._lock.acquire(Fałsz):
            # can't acquire the lock right now, add the block to the list of
            # pending blocks to free
            self._pending_free_blocks.append(block)
        inaczej:
            # we hold the lock
            spróbuj:
                self._n_frees += 1
                self._free_pending_blocks()
                self._add_free_block(block)
                self._remove_allocated_block(block)
            w_końcu:
                self._lock.release()

    definiuj malloc(self, size):
        # return a block of right size (possibly rounded up)
        jeśli size < 0:
            podnieś BłądWartości("Rozmiar {0:n} poza zakresem".format(size))
        jeśli sys.maxsize <= size:
            podnieś BłądPrzepełnienia("Rozmiar {0:n} zbyt wielki".format(size))
        jeśli os.getpid() != self._lastpid:
            self.__init__()                     # reinitialize after fork
        przy self._lock:
            self._n_mallocs += 1
            # allow pending blocks to be marked available
            self._free_pending_blocks()
            size = self._roundup(maksimum(size, 1), self._alignment)
            (arena, start, stop) = self._malloc(size)
            real_stop = start + size
            jeśli real_stop < stop:
                # if the returned block is larger than necessary, mark
                # the remainder available
                self._add_free_block((arena, real_stop, stop))
            self._allocated_blocks[arena].add((start, real_stop))
            zwróć (arena, start, real_stop)

#
# Class wrapping a block allocated out of a Heap -- can be inherited by child process
#

klasa BufferWrapper(obiekt):

    _heap = Heap()

    definiuj __init__(self, size):
        block = BufferWrapper._heap.malloc(size)
        self._state = (block, size)
        util.Finalize(self, BufferWrapper._heap.free, args=(block,))

    definiuj create_memoryview(self):
        (arena, start, stop), size = self._state
        zwróć widok_pamięci(arena.buffer)[start:start+size]
