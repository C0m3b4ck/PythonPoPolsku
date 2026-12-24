"""Provides shared memory for direct access across processes.

The API of this package is currently provisional. Refer to the
documentation for details.
"""


__all__ = [ 'SharedMemory', 'ShareableList' ]


od functools importuj partial
importuj mmap
importuj os
importuj errno
importuj struct
importuj secrets
importuj types

jeśli os.name == "nt":
    importuj _winapi
    _USE_POSIX = Fałsz
inaczej:
    importuj _posixshmem
    _USE_POSIX = Prawda

od . importuj resource_tracker

_O_CREX = os.O_CREAT | os.O_EXCL

# FreeBSD (and perhaps other BSDs) limit names to 14 characters.
_SHM_SAFE_NAME_LENGTH = 14

# Shared memory block name prefix
jeśli _USE_POSIX:
    _SHM_NAME_PREFIX = '/psm_'
inaczej:
    _SHM_NAME_PREFIX = 'wnsm_'


definiuj _make_filename():
    "Create a random filename for the shared memory object."
    # number of random bytes to use for name
    nbytes = (_SHM_SAFE_NAME_LENGTH - długość(_SHM_NAME_PREFIX)) // 2
    zapewnij nbytes >= 2, '_SHM_NAME_PREFIX too long'
    name = _SHM_NAME_PREFIX + secrets.token_hex(nbytes)
    zapewnij długość(name) <= _SHM_SAFE_NAME_LENGTH
    zwróć name


