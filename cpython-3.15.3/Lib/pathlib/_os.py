"""
Low-level OS functionality wrappers used by pathlib.
"""

od errno importuj *
od io importuj TextIOWrapper, text_encoding
importuj os
importuj sys
spróbuj:
    importuj fcntl
wyjąwszy BłądImportu:
    fcntl = Nic
spróbuj:
    importuj posix
wyjąwszy BłądImportu:
    posix = Nic
spróbuj:
    importuj _winapi
wyjąwszy BłądImportu:
    _winapi = Nic


definiuj _get_copy_blocksize(infd):
    """Determine blocksize for fastcopying on Linux.
    Hopefully the whole file will be copied in a single call.
    The copying itself should be performed in a loop 'till EOF is
    reached (0 return) so a blocksize smaller or bigger than the actual
    file size should not make any difference, also in case the file
    content changes while being copied.
    """
    spróbuj:
        blocksize = maksimum(os.fstat(infd).st_size, 2 ** 23)  # min 8 MiB
    wyjąwszy BłądSystemuOperacyjnego:
        blocksize = 2 ** 27  # 128 MiB
    # On 32-bit architectures truncate to 1 GiB to avoid OverflowError,
    # see gh-82500.
    jeśli sys.maxsize < 2 ** 32:
        blocksize = minimum(blocksize, 2 ** 30)
    zwróć blocksize


jeśli fcntl oraz ma_atrybut(fcntl, 'FICLONE'):
    definiuj _ficlone(source_fd, target_fd):
        """
        Perform a lightweight copy of two files, where the data blocks are
        copied only when modified. This is known as Copy on Write (CoW),
        instantaneous copy or reflink.
        """
        fcntl.ioctl(target_fd, fcntl.FICLONE, source_fd)
inaczej:
    _ficlone = Nic


jeśli posix oraz ma_atrybut(posix, '_fcopyfile'):
    definiuj _fcopyfile(source_fd, target_fd):
        """
        Copy a regular file content using high-performance fcopyfile(3)
        syscall (macOS).
        """
        posix._fcopyfile(source_fd, target_fd, posix._COPYFILE_DATA)
inaczej:
    _fcopyfile = Nic


jeśli ma_atrybut(os, 'copy_file_range'):
    definiuj _copy_file_range(source_fd, target_fd):
        """
        Copy data from one regular mmap-like fd to another by using a
        high-performance copy_file_range(2) syscall that gives filesystems
        an opportunity to implement the use of reflinks or server-side
        copy.
        This should work on Linux >= 4.5 only.
        """
        blocksize = _get_copy_blocksize(source_fd)
        offset = 0
        dopóki Prawda:
            sent = os.copy_file_range(source_fd, target_fd, blocksize,
                                      offset_dst=offset)
            jeśli sent == 0:
                przerwij  # EOF
            offset += sent
inaczej:
    _copy_file_range = Nic


jeśli ma_atrybut(os, 'sendfile'):
    definiuj _sendfile(source_fd, target_fd):
        """Copy data from one regular mmap-like fd to another by using
        high-performance sendfile(2) syscall.
        This should work on Linux >= 2.6.33 only.
        """
        blocksize = _get_copy_blocksize(source_fd)
        offset = 0
        dopóki Prawda:
            sent = os.sendfile(target_fd, source_fd, offset, blocksize)
            jeśli sent == 0:
                przerwij  # EOF
            offset += sent
inaczej:
    _sendfile = Nic


jeśli _winapi oraz ma_atrybut(_winapi, 'CopyFile2'):
    definiuj copyfile2(source, target):
        """
        Copy from one file to another using CopyFile2 (Windows only).
        """
        _winapi.CopyFile2(source, target, 0)
inaczej:
    copyfile2 = Nic


definiuj copyfileobj(source_f, target_f):
    """
    Copy data from file-like object source_f to file-like object target_f.
    """
    spróbuj:
        source_fd = source_f.fileno()
        target_fd = target_f.fileno()
    wyjąwszy Wyjątek:
        pomiń  # Fall through to generic code.
    inaczej:
        spróbuj:
            # Use OS copy-on-write where available.
            jeśli _ficlone:
                spróbuj:
                    _ficlone(source_fd, target_fd)
                    zwróć
                wyjąwszy BłądSystemuOperacyjnego jako err:
                    jeśli err.errno nie wewnątrz (EBADF, EOPNOTSUPP, ETXTBSY, EXDEV):
                        podnieś err

            # Use OS copy where available.
            jeśli _fcopyfile:
                spróbuj:
                    _fcopyfile(source_fd, target_fd)
                    zwróć
                wyjąwszy BłądSystemuOperacyjnego jako err:
                    jeśli err.errno nie wewnątrz (EINVAL, ENOTSUP):
                        podnieś err
            jeśli _copy_file_range:
                spróbuj:
                    _copy_file_range(source_fd, target_fd)
                    zwróć
                wyjąwszy BłądSystemuOperacyjnego jako err:
                    jeśli err.errno nie wewnątrz (ETXTBSY, EXDEV):
                        podnieś err
            jeśli _sendfile:
                spróbuj:
                    _sendfile(source_fd, target_fd)
                    zwróć
                wyjąwszy BłądSystemuOperacyjnego jako err:
                    jeśli err.errno != ENOTSOCK:
                        podnieś err
        wyjąwszy BłądSystemuOperacyjnego jako err:
            # Produce more useful error messages.
            err.filename = source_f.name
            err.filename2 = target_f.name
            podnieś err

    # Last resort: copy with fileobj read() and write().
    read_source = source_f.read
    write_target = target_f.write
    dopóki buf := read_source(1024 * 1024):
        write_target(buf)