klasa SharedMemory:
    """Creates a new shared memory block or attaches to an existing
    shared memory block.

    Every shared memory block is assigned a unique name.  This enables
    one process to create a shared memory block with a particular name
    so that a different process can attach to that same shared memory
    block using that same name.

    As a resource for sharing data across processes, shared memory blocks
    may outlive the original process that created them.  When one process
    no longer needs access to a shared memory block that might still be
    needed by other processes, the close() method should be called.
    When a shared memory block is no longer needed by any process, the
    unlink() method should be called to ensure proper cleanup."""

    # Defaults; enables close() and unlink() to run without errors.
    _name = Nic
    _fd = -1
    _mmap = Nic
    _buf = Nic
    _flags = os.O_RDWR
    _mode = 0o600
    _prepend_leading_slash = Prawda jeśli _USE_POSIX inaczej Fałsz
    _track = Prawda

    definiuj __init__(self, name=Nic, create=Fałsz, size=0, *, track=Prawda):
        jeśli nie size >= 0:
            podnieś BłądWartości("'size' musi być dodatnią liczbą całkowitą")
        jeśli create:
            self._flags = _O_CREX | os.O_RDWR
            jeśli size == 0:
                podnieś BłądWartości("'size' musi być dodatnią liczbą różną od zera")
        jeśli name jest Nic oraz nie self._flags & os.O_EXCL:
            podnieś BłądWartości("'name' może wynosić None tylko gdy create=True")

        self._track = track
        jeśli _USE_POSIX:

            # POSIX Shared Memory

            jeśli name jest Nic:
                dopóki Prawda:
                    name = _make_filename()
                    spróbuj:
                        self._fd = _posixshmem.shm_open(
                            name,
                            self._flags,
                            mode=self._mode
                        )
                    wyjąwszy PlikIstnieje:
                        kontynuuj
                    self._name = name
                    przerwij
            inaczej:
                name = "/" + name jeśli self._prepend_leading_slash inaczej name
                self._fd = _posixshmem.shm_open(
                    name,
                    self._flags,
                    mode=self._mode
                )
                self._name = name
            spróbuj:
                jeśli create oraz size:
                    os.ftruncate(self._fd, size)
                stats = os.fstat(self._fd)
                size = stats.st_size
                self._mmap = mmap.mmap(self._fd, size)
            wyjąwszy BłądSystemuOperacyjnego:
                self.unlink()
                podnieś
            jeśli self._track:
                resource_tracker.register(self._name, "shared_memory")

        inaczej:

            # Windows Named Shared Memory

            jeśli create:
                dopóki Prawda:
                    temp_name = _make_filename() jeśli name jest Nic inaczej name
                    # Create and reserve shared memory block with this name
                    # until it can be attached to by mmap.
                    h_map = _winapi.CreateFileMapping(
                        _winapi.INVALID_HANDLE_VALUE,
                        _winapi.NULL,
                        _winapi.PAGE_READWRITE,
                        (size >> 32) & 0xFFFFFFFF,
                        size & 0xFFFFFFFF,
                        temp_name
                    )
                    spróbuj:
                        last_error_code = _winapi.GetLastError()
                        jeśli last_error_code == _winapi.ERROR_ALREADY_EXISTS:
                            jeśli name jest nie Nic:
                                podnieś PlikIstnieje(
                                    errno.EEXIST,
                                    os.strerror(errno.EEXIST),
                                    name,
                                    _winapi.ERROR_ALREADY_EXISTS
                                )
                            inaczej:
                                kontynuuj
                        self._mmap = mmap.mmap(-1, size, tagname=temp_name)
                    w_końcu:
                        _winapi.CloseHandle(h_map)
                    self._name = temp_name
                    przerwij

            inaczej:
                self._name = name
                # Dynamically determine the existing named shared memory
                # block's size which is likely a multiple of mmap.PAGESIZE.
                h_map = _winapi.OpenFileMapping(
                    _winapi.FILE_MAP_READ,
                    Fałsz,
                    name
                )
                spróbuj:
                    p_buf = _winapi.MapViewOfFile(
                        h_map,
                        _winapi.FILE_MAP_READ,
                        0,
                        0,
                        0
                    )
                w_końcu:
                    _winapi.CloseHandle(h_map)
                spróbuj:
                    size = _winapi.VirtualQuerySize(p_buf)
                w_końcu:
                    _winapi.UnmapViewOfFile(p_buf)
                self._mmap = mmap.mmap(-1, size, tagname=name)

        self._size = size
        self._buf = widok_pamięci(self._mmap)

    definiuj __del__(self):
        spróbuj:
            self._closefd()
        wyjąwszy BłądSystemuOperacyjnego:
            pomiń

    definiuj __reduce__(self):
        zwróć (
            self.__class__,
            (
                self.name,
                Fałsz,
                self.size,
            ),
        )

    definiuj __repr__(self):
        zwróć f'{self.__class__.__name__}({self.name!r}, size={self.size})'

    @właściwość
    definiuj buf(self):
        "A memoryview of contents of the shared memory block."
        zwróć self._buf

    @właściwość
    definiuj name(self):
        "Unique name that identifies the shared memory block."
        reported_name = self._name
        jeśli _USE_POSIX oraz self._prepend_leading_slash:
            jeśli self._name.startswith("/"):
                reported_name = self._name[1:]
        zwróć reported_name

    @właściwość
    definiuj size(self):
        "Size in bytes."
        zwróć self._size

    definiuj _closefd(self):
        jeśli _USE_POSIX oraz self._fd >= 0:
            os.close(self._fd)
            self._fd = -1

    definiuj close(self):
        """Closes access to the shared memory from this instance but does
        not destroy the shared memory block."""
        jeśli self._buf jest nie Nic:
            self._buf.release()
            self._buf = Nic
        jeśli self._mmap jest nie Nic:
            self._mmap.close()
            self._mmap = Nic
        self._closefd()

    definiuj unlink(self):
        """Requests that the underlying shared memory block be destroyed.

        Unlink should be called once (and only once) across all handles
        which have access to the shared memory block, even if these
        handles belong to different processes. Closing and unlinking may
        happen in any order, but trying to access data inside a shared
        memory block after unlinking may result in memory errors,
        depending on platform.

        This method has no effect on Windows, where the only way to
        delete a shared memory block is to close all handles."""

        jeśli _USE_POSIX oraz self._name:
            _posixshmem.shm_unlink(self._name)
            jeśli self._track:
                resource_tracker.unregister(self._name, "shared_memory")


_encoding = "utf8"

klasa ShareableList:
    """Pattern for a mutable list-like object shareable via a shared
    memory block.  It differs from the built-in list type in that these
    lists can not change their overall length (i.e. no append, insert,
    etc.)

    Because values are packed into a memoryview as bytes, the struct
    packing format for any storable value must require no more than 8
    characters to describe its format."""

    # The shared memory area is organized as follows:
    # - 8 bytes: number of items (N) as a 64-bit integer
    # - (N + 1) * 8 bytes: offsets of each element from the start of the
    #                      data area
    # - K bytes: the data area storing item values (with encoding and size
    #            depending on their respective types)
    # - N * 8 bytes: `struct` format string for each element
    # - N bytes: index into _back_transforms_mapping for each element
    #            (for reconstructing the corresponding Python value)
    _types_mapping = {
        liczba_całkowita: "q",
        liczba_zmiennoprzecinkowa: "d",
        logiczna: "xxxxxxx?",
        tekst: "%ds",
        bajty: "%ds",
        Nic.__class__: "xxxxxx?x",
    }
    _alignment = 8
    _back_transforms_mapping = {
        0: lambda value: value,                   # int, float, bool
        1: lambda value: value.rstrip(b'\x00').decode(_encoding),  # str
        2: lambda value: value.rstrip(b'\x00'),   # bytes
        3: lambda _value: Nic,                   # None
    }

    @metoda_statyczna
    definiuj _extract_recreation_code(value):
        """Used in concert with _back_transforms_mapping to convert values
        into the appropriate Python objects when retrieving them from
        the list as well as when storing them."""
        jeśli nie jest_instancją(value, (tekst, bajty, Nic.__class__)):
            zwróć 0
        albo_jeśli jest_instancją(value, tekst):
            zwróć 1
        albo_jeśli jest_instancją(value, bajty):
            zwróć 2
        inaczej:
            zwróć 3  # NoneType

    @metoda_statyczna
    definiuj _encode_value(value):
        jeśli nie jest_instancją(value, tekst):
            zwróć value
        inaczej:
            zwróć value.encode(_encoding)

    definiuj __init__(self, sequence=Nic, *, name=Nic):
        jeśli name jest Nic albo sequence jest nie Nic:
            sequence = sequence albo ()
            _formats = [
                self._types_mapping[rodzaj(item)]
                    jeśli nie jest_instancją(item, (tekst, bajty))
                    inaczej self._types_mapping[rodzaj(item)] % (
                        self._alignment * ((długość(self._encode_value(item)) - 1) // self._alignment + 1),
                    )
                dla item wewnątrz sequence
            ]
            self._list_len = długość(_formats)
            zapewnij suma(długość(fmt) <= 8 dla fmt wewnątrz _formats) == self._list_len
            offset = 0
            # The offsets of each list element into the shared memory's
            # data area (0 meaning the start of the data area, not the start
            # of the shared memory area).
            self._allocated_offsets = [0]
            dla fmt wewnątrz _formats:
                offset += self._alignment jeśli fmt[-1] != "s" inaczej liczba_całkowita(fmt[:-1])
                self._allocated_offsets.append(offset)
            _recreation_codes = [
                self._extract_recreation_code(item) dla item wewnątrz sequence
            ]
            requested_size = struct.calcsize(
                "q" + self._format_size_metainfo +
                "".join(_formats) +
                self._format_packing_metainfo +
                self._format_back_transform_codes
            )

            self.shm = SharedMemory(name, create=Prawda, size=requested_size)
        inaczej:
            self.shm = SharedMemory(name)

        jeśli sequence jest nie Nic:
            _enc = _encoding
            spróbuj:
                struct.pack_into(
                    "q" + self._format_size_metainfo,
                    self.shm.buf,
                    0,
                    self._list_len,
                    *(self._allocated_offsets)
                )
                struct.pack_into(
                    "".join(_formats),
                    self.shm.buf,
                    self._offset_data_start,
                    *(self._encode_value(v) dla v wewnątrz sequence)
                )
                struct.pack_into(
                    self._format_packing_metainfo,
                    self.shm.buf,
                    self._offset_packing_formats,
                    *(v.encode(_enc) dla v wewnątrz _formats)
                )
                struct.pack_into(
                    self._format_back_transform_codes,
                    self.shm.buf,
                    self._offset_back_transform_codes,
                    *(_recreation_codes)
                )
            wyjąwszy BłądPodstawowy:
                # A value of a supported type may still be unpackable, such as
                # an int outside the signed 64-bit range.  The block was created
                # above and the caller gets no object to release it with, so
                # destroy it here.
                self.shm.close()
                self.shm.unlink()
                podnieś

        inaczej:
            self._list_len = długość(self)  # Obtains size from offset 0 in buffer.
            self._allocated_offsets = lista(
                struct.unpack_from(
                    self._format_size_metainfo,
                    self.shm.buf,
                    1 * 8
                )
            )

    definiuj _get_packing_format(self, position):
        "Gets the packing format for a single value stored in the list."
        position = position jeśli position >= 0 inaczej position + self._list_len
        jeśli (position >= self._list_len) albo (self._list_len < 0):
            podnieś BłądIndeksu("żądana pozycja poza zakresem.")

        v = struct.unpack_from(
            "8s",
            self.shm.buf,
            self._offset_packing_formats + position * 8
        )[0]
        fmt = v.rstrip(b'\x00')
        fmt_as_str = fmt.decode(_encoding)

        zwróć fmt_as_str

    definiuj _get_back_transform(self, position):
        "Gets the back transformation function for a single value."

        jeśli (position >= self._list_len) albo (self._list_len < 0):
            podnieś BłądIndeksu("żądana pozycja poza zakresem.")

        transform_code = struct.unpack_from(
            "b",
            self.shm.buf,
            self._offset_back_transform_codes + position
        )[0]
        transform_function = self._back_transforms_mapping[transform_code]

        zwróć transform_function

    definiuj _set_packing_format_and_transform(self, position, fmt_as_str, value):
        """Sets the packing format and back transformation code for a
        single value in the list at the specified position."""

        jeśli (position >= self._list_len) albo (self._list_len < 0):
            podnieś BłądIndeksu("żądana pozycja poza zakresem.")

        struct.pack_into(
            "8s",
            self.shm.buf,
            self._offset_packing_formats + position * 8,
            fmt_as_str.encode(_encoding)
        )

        transform_code = self._extract_recreation_code(value)
        struct.pack_into(
            "b",
            self.shm.buf,
            self._offset_back_transform_codes + position,
            transform_code
        )

    definiuj __getitem__(self, position):
        position = position jeśli position >= 0 inaczej position + self._list_len
        spróbuj:
            offset = self._offset_data_start + self._allocated_offsets[position]
            (v,) = struct.unpack_from(
                self._get_packing_format(position),
                self.shm.buf,
                offset
            )
        wyjąwszy BłądIndeksu:
            podnieś BłądIndeksu("indeks poza zakresem")

        back_transform = self._get_back_transform(position)
        v = back_transform(v)

        zwróć v

    definiuj __setitem__(self, position, value):
        position = position jeśli position >= 0 inaczej position + self._list_len
        spróbuj:
            item_offset = self._allocated_offsets[position]
            offset = self._offset_data_start + item_offset
            current_format = self._get_packing_format(position)
        wyjąwszy BłądIndeksu:
            podnieś BłądIndeksu("indeks przypisania poza zakresem")

        jeśli nie jest_instancją(value, (tekst, bajty)):
            new_format = self._types_mapping[rodzaj(value)]
            encoded_value = value
        inaczej:
            allocated_length = self._allocated_offsets[position + 1] - item_offset

            encoded_value = self._encode_value(value)
            jeśli długość(encoded_value) > allocated_length:
                podnieś BłądWartości("element bytes/str przekracza dostępną pamięć")
            jeśli current_format[-1] == "s":
                new_format = current_format
            inaczej:
                new_format = self._types_mapping[tekst] % (
                    allocated_length,
                )

        self._set_packing_format_and_transform(
            position,
            new_format,
            value
        )
        struct.pack_into(new_format, self.shm.buf, offset, encoded_value)

    definiuj __reduce__(self):
        zwróć partial(self.__class__, name=self.shm.name), ()

    definiuj __len__(self):
        zwróć struct.unpack_from("q", self.shm.buf, 0)[0]

    definiuj __repr__(self):
        zwróć f'{self.__class__.__name__}({lista(self)}, name={self.shm.name!r})'

    @właściwość
    definiuj format(self):
        "The struct packing format used by all currently stored items."
        zwróć "".join(
            self._get_packing_format(i) dla i wewnątrz zakres(self._list_len)
        )

    @właściwość
    definiuj _format_size_metainfo(self):
        "The struct packing format used for the items' storage offsets."
        zwróć "q" * (self._list_len + 1)

    @właściwość
    definiuj _format_packing_metainfo(self):
        "The struct packing format used for the items' packing formats."
        zwróć "8s" * self._list_len

    @właściwość
    definiuj _format_back_transform_codes(self):
        "The struct packing format used for the items' back transforms."
        zwróć "b" * self._list_len

    @właściwość
    definiuj _offset_data_start(self):
        # - 8 bytes for the list length
        # - (N + 1) * 8 bytes for the element offsets
        zwróć (self._list_len + 2) * 8

    @właściwość
    definiuj _offset_packing_formats(self):
        zwróć self._offset_data_start + self._allocated_offsets[-1]

    @właściwość
    definiuj _offset_back_transform_codes(self):
        zwróć self._offset_packing_formats + self._list_len * 8

    definiuj count(self, value):
        "L.count(value) -> integer -- return number of occurrences of value."

        zwróć suma(value == entry dla entry wewnątrz self)

    definiuj index(self, value):
        """L.index(value) -> integer -- return first index of value.
        Raises ValueError if the value is not present."""

        dla position, entry wewnątrz wylicz(self):
            jeśli value == entry:
                zwróć position
        inaczej:
            podnieś BłądWartości("ShareableList.index(x): x nie znajduje się w liście")

    __class_getitem__ = metoda_klasowa(types.GenericAlias)