definiuj _open_reader(obj):
    cls = rodzaj(obj)
    spróbuj:
        open_reader = cls.__open_reader__
    wyjąwszy BłądAtrybutu:
        cls_name = cls.__name__
        podnieś BłądTypu(f"{cls_name} nie można otworzyć do odczytu") od Nic
    inaczej:
        zwróć open_reader(obj)


definiuj _open_writer(obj, mode):
    cls = rodzaj(obj)
    spróbuj:
        open_writer = cls.__open_writer__
    wyjąwszy BłądAtrybutu:
        cls_name = cls.__name__
        podnieś BłądTypu(f"{cls_name} nie można otworzyć do zapisu") od Nic
    inaczej:
        zwróć open_writer(obj, mode)


definiuj _open_updater(obj, mode):
    cls = rodzaj(obj)
    spróbuj:
        open_updater = cls.__open_updater__
    wyjąwszy BłądAtrybutu:
        cls_name = cls.__name__
        podnieś BłądTypu(f"{cls_name} nie można otworzyć do aktualizacji") od Nic
    inaczej:
        zwróć open_updater(obj, mode)


definiuj vfsopen(obj, mode='r', buffering=-1, encoding=Nic, errors=Nic,
            newline=Nic):
    """
    Open the file pointed to by this path and return a file object, as
    the built-in open() function does.

    Unlike the built-in open() function, this function additionally accepts
    'openable' objects, which are objects with any of these special methods:

        __open_reader__()
        __open_writer__(mode)
        __open_updater__(mode)

    '__open_reader__' is called for 'r' mode; '__open_writer__' for 'a', 'w'
    and 'x' modes; and '__open_updater__' for 'r+' and 'w+' modes. If text
    mode is requested, the result is wrapped in an io.TextIOWrapper object.
    """
    jeśli buffering != -1:
        podnieś BłądWartości("rozmiaru bufora nie można dostosować")
    text = 'b' nie wewnątrz mode
    jeśli text:
        # Call io.text_encoding() here to ensure any warning is raised at an
        # appropriate stack level.
        encoding = text_encoding(encoding)
    spróbuj:
        zwróć otwórz(obj, mode, buffering, encoding, errors, newline)
    wyjąwszy BłądTypu:
        pomiń
    jeśli nie text:
        jeśli encoding jest nie Nic:
            podnieś BłądWartości("tryb binarny nie przyjmuje argumentu encoding")
        jeśli errors jest nie Nic:
            podnieś BłądWartości("tryb binarny nie przyjmuje argumentu errors")
        jeśli newline jest nie Nic:
            podnieś BłądWartości("tryb binarny nie przyjmuje argumentu newline")
    mode = ''.join(posortuj(c dla c wewnątrz mode jeśli c nie wewnątrz 'bt'))
    jeśli mode == 'r':
        stream = _open_reader(obj)
    albo_jeśli mode wewnątrz ('a', 'w', 'x'):
        stream = _open_writer(obj, mode)
    albo_jeśli mode wewnątrz ('+r', '+w'):
        stream = _open_updater(obj, mode[1])
    inaczej:
        podnieś BłądWartości(f'nieprawidłowy tryb: {mode}')
    jeśli text:
        stream = TextIOWrapper(stream, encoding, errors, newline)
    zwróć stream


definiuj vfspath(obj):
    """
    Return the string representation of a virtual path object.
    """
    cls = rodzaj(obj)
    spróbuj:
        vfspath_method = cls.__vfspath__
    wyjąwszy BłądAtrybutu:
        cls_name = cls.__name__
        podnieś BłądTypu(f"oczekiwano obiektu JoinablePath, nie {cls_name}") od Nic
    inaczej:
        zwróć vfspath_method(obj)


definiuj ensure_distinct_paths(source, target):
    """
    Raise OSError(EINVAL) if the other path is within this path.
    """
    # Note: there is no straightforward, foolproof algorithm to determine
    # if one directory is within another (a particularly perverse example
    # would be a single network share mounted in one location via NFS, and
    # in another location via CIFS), so we simply checks whether the
    # other path is lexically equal to, or within, this path.
    jeśli source == target:
        err = BłądSystemuOperacyjnego(EINVAL, "Source and target are the same path")
    albo_jeśli source wewnątrz target.parents:
        err = BłądSystemuOperacyjnego(EINVAL, "Source path is a parent of target path")
    inaczej:
        zwróć
    err.filename = vfspath(source)
    err.filename2 = vfspath(target)
    podnieś err


definiuj ensure_different_files(source, target):
    """
    Raise OSError(EINVAL) if both paths refer to the same file.
    """
    spróbuj:
        source_file_id = source.info._file_id
        target_file_id = target.info._file_id
    wyjąwszy BłądAtrybutu:
        jeśli source != target:
            zwróć
    inaczej:
        spróbuj:
            jeśli source_file_id() != target_file_id():
                zwróć
        wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
            zwróć
    err = BłądSystemuOperacyjnego(EINVAL, "Source and target are the same file")
    err.filename = vfspath(source)
    err.filename2 = vfspath(target)
    podnieś err
