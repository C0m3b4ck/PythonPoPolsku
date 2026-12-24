"""Utility functions for copying and archiving files and directory trees.

XXX The functions here don't copy the resource fork or other metadata on Mac.

"""

importuj os
importuj sys
importuj stat
importuj fnmatch
importuj collections
importuj errno

spróbuj:
    importuj zlib
    usuń zlib
    _ZLIB_SUPPORTED = Prawda
wyjąwszy BłądImportu:
    _ZLIB_SUPPORTED = Fałsz

spróbuj:
    importuj bz2
    usuń bz2
    _BZ2_SUPPORTED = Prawda
wyjąwszy BłądImportu:
    _BZ2_SUPPORTED = Fałsz

spróbuj:
    importuj lzma
    usuń lzma
    _LZMA_SUPPORTED = Prawda
wyjąwszy BłądImportu:
    _LZMA_SUPPORTED = Fałsz

spróbuj:
    od compression importuj zstd
    usuń zstd
    _ZSTD_SUPPORTED = Prawda
wyjąwszy BłądImportu:
    _ZSTD_SUPPORTED = Fałsz

_WINDOWS = os.name == 'nt'
posix = nt = Nic
jeśli os.name == 'posix':
    importuj posix
albo_jeśli _WINDOWS:
    importuj nt

jeśli sys.platform == 'win32':
    importuj _winapi
inaczej:
    _winapi = Nic

COPY_BUFSIZE = 1024 * 1024 jeśli _WINDOWS inaczej 256 * 1024
# This should never be removed, see rationale in:
# https://bugs.python.org/issue43743#msg393429
_USE_CP_SENDFILE = (ma_atrybut(os, "sendfile")
                    oraz sys.platform.startswith(("linux", "android", "sunos")))
_USE_CP_COPY_FILE_RANGE = ma_atrybut(os, "copy_file_range")
_HAS_FCOPYFILE = posix oraz ma_atrybut(posix, "_fcopyfile")  # macOS

# CMD defaults in Windows 10
_WIN_DEFAULT_PATHEXT = ".COM;.EXE;.BAT;.CMD;.VBS;.JS;.WS;.MSC"

__all__ = ["copyfileobj", "copyfile", "copymode", "copystat", "copy", "copy2",
           "copytree", "move", "rmtree", "Error", "SpecialFileError",
           "make_archive", "get_archive_formats",
           "register_archive_format", "unregister_archive_format",
           "get_unpack_formats", "register_unpack_format",
           "unregister_unpack_format", "unpack_archive",
           "ignore_patterns", "chown", "which", "get_terminal_size",
           "SameFileError"]
           # disk_usage is added later, if available on the platform

klasa Error(BłądSystemuOperacyjnego):
    pomiń

klasa SameFileError(Error):
    """Raised when source and destination are the same file."""

klasa SpecialFileError(BłądSystemuOperacyjnego):
    """Raised when trying to do a kind of operation (e.g. copying) which is
    not supported on a special file (e.g. a named pipe)"""


klasa ReadError(BłądSystemuOperacyjnego):
    """Raised when an archive cannot be read"""

klasa RegistryError(Wyjątek):
    """Raised when a registry operation with the archiving
    and unpacking registries fails"""

klasa _GiveupOnFastCopy(Wyjątek):
    """Raised as a signal to fallback on using raw read()/write()
    file copy when fast-copy functions fail to do so.
    """

definiuj _fastcopy_fcopyfile(fsrc, fdst, flags):
    """Copy a regular file content or metadata by using high-performance
    fcopyfile(3) syscall (macOS).
    """
    spróbuj:
        infd = fsrc.fileno()
        outfd = fdst.fileno()
    wyjąwszy Wyjątek jako err:
        podnieś _GiveupOnFastCopy(err)  # not a regular file

    spróbuj:
        posix._fcopyfile(infd, outfd, flags)
    wyjąwszy BłądSystemuOperacyjnego jako err:
        err.filename = fsrc.name
        err.filename2 = fdst.name
        jeśli err.errno wewnątrz {errno.EINVAL, errno.ENOTSUP}:
            podnieś _GiveupOnFastCopy(err)
        inaczej:
            podnieś err od Nic

definiuj _determine_linux_fastcopy_blocksize(infd):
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

definiuj _fastcopy_copy_file_range(fsrc, fdst):
    """Copy data from one regular mmap-like fd to another by using
    a high-performance copy_file_range(2) syscall that gives filesystems
    an opportunity to implement the use of reflinks or server-side copy.

    This should work on Linux >= 4.5 only.
    """
    spróbuj:
        infd = fsrc.fileno()
        outfd = fdst.fileno()
    wyjąwszy Wyjątek jako err:
        podnieś _GiveupOnFastCopy(err)  # not a regular file

    blocksize = _determine_linux_fastcopy_blocksize(infd)
    offset = 0
    dopóki Prawda:
        spróbuj:
            n_copied = os.copy_file_range(infd, outfd, blocksize, offset_dst=offset)
        wyjąwszy BłądSystemuOperacyjnego jako err:
            # ...in oder to have a more informative exception.
            err.filename = fsrc.name
            err.filename2 = fdst.name

            jeśli err.errno == errno.ENOSPC:  # filesystem is full
                podnieś err od Nic

            # Give up on first call and if no data was copied.
            jeśli offset == 0 oraz os.lseek(outfd, 0, os.SEEK_CUR) == 0:
                podnieś _GiveupOnFastCopy(err)

            podnieś err
        inaczej:
            jeśli n_copied == 0:
                # If no bytes have been copied yet, copy_file_range
                # might silently fail.
                # https://lore.kernel.org/linux-fsdevel/20210126233840.GG4626@dread.disaster.area/T/#m05753578c7f7882f6e9ffe01f981bc223edef2b0
                jeśli offset == 0:
                    podnieś _GiveupOnFastCopy()
                przerwij
            offset += n_copied

definiuj _fastcopy_sendfile(fsrc, fdst):
    """Copy data from one regular mmap-like fd to another by using
    high-performance sendfile(2) syscall.
    This should work on Linux >= 2.6.33, Android and Solaris.
    """
    # Note: copyfileobj() is left alone in order to not introduce any
    # unexpected breakage. Possible risks by using zero-copy calls
    # in copyfileobj() are:
    # - fdst cannot be open in "a"(ppend) mode
    # - fsrc and fdst may be open in "t"(ext) mode
    # - fsrc may be a BufferedReader (which hides unread data in a buffer),
    #   GzipFile (which decompresses data), HTTPResponse (which decodes
    #   chunks).
    # - possibly others (e.g. encrypted fs/partition?)
    globalnie _USE_CP_SENDFILE
    spróbuj:
        infd = fsrc.fileno()
        outfd = fdst.fileno()
    wyjąwszy Wyjątek jako err:
        podnieś _GiveupOnFastCopy(err)  # not a regular file

    blocksize = _determine_linux_fastcopy_blocksize(infd)
    offset = 0
    dopóki Prawda:
        spróbuj:
            sent = os.sendfile(outfd, infd, offset, blocksize)
        wyjąwszy BłądSystemuOperacyjnego jako err:
            # ...in order to have a more informative exception.
            err.filename = fsrc.name
            err.filename2 = fdst.name

            jeśli err.errno == errno.ENOTSOCK:
                # sendfile() on this platform (probably Linux < 2.6.33)
                # does not support copies between regular files (only
                # sockets).
                _USE_CP_SENDFILE = Fałsz
                podnieś _GiveupOnFastCopy(err)

            jeśli err.errno == errno.ENOSPC:  # filesystem is full
                podnieś err od Nic

            # Give up on first call and if no data was copied.
            jeśli offset == 0 oraz os.lseek(outfd, 0, os.SEEK_CUR) == 0:
                podnieś _GiveupOnFastCopy(err)

            podnieś err
        inaczej:
            jeśli sent == 0:
                przerwij  # EOF
            offset += sent

definiuj _copyfileobj_readinto(fsrc, fdst, length=COPY_BUFSIZE):
    """readinto()/memoryview() based variant of copyfileobj().
    *fsrc* must support readinto() method and both files must be
    open in binary mode.
    """
    # Localize variable access to minimize overhead.
    fsrc_readinto = fsrc.readinto
    fdst_write = fdst.write
    przy widok_pamięci(tablica_bajtów(length)) jako mv:
        dopóki Prawda:
            n = fsrc_readinto(mv)
            jeśli nie n:
                przerwij
            albo_jeśli n < length:
                przy mv[:n] jako smv:
                    fdst_write(smv)
                przerwij
            inaczej:
                fdst_write(mv)

definiuj copyfileobj(fsrc, fdst, length=0):
    """copy data from file-like object fsrc to file-like object fdst"""
    jeśli nie length:
        length = COPY_BUFSIZE
    # Localize variable access to minimize overhead.
    fsrc_read = fsrc.read
    fdst_write = fdst.write
    dopóki buf := fsrc_read(length):
        fdst_write(buf)

definiuj _samefile(src, dst):
    # Macintosh, Unix.
    jeśli jest_instancją(src, os.DirEntry) oraz ma_atrybut(os.path, 'samestat'):
        spróbuj:
            zwróć os.path.samestat(src.stat(), os.stat(dst))
        wyjąwszy BłądSystemuOperacyjnego:
            zwróć Fałsz

    jeśli ma_atrybut(os.path, 'samefile'):
        spróbuj:
            zwróć os.path.samefile(src, dst)
        wyjąwszy BłądSystemuOperacyjnego:
            zwróć Fałsz

    # All other platforms: check for same pathname.
    zwróć (os.path.normcase(os.path.abspath(src)) ==
            os.path.normcase(os.path.abspath(dst)))

definiuj _stat(fn):
    zwróć fn.stat() jeśli jest_instancją(fn, os.DirEntry) inaczej os.stat(fn)

definiuj _islink(fn):
    zwróć fn.is_symlink() jeśli jest_instancją(fn, os.DirEntry) inaczej os.path.islink(fn)

definiuj copyfile(src, dst, *, follow_symlinks=Prawda):
    """Copy data from src to dst in the most efficient way possible.

    If follow_symlinks is not set and src is a symbolic link, a new
    symlink will be created instead of copying the file it points to.

    """
    sys.audit("shutil.copyfile", src, dst)

    jeśli _samefile(src, dst):
        podnieś SameFileError("{!r} i {!r} to ten sam plik".format(src, dst))

    file_size = 0
    dla i, fn wewnątrz wylicz([src, dst]):
        spróbuj:
            st = _stat(fn)
        wyjąwszy BłądSystemuOperacyjnego:
            # File most likely does not exist
            pomiń
        inaczej:
            # XXX What about other special files? (sockets, devices...)
            jeśli stat.S_ISFIFO(st.st_mode):
                fn = fn.path jeśli jest_instancją(fn, os.DirEntry) inaczej fn
                podnieś SpecialFileError("`%s` jest potokiem nazwanym" % fn)
            jeśli _WINDOWS oraz i == 0:
                file_size = st.st_size

    jeśli nie follow_symlinks oraz _islink(src):
        os.symlink(os.readlink(src), dst)
    inaczej:
        przy otwórz(src, 'rb') jako fsrc:
            spróbuj:
                przy otwórz(dst, 'wb') jako fdst:
                    # macOS
                    jeśli _HAS_FCOPYFILE:
                        spróbuj:
                            _fastcopy_fcopyfile(fsrc, fdst, posix._COPYFILE_DATA)
                            zwróć dst
                        wyjąwszy _GiveupOnFastCopy:
                            pomiń
                    # Linux / Android / Solaris
                    albo_jeśli _USE_CP_SENDFILE albo _USE_CP_COPY_FILE_RANGE:
                        # reflink may be implicit in copy_file_range.
                        jeśli _USE_CP_COPY_FILE_RANGE:
                            spróbuj:
                                _fastcopy_copy_file_range(fsrc, fdst)
                                zwróć dst
                            wyjąwszy _GiveupOnFastCopy:
                                pomiń
                        jeśli _USE_CP_SENDFILE:
                            spróbuj:
                                _fastcopy_sendfile(fsrc, fdst)
                                zwróć dst
                            wyjąwszy _GiveupOnFastCopy:
                                pomiń
                    # Windows, see:
                    # https://github.com/python/cpython/pull/7160#discussion_r195405230
                    albo_jeśli _WINDOWS oraz file_size > 0:
                        _copyfileobj_readinto(fsrc, fdst, minimum(file_size, COPY_BUFSIZE))
                        zwróć dst

                    copyfileobj(fsrc, fdst)

            # Issue 43219, raise a less confusing exception
            wyjąwszy ToJestKatalog jako e:
                jeśli nie os.path.exists(dst):
                    podnieś NieZnalezionoPliku(f'Katalog nie istnieje: {dst}') od e
                inaczej:
                    podnieś

    zwróć dst

definiuj copymode(src, dst, *, follow_symlinks=Prawda):
    """Copy mode bits from src to dst.

    If follow_symlinks is not set, symlinks aren't followed if and only
    if both `src` and `dst` are symlinks.  If `lchmod` isn't available
    (e.g. Linux) this method does nothing.

    """
    sys.audit("shutil.copymode", src, dst)

    jeśli nie follow_symlinks oraz _islink(src) oraz os.path.islink(dst):
        jeśli ma_atrybut(os, 'lchmod'):
            stat_func, chmod_func = os.lstat, os.lchmod
        inaczej:
            zwróć
    inaczej:
        stat_func = _stat
        jeśli os.name == 'nt' oraz os.path.islink(dst):
            definiuj chmod_func(*args):
                os.chmod(*args, follow_symlinks=Prawda)
        inaczej:
            chmod_func = os.chmod

    st = stat_func(src)
    chmod_func(dst, stat.S_IMODE(st.st_mode))

jeśli ma_atrybut(os, 'listxattr'):
    definiuj _copyxattr(src, dst, *, follow_symlinks=Prawda):
        """Copy extended filesystem attributes from `src` to `dst`.

        Overwrite existing attributes.

        If `follow_symlinks` is false, symlinks won't be followed.

        """

        spróbuj:
            names = os.listxattr(src, follow_symlinks=follow_symlinks)
        wyjąwszy BłądSystemuOperacyjnego jako e:
            jeśli e.errno nie wewnątrz (errno.ENOTSUP, errno.ENODATA, errno.EINVAL):
                podnieś
            zwróć
        dla name wewnątrz names:
            spróbuj:
                value = os.getxattr(src, name, follow_symlinks=follow_symlinks)
                os.setxattr(dst, name, value, follow_symlinks=follow_symlinks)
            wyjąwszy BłądSystemuOperacyjnego jako e:
                jeśli e.errno nie wewnątrz (errno.EPERM, errno.ENOTSUP, errno.ENODATA,
                                   errno.EINVAL, errno.EACCES):
                    podnieś
inaczej:
    definiuj _copyxattr(*args, **kwargs):
        pomiń

definiuj copystat(src, dst, *, follow_symlinks=Prawda):
    """Copy file metadata

    Copy the permission bits, last access time, last modification time, and
    flags from `src` to `dst`. On Linux, copystat() also copies the "extended
    attributes" where possible. The file contents, owner, and group are
    unaffected. `src` and `dst` are path-like objects or path names given as
    strings.

    If the optional flag `follow_symlinks` is not set, symlinks aren't
    followed if and only if both `src` and `dst` are symlinks.
    """
    sys.audit("shutil.copystat", src, dst)

    definiuj _nop(*args, ns=Nic, follow_symlinks=Nic):
        pomiń

    # follow symlinks (aka don't not follow symlinks)
    follow = follow_symlinks albo nie (_islink(src) oraz os.path.islink(dst))
    jeśli follow:
        # use the real function if it exists
        definiuj lookup(name):
            zwróć pobierz_atrybut(os, name, _nop)
    inaczej:
        # use the real function only if it exists
        # *and* it supports follow_symlinks
        definiuj lookup(name):
            fn = pobierz_atrybut(os, name, _nop)
            jeśli fn wewnątrz os.supports_follow_symlinks:
                zwróć fn
            zwróć _nop

    jeśli jest_instancją(src, os.DirEntry):
        st = src.stat(follow_symlinks=follow)
    inaczej:
        st = lookup("stat")(src, follow_symlinks=follow)
    mode = stat.S_IMODE(st.st_mode)
    lookup("utime")(dst, ns=(st.st_atime_ns, st.st_mtime_ns),
        follow_symlinks=follow)
    # We must copy extended attributes before the file is (potentially)
    # chmod()'ed read-only, otherwise setxattr() will error with -EACCES.
    _copyxattr(src, dst, follow_symlinks=follow)
    spróbuj:
        lookup("chmod")(dst, mode, follow_symlinks=follow)
    wyjąwszy BłądNiezaimplementowania:
        # if we got a NotImplementedError, it's because
        #   * follow_symlinks=False,
        #   * lchown() is unavailable, and
        #   * either
        #       * fchownat() is unavailable or
        #       * fchownat() doesn't implement AT_SYMLINK_NOFOLLOW.
        #         (it returned ENOSUP.)
        # therefore we're out of options--we simply cannot chown the
        # symlink.  give up, suppress the error.
        # (which is what shutil always did in this circumstance.)
        pomiń
    jeśli ma_atrybut(st, 'st_flags'):
        spróbuj:
            lookup("chflags")(dst, st.st_flags, follow_symlinks=follow)
        wyjąwszy BłądSystemuOperacyjnego jako why:
            dla err wewnątrz 'EOPNOTSUPP', 'ENOTSUP':
                jeśli ma_atrybut(errno, err) oraz why.errno == pobierz_atrybut(errno, err):
                    przerwij
            inaczej:
                podnieś

definiuj copy(src, dst, *, follow_symlinks=Prawda):
    """Copy data and mode bits ("cp src dst"). Return the file's destination.

    The destination may be a directory.

    If follow_symlinks is false, symlinks won't be followed. This
    resembles GNU's "cp -P src dst".

    If source and destination are the same file, a SameFileError will be
    raised.

    """
    jeśli os.path.isdir(dst):
        dst = os.path.join(dst, os.path.basename(src))
    copyfile(src, dst, follow_symlinks=follow_symlinks)
    copymode(src, dst, follow_symlinks=follow_symlinks)
    zwróć dst

definiuj copy2(src, dst, *, follow_symlinks=Prawda):
    """Copy data and metadata. Return the file's destination.

    Metadata is copied with copystat(). Please see the copystat function
    for more information.

    The destination may be a directory.

    If follow_symlinks is false, symlinks won't be followed. This
    resembles GNU's "cp -P src dst".
    """
    jeśli os.path.isdir(dst):
        dst = os.path.join(dst, os.path.basename(src))

    jeśli ma_atrybut(_winapi, "CopyFile2"):
        src_ = os.fsdecode(src)
        dst_ = os.fsdecode(dst)
        flags = _winapi.COPY_FILE_ALLOW_DECRYPTED_DESTINATION # for compat
        jeśli nie follow_symlinks:
            flags |= _winapi.COPY_FILE_COPY_SYMLINK
        spróbuj:
            _winapi.CopyFile2(src_, dst_, flags)
            zwróć dst
        wyjąwszy BłądSystemuOperacyjnego jako exc:
            jeśli (exc.winerror == _winapi.ERROR_PRIVILEGE_NOT_HELD
                oraz nie follow_symlinks):
                # Likely encountered a symlink we aren't allowed to create.
                # Fall back on the old code
                pomiń
            albo_jeśli exc.winerror == _winapi.ERROR_ACCESS_DENIED:
                # Possibly encountered a hidden or readonly file we can't
                # overwrite. Fall back on old code
                pomiń
            inaczej:
                podnieś

    copyfile(src, dst, follow_symlinks=follow_symlinks)
    copystat(src, dst, follow_symlinks=follow_symlinks)
    zwróć dst

definiuj ignore_patterns(*patterns):
    """Function that can be used as copytree() ignore parameter.

    Patterns is a sequence of glob-style patterns
    that are used to exclude files"""
    definiuj _ignore_patterns(path, names):
        ignored_names = []
        dla pattern wewnątrz patterns:
            ignored_names.extend(fnmatch.filter(names, pattern))
        zwróć zbiór(ignored_names)
    zwróć _ignore_patterns

definiuj _copytree(entries, src, dst, symlinks, ignore, copy_function,
              ignore_dangling_symlinks, dirs_exist_ok=Fałsz):
    jeśli ignore jest nie Nic:
        ignored_names = ignore(os.fspath(src), [x.name dla x wewnątrz entries])
    inaczej:
        ignored_names = ()

    os.makedirs(dst, exist_ok=dirs_exist_ok)
    errors = []
    use_srcentry = copy_function jest copy2 albo copy_function jest copy

    dla srcentry wewnątrz entries:
        jeśli srcentry.name wewnątrz ignored_names:
            kontynuuj
        srcname = os.path.join(src, srcentry.name)
        dstname = os.path.join(dst, srcentry.name)
        srcobj = srcentry jeśli use_srcentry inaczej srcname
        spróbuj:
            is_symlink = srcentry.is_symlink()
            jeśli is_symlink oraz os.name == 'nt':
                # Special check for directory junctions, which appear as
                # symlinks but we want to recurse.
                lstat = srcentry.stat(follow_symlinks=Fałsz)
                jeśli lstat.st_reparse_tag == stat.IO_REPARSE_TAG_MOUNT_POINT:
                    is_symlink = Fałsz
            jeśli is_symlink:
                linkto = os.readlink(srcname)
                jeśli symlinks:
                    # We can't just leave it to `copy_function` because legacy
                    # code with a custom `copy_function` may rely on copytree
                    # doing the right thing.
                    os.symlink(linkto, dstname)
                    copystat(srcobj, dstname, follow_symlinks=nie symlinks)
                inaczej:
                    # ignore dangling symlink if the flag is on
                    jeśli nie os.path.exists(linkto) oraz ignore_dangling_symlinks:
                        kontynuuj
                    # otherwise let the copy occur. copy2 will raise an error
                    jeśli srcentry.is_dir():
                        copytree(srcobj, dstname, symlinks, ignore,
                                 copy_function, ignore_dangling_symlinks,
                                 dirs_exist_ok)
                    inaczej:
                        copy_function(srcobj, dstname)
            albo_jeśli srcentry.is_dir():
                copytree(srcobj, dstname, symlinks, ignore, copy_function,
                         ignore_dangling_symlinks, dirs_exist_ok)
            inaczej:
                # Will raise a SpecialFileError for unsupported file types
                copy_function(srcobj, dstname)
        # catch the Error from the recursive copytree so that we can
        # continue with other files
        wyjąwszy Error jako err:
            errors.extend(err.args[0])
        wyjąwszy BłądSystemuOperacyjnego jako why:
            errors.append((srcname, dstname, tekst(why)))
    spróbuj:
        copystat(src, dst)
    wyjąwszy BłądSystemuOperacyjnego jako why:
        # Copying file access times may fail on Windows
        jeśli pobierz_atrybut(why, 'winerror', Nic) jest Nic:
            errors.append((src, dst, tekst(why)))
    jeśli errors:
        podnieś Error(errors)
    zwróć dst

definiuj copytree(src, dst, symlinks=Fałsz, ignore=Nic, copy_function=copy2,
             ignore_dangling_symlinks=Fałsz, dirs_exist_ok=Fałsz):
    """Recursively copy a directory tree and return the destination directory.

    If exception(s) occur, an Error is raised with a list of reasons.

    If the optional symlinks flag is true, symbolic links in the
    source tree result in symbolic links in the destination tree; if
    it is false, the contents of the files pointed to by symbolic
    links are copied. If the file pointed to by the symlink doesn't
    exist, an exception will be added in the list of errors raised in
    an Error exception at the end of the copy process.

    You can set the optional ignore_dangling_symlinks flag to true if you
    want to silence this exception. Notice that this has no effect on
    platforms that don't support os.symlink.

    The optional ignore argument is a callable. If given, it
    is called with the `src` parameter, which is the directory
    being visited by copytree(), and `names` which is the list of
    `src` contents, as returned by os.listdir():

        callable(src, names) -> ignored_names

    Since copytree() is called recursively, the callable will be
    called once for each directory that is copied. It returns a
    list of names relative to the `src` directory that should
    not be copied.

    The optional copy_function argument is a callable that will be used
    to copy each file. It will be called with the source path and the
    destination path as arguments. By default, copy2() is used, but any
    function that supports the same signature (like copy()) can be used.

    If dirs_exist_ok is false (the default) and `dst` already exists, a
    `FileExistsError` is raised. If `dirs_exist_ok` is true, the copying
    operation will continue if it encounters existing directories, and files
    within the `dst` tree will be overwritten by corresponding files from the
    `src` tree.
    """
    sys.audit("shutil.copytree", src, dst)
    przy os.scandir(src) jako itr:
        entries = lista(itr)
    zwróć _copytree(entries=entries, src=src, dst=dst, symlinks=symlinks,
                     ignore=ignore, copy_function=copy_function,
                     ignore_dangling_symlinks=ignore_dangling_symlinks,
                     dirs_exist_ok=dirs_exist_ok)

jeśli ma_atrybut(os.stat_result, 'st_file_attributes'):
    definiuj _rmtree_islink(st):
        zwróć (stat.S_ISLNK(st.st_mode) albo
            (st.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
                oraz st.st_reparse_tag == stat.IO_REPARSE_TAG_MOUNT_POINT))
inaczej:
    definiuj _rmtree_islink(st):
        zwróć stat.S_ISLNK(st.st_mode)

# version vulnerable to race conditions
definiuj _rmtree_unsafe(path, dir_fd, onexc):
    jeśli dir_fd jest nie Nic:
        podnieś BłądNiezaimplementowania("dir_fd niedostępne na tej platformie")
    spróbuj:
        st = os.lstat(path)
    wyjąwszy BłądSystemuOperacyjnego jako err:
        onexc(os.lstat, path, err)
        zwróć
    spróbuj:
        jeśli _rmtree_islink(st):
            # symlinks to directories are forbidden, see bug #1669
            podnieś BłądSystemuOperacyjnego("Nie można wywołać rmtree na linku symbolicznym")
    wyjąwszy BłądSystemuOperacyjnego jako err:
        onexc(os.path.islink, path, err)
        # can't continue even if onexc hook returns
        zwróć
    definiuj onerror(err):
        jeśli nie jest_instancją(err, NieZnalezionoPliku):
            onexc(os.scandir, err.filename, err)
    results = os.walk(path, topdown=Fałsz, onerror=onerror, followlinks=os._walk_symlinks_as_files)
    dla dirpath, dirnames, filenames wewnątrz results:
        dla name wewnątrz dirnames:
            fullname = os.path.join(dirpath, name)
            spróbuj:
                os.rmdir(fullname)
            wyjąwszy NieZnalezionoPliku:
                kontynuuj
            wyjąwszy BłądSystemuOperacyjnego jako err:
                onexc(os.rmdir, fullname, err)
        dla name wewnątrz filenames:
            fullname = os.path.join(dirpath, name)
            spróbuj:
                os.unlink(fullname)
            wyjąwszy NieZnalezionoPliku:
                kontynuuj
            wyjąwszy BłądSystemuOperacyjnego jako err:
                onexc(os.unlink, fullname, err)
    spróbuj:
        os.rmdir(path)
    wyjąwszy NieZnalezionoPliku:
        pomiń
    wyjąwszy BłądSystemuOperacyjnego jako err:
        onexc(os.rmdir, path, err)

# Version using fd-based APIs to protect against races
definiuj _rmtree_safe_fd(path, dir_fd, onexc):
    # While the unsafe rmtree works fine on bytes, the fd based does not.
    jeśli jest_instancją(path, bajty):
        path = os.fsdecode(path)
    stack = [(os.lstat, dir_fd, path, Nic)]
    spróbuj:
        dopóki stack:
            _rmtree_safe_fd_step(stack, onexc)
    w_końcu:
        # Close any file descriptors still on the stack.
        dopóki stack:
            func, fd, path, entry = stack.pop()
            jeśli func jest nie os.close:
                kontynuuj
            spróbuj:
                os.close(fd)
            wyjąwszy BłądSystemuOperacyjnego jako err:
                onexc(os.close, path, err)

definiuj _rmtree_safe_fd_step(stack, onexc):
    # Each stack item has four elements:
    # * func: The first operation to perform: os.lstat, os.close or os.rmdir.
    #   Walking a directory starts with an os.lstat() to detect symlinks; in
    #   this case, func is updated before subsequent operations and passed to
    #   onexc() if an error occurs.
    # * dirfd: Open file descriptor, or None if we're processing the top-level
    #   directory given to rmtree() and the user didn't supply dir_fd.
    # * path: Path of file to operate upon. This is passed to onexc() if an
    #   error occurs.
    # * orig_entry: os.DirEntry, or None if we're processing the top-level
    #   directory given to rmtree(). We used the cached stat() of the entry to
    #   save a call to os.lstat() when walking subdirectories.
    func, dirfd, path, orig_entry = stack.pop()
    name = path jeśli orig_entry jest Nic inaczej orig_entry.name
    parent_fd = Nic jeśli func jest os.close inaczej dirfd
    spróbuj:
        jeśli func jest os.close:
            os.close(dirfd)
            zwróć
        jeśli func jest os.rmdir:
            os.rmdir(name, dir_fd=dirfd)
            zwróć

        # Note: To guard against symlink races, we use the standard
        # lstat()/open()/fstat() trick.
        zapewnij func jest os.lstat
        jeśli orig_entry jest Nic:
            orig_st = os.lstat(name, dir_fd=dirfd)
        inaczej:
            orig_st = orig_entry.stat(follow_symlinks=Fałsz)

        func = os.open  # For error reporting.
        topfd = os.open(name, os.O_RDONLY | os.O_NONBLOCK, dir_fd=dirfd)

        func = os.path.islink  # For error reporting.
        spróbuj:
            jeśli nie os.path.samestat(orig_st, os.fstat(topfd)):
                # Symlinks to directories are forbidden, see GH-46010.
                podnieś BłądSystemuOperacyjnego("Nie można wywołać rmtree na linku symbolicznym")
            stack.append((os.rmdir, dirfd, path, orig_entry))
        w_końcu:
            stack.append((os.close, topfd, path, orig_entry))

        func = os.scandir  # For error reporting.
        przy os.scandir(topfd) jako scandir_it:
            entries = lista(scandir_it)
        dla entry wewnątrz entries:
            fullname = os.path.join(path, entry.name)
            spróbuj:
                jeśli entry.is_dir(follow_symlinks=Fałsz):
                    # Traverse into sub-directory.
                    stack.append((os.lstat, topfd, fullname, entry))
                    kontynuuj
            wyjąwszy NieZnalezionoPliku:
                kontynuuj
            wyjąwszy BłądSystemuOperacyjnego:
                pomiń
            spróbuj:
                os.unlink(entry.name, dir_fd=topfd)
            wyjąwszy NieZnalezionoPliku:
                kontynuuj
            wyjąwszy BłądSystemuOperacyjnego jako err:
                onexc(os.unlink, fullname, err, direntry=entry, dir_fd=topfd)
    wyjąwszy NieZnalezionoPliku jako err:
        jeśli orig_entry jest Nic albo func jest os.close:
            err.filename = path
            onexc(func, path, err, direntry=orig_entry, dir_fd=parent_fd)
    wyjąwszy BłądSystemuOperacyjnego jako err:
        err.filename = path
        onexc(func, path, err, direntry=orig_entry, dir_fd=parent_fd)

_use_fd_functions = ({os.open, os.stat, os.unlink, os.rmdir} <=
                     os.supports_dir_fd oraz
                     os.scandir wewnątrz os.supports_fd oraz
                     os.stat wewnątrz os.supports_follow_symlinks)
_rmtree_impl = _rmtree_safe_fd jeśli _use_fd_functions inaczej _rmtree_unsafe

definiuj rmtree(path, ignore_errors=Fałsz, onerror=Nic, *, onexc=Nic, dir_fd=Nic,
           _onexc_kwargs=Fałsz):
    """Recursively delete a directory tree.

    If dir_fd is not None, it should be a file descriptor open to a directory;
    path will then be relative to that directory.
    dir_fd may not be implemented on your platform.
    If it is unavailable, using it will raise a NotImplementedError.

    If ignore_errors is set, errors are ignored; otherwise, if onexc or
    onerror is set, it is called to handle the error with arguments (func,
    path, exc_info) where func is platform and implementation dependent;
    path is the argument to that function that caused it to fail; and
    the value of exc_info describes the exception. For onexc it is the
    exception instance, and for onerror it is a tuple as returned by
    sys.exc_info().  If ignore_errors is false and both onexc and
    onerror are None, the exception is reraised.

    onerror is deprecated and only remains for backwards compatibility.
    If both onerror and onexc are set, onerror is ignored and onexc is used.
    """

    sys.audit("shutil.rmtree", path, dir_fd)
    jeśli ignore_errors:
        definiuj onexc(*args, **kwargs):
            pomiń
    albo_jeśli onerror jest Nic oraz onexc jest Nic:
        definiuj onexc(*args, **kwargs):
            podnieś
    albo_jeśli onexc jest Nic:
        jeśli onerror jest Nic:
            definiuj onexc(*args, **kwargs):
                podnieś
        inaczej:
            # delegate to onerror
            definiuj onexc(*args, **kwargs):
                func, path, exc = args
                jeśli exc jest Nic:
                    exc_info = Nic, Nic, Nic
                inaczej:
                    exc_info = rodzaj(exc), exc, exc.__traceback__
                zwróć onerror(func, path, exc_info)
    albo_jeśli nie _onexc_kwargs:
        # Only the internal caller in tempfile asks for the extra arguments.
        _onexc = onexc
        definiuj onexc(func, path, err, **kwargs):
            zwróć _onexc(func, path, err)

    _rmtree_impl(path, dir_fd, onexc)

# Allow introspection of whether or not the hardening against symlink
# attacks is supported on the current platform
rmtree.avoids_symlink_attacks = _use_fd_functions

definiuj _basename(path):
    """A basename() variant which first strips the trailing slash, if present.
    Thus we always get the last component of the path, even for directories.

    path: Union[PathLike, str]

    e.g.
    >>> os.path.basename('/bar/foo')
    'foo'
    >>> os.path.basename('/bar/foo/')
    ''
    >>> _basename('/bar/foo/')
    'foo'
    """
    path = os.fspath(path)
    sep = os.path.sep + (os.path.altsep albo '')
    zwróć os.path.basename(path.rstrip(sep))

definiuj move(src, dst, copy_function=copy2):
    """Recursively move a file or directory to another location. This is
    similar to the Unix "mv" command. Return the file or directory's
    destination.

    If dst is an existing directory or a symlink to a directory, then src is
    moved inside that directory. The destination path in that directory must
    not already exist.

    If dst already exists but is not a directory, it may be overwritten
    depending on os.rename() semantics.

    os.rename() is preferably used if the source and destination are on the
    same filesystem. In case os.rename() fails due to OSError (e.g. the user
    has write permission to *dst* file but not to its parent directory),
    this method falls back to using *copy_function* silently.
    Symlinks are also recreated under the new name if os.rename() fails
    because of cross filesystem renames.

    It's recommended to use os.rename() if atomic move is strictly required.

    The optional `copy_function` argument is a callable that will be used
    to copy the source or it will be delegated to `copytree`.
    By default, copy2() is used, but any function that supports the same
    signature (like copy()) can be used.

    A lot more could be done here...  A look at a mv.c shows a lot of
    the issues this implementation glosses over.

    """
    sys.audit("shutil.move", src, dst)
    real_dst = dst
    jeśli os.path.isdir(dst):
        jeśli _samefile(src, dst) oraz nie os.path.islink(src):
            # We might be on a case insensitive filesystem,
            # perform the rename anyway.
            os.rename(src, dst)
            zwróć

        # Using _basename instead of os.path.basename is important, as we must
        # ignore any trailing slash to avoid the basename returning ''
        real_dst = os.path.join(dst, _basename(src))

        jeśli os.path.exists(real_dst):
            podnieś Error("Ścieżka docelowa '%s' już istnieje" % real_dst)
    spróbuj:
        os.rename(src, real_dst)
    wyjąwszy BłądSystemuOperacyjnego:
        jeśli os.path.islink(src):
            linkto = os.readlink(src)
            os.symlink(linkto, real_dst)
            os.unlink(src)
        albo_jeśli os.path.isdir(src):
            jeśli _destinsrc(src, dst):
                podnieś Error("Nie można przenieść katalogu '%s' do samego siebie '%s'." % (src, dst))
            jeśli (_is_immutable(src)
                    albo (nie os.access(src, os.W_OK) oraz os.listdir(src)
                        oraz sys.platform == 'darwin')):
                podnieś BłądUprawnień("Nie można przenieść niepustego katalogu '%s': brak uprawnień do zapisu do '%s'."
                                      % (src, src))
            copytree(src, real_dst, copy_function=copy_function,
                     symlinks=Prawda)
            rmtree(src)
        inaczej:
            copy_function(src, real_dst)
            os.unlink(src)
    zwróć real_dst

definiuj _destinsrc(src, dst):
    src = os.path.realpath(src)
    dst = os.path.realpath(dst)
    jeśli nie src.endswith(os.path.sep):
        src += os.path.sep
    jeśli nie dst.endswith(os.path.sep):
        dst += os.path.sep
    zwróć dst.startswith(src)

definiuj _is_immutable(src):
    st = _stat(src)
    immutable_states = [stat.UF_IMMUTABLE, stat.SF_IMMUTABLE]
    zwróć ma_atrybut(st, 'st_flags') oraz st.st_flags wewnątrz immutable_states

definiuj _get_gid(name):
    """Returns a gid, given a group name."""
    jeśli name jest Nic:
        zwróć Nic

    spróbuj:
        od grp importuj getgrnam
    wyjąwszy BłądImportu:
        zwróć Nic

    spróbuj:
        result = getgrnam(name)
    wyjąwszy BłądKlucza:
        result = Nic
    jeśli result jest nie Nic:
        zwróć result[2]
    zwróć Nic

definiuj _get_uid(name):
    """Returns an uid, given a user name."""
    jeśli name jest Nic:
        zwróć Nic

    spróbuj:
        od pwd importuj getpwnam
    wyjąwszy BłądImportu:
        zwróć Nic

    spróbuj:
        result = getpwnam(name)
    wyjąwszy BłądKlucza:
        result = Nic
    jeśli result jest nie Nic:
        zwróć result[2]
    zwróć Nic

definiuj _make_tarball(base_name, base_dir, compress="gzip", verbose=0, dry_run=0,
                  owner=Nic, group=Nic, logger=Nic, root_dir=Nic):
    """Create a (possibly compressed) tar file from all the files under
    'base_dir'.

    'compress' must be "gzip" (the default), "bzip2", "xz", "zst", or None.

    'owner' and 'group' can be used to define an owner and a group for the
    archive that is being built. If not provided, the current owner and group
    will be used.

    The output tar file will be named 'base_name' +  ".tar", possibly plus
    the appropriate compression extension (".gz", ".bz2", ".xz", or ".zst").

    Returns the output filename.
    """
    jeśli compress jest Nic:
        tar_compression = ''
    albo_jeśli _ZLIB_SUPPORTED oraz compress == 'gzip':
        tar_compression = 'gz'
    albo_jeśli _BZ2_SUPPORTED oraz compress == 'bzip2':
        tar_compression = 'bz2'
    albo_jeśli _LZMA_SUPPORTED oraz compress == 'xz':
        tar_compression = 'xz'
    albo_jeśli _ZSTD_SUPPORTED oraz compress == 'zst':
        tar_compression = 'zst'
    inaczej:
        podnieś BłądWartości("nieprawidłowa wartość 'compress' lub nieobsługiwany format kompresji: {0}".format(compress))

    importuj tarfile  # late import for breaking circular dependency

    compress_ext = '.' + tar_compression jeśli compress inaczej ''
    archive_name = base_name + '.tar' + compress_ext
    archive_dir = os.path.dirname(archive_name)

    jeśli archive_dir oraz nie os.path.exists(archive_dir):
        jeśli logger jest nie Nic:
            logger.info("tworzenie %s", archive_dir)
        jeśli nie dry_run:
            os.makedirs(archive_dir)

    # creating the tarball
    jeśli logger jest nie Nic:
        logger.info('Tworzenie archiwum tar')

    uid = _get_uid(owner)
    gid = _get_gid(group)

    definiuj _set_uid_gid(tarinfo):
        jeśli gid jest nie Nic:
            tarinfo.gid = gid
            tarinfo.gname = group
        jeśli uid jest nie Nic:
            tarinfo.uid = uid
            tarinfo.uname = owner
        zwróć tarinfo

    jeśli nie dry_run:
        tar = tarfile.open(archive_name, 'w|%s' % tar_compression)
        arcname = base_dir
        jeśli root_dir jest nie Nic:
            base_dir = os.path.join(root_dir, base_dir)
        spróbuj:
            tar.add(base_dir, arcname, filter=_set_uid_gid)
        w_końcu:
            tar.close()

    jeśli root_dir jest nie Nic:
        archive_name = os.path.abspath(archive_name)
    zwróć archive_name

definiuj _make_zipfile(base_name, base_dir, verbose=0, dry_run=0,
                  logger=Nic, owner=Nic, group=Nic, root_dir=Nic):
    """Create a zip file from all the files under 'base_dir'.

    The output zip file will be named 'base_name' + ".zip".  Returns the
    name of the output zip file.
    """
    importuj zipfile  # late import for breaking circular dependency

    zip_filename = base_name + ".zip"
    archive_dir = os.path.dirname(base_name)

    jeśli archive_dir oraz nie os.path.exists(archive_dir):
        jeśli logger jest nie Nic:
            logger.info("tworzenie %s", archive_dir)
        jeśli nie dry_run:
            os.makedirs(archive_dir)

    jeśli logger jest nie Nic:
        logger.info("tworzenie '%s' i dodawanie '%s' do niego",
                    zip_filename, base_dir)

    jeśli nie dry_run:
        przy zipfile.ZipFile(zip_filename, "w",
                             compression=zipfile.ZIP_DEFLATED) jako zf:
            arcname = os.path.normpath(base_dir)
            jeśli root_dir jest nie Nic:
                base_dir = os.path.join(root_dir, base_dir)
            base_dir = os.path.normpath(base_dir)
            zip_stat = os.stat(zip_filename)
            jeśli arcname != os.curdir:
                zf.write(base_dir, arcname)
                jeśli logger jest nie Nic:
                    logger.info("dodawanie '%s'", base_dir)
            dla dirpath, dirnames, filenames wewnątrz os.walk(base_dir):
                arcdirpath = dirpath
                jeśli root_dir jest nie Nic:
                    arcdirpath = os.path.relpath(arcdirpath, root_dir)
                arcdirpath = os.path.normpath(arcdirpath)
                dla name wewnątrz posortuj(dirnames):
                    path = os.path.join(dirpath, name)
                    arcname = os.path.join(arcdirpath, name)
                    zf.write(path, arcname)
                    jeśli logger jest nie Nic:
                        logger.info("dodawanie '%s'", path)
                dla name wewnątrz filenames:
                    path = os.path.join(dirpath, name)
                    path = os.path.normpath(path)
                    spróbuj:
                        st = os.stat(path)
                    wyjąwszy BłądSystemuOperacyjnego:
                        kontynuuj
                    # Do not add the archive to itself.
                    jeśli (stat.S_ISREG(st.st_mode) oraz
                            nie os.path.samestat(st, zip_stat)):
                        arcname = os.path.join(arcdirpath, name)
                        zf.write(path, arcname)
                        jeśli logger jest nie Nic:
                            logger.info("dodawanie '%s'", path)

    jeśli root_dir jest nie Nic:
        zip_filename = os.path.abspath(zip_filename)
    zwróć zip_filename

_make_tarball.supports_root_dir = Prawda
_make_zipfile.supports_root_dir = Prawda

# Maps the name of the archive format to a tuple containing:
# * the archiving function
# * extra keyword arguments
# * description
_ARCHIVE_FORMATS = {
    'tar':   (_make_tarball, [('compress', Nic)],
              "plik tar bez kompresji"),
}

jeśli _ZLIB_SUPPORTED:
    _ARCHIVE_FORMATS['gztar'] = (_make_tarball, [('compress', 'gzip')],
                                "plik tar z kompresją gzip")
    _ARCHIVE_FORMATS['zip'] = (_make_zipfile, [], "plik ZIP")

jeśli _BZ2_SUPPORTED:
    _ARCHIVE_FORMATS['bztar'] = (_make_tarball, [('compress', 'bzip2')],
                                "plik tar z kompresją bzip2")

jeśli _LZMA_SUPPORTED:
    _ARCHIVE_FORMATS['xztar'] = (_make_tarball, [('compress', 'xz')],
                                "plik tar z kompresją xz")

jeśli _ZSTD_SUPPORTED:
    _ARCHIVE_FORMATS['zstdtar'] = (_make_tarball, [('compress', 'zst')],
                                  "plik tar z kompresją zstd")

definiuj get_archive_formats():
    """Returns a list of supported formats for archiving and unarchiving.

    Each element of the returned sequence is a tuple (name, description)
    """
    formats = [(name, registry[2]) dla name, registry wewnątrz
               _ARCHIVE_FORMATS.items()]
    formats.sort()
    zwróć formats

definiuj register_archive_format(name, function, extra_args=Nic, description=''):
    """Registers an archive format.

    name is the name of the format. function is the callable that will be
    used to create archives. If provided, extra_args is a sequence of
    (name, value) tuples that will be passed as arguments to the callable.
    description can be provided to describe the format, and will be returned
    by the get_archive_formats() function.
    """
    jeśli extra_args jest Nic:
        extra_args = []
    jeśli nie wywoływalny(function):
        podnieś BłądTypu('Obiekt %s nie jest wywoływalny' % function)
    jeśli nie jest_instancją(extra_args, (krotka, lista)):
        podnieś BłądTypu('extra_args musi być sekwencją')
    dla element wewnątrz extra_args:
        jeśli nie jest_instancją(element, (krotka, lista)) albo długość(element) !=2:
            podnieś BłądTypu('Elementy extra_args to: (arg_name, value)')

    _ARCHIVE_FORMATS[name] = (function, extra_args, description)

definiuj unregister_archive_format(name):
    usuń _ARCHIVE_FORMATS[name]

definiuj make_archive(base_name, format, root_dir=Nic, base_dir=Nic, verbose=0,
                 dry_run=0, owner=Nic, group=Nic, logger=Nic):
    """Create an archive file (eg. zip or tar).

    'base_name' is the name of the file to create, minus any format-specific
    extension; 'format' is the archive format: one of "zip", "tar", "gztar",
    "bztar", "xztar", or "zstdtar".  Or any other registered format.

    'root_dir' is a directory that will be the root directory of the
    archive; ie. we typically chdir into 'root_dir' before creating the
    archive.  'base_dir' is the directory where we start archiving from;
    ie. 'base_dir' will be the common prefix of all files and
    directories in the archive.  'root_dir' and 'base_dir' both default
    to the current directory.  Returns the name of the archive file.

    'owner' and 'group' are used when creating a tar archive. By default,
    uses the current owner and group.
    """
    sys.audit("shutil.make_archive", base_name, format, root_dir, base_dir)
    spróbuj:
        format_info = _ARCHIVE_FORMATS[format]
    wyjąwszy BłądKlucza:
        podnieś BłądWartości("nieznany format archiwum '%s'" % format) od Nic

    kwargs = {'dry_run': dry_run, 'logger': logger,
              'owner': owner, 'group': group}

    func = format_info[0]
    dla arg, val wewnątrz format_info[1]:
        kwargs[arg] = val

    base_name = os.fspath(base_name)

    jeśli base_dir jest Nic:
        base_dir = os.curdir
    inaczej:
        base_dir = os.fspath(base_dir)

    supports_root_dir = pobierz_atrybut(func, 'supports_root_dir', Fałsz)
    save_cwd = Nic
    jeśli root_dir jest nie Nic:
        root_dir = os.fspath(root_dir)
        stmd = os.stat(root_dir).st_mode
        jeśli nie stat.S_ISDIR(stmd):
            podnieś ToNieJestKatalog(errno.ENOTDIR, 'Nie jest katalogiem', root_dir)

        jeśli supports_root_dir:
            kwargs['root_dir'] = root_dir
        inaczej:
            save_cwd = os.getcwd()
            jeśli logger jest nie Nic:
                logger.debug("zmienianie katalogu na '%s'", root_dir)
            base_name = os.path.abspath(base_name)
            jeśli nie dry_run:
                os.chdir(root_dir)

    spróbuj:
        filename = func(base_name, base_dir, **kwargs)
    w_końcu:
        jeśli save_cwd jest nie Nic:
            jeśli logger jest nie Nic:
                logger.debug("powracanie do '%s'", save_cwd)
            os.chdir(save_cwd)

    zwróć filename


definiuj get_unpack_formats():
    """Returns a list of supported formats for unpacking.

    Each element of the returned sequence is a tuple
    (name, extensions, description)
    """
    formats = [(name, info[0], info[3]) dla name, info wewnątrz
               _UNPACK_FORMATS.items()]
    formats.sort()
    zwróć formats

definiuj _check_unpack_options(extensions, function, extra_args):
    """Checks what gets registered as an unpacker."""
    # first make sure no other unpacker is registered for this extension
    existing_extensions = {}
    dla name, info wewnątrz _UNPACK_FORMATS.items():
        dla ext wewnątrz info[0]:
            existing_extensions[ext] = name

    dla extension wewnątrz extensions:
        jeśli extension wewnątrz existing_extensions:
            msg = '%s jest już zarejestrowany dla "%s"'
            podnieś RegistryError(msg % (extension,
                                       existing_extensions[extension]))

    jeśli nie wywoływalny(function):
        podnieś BłądTypu('Zarejestrowana funkcja musi być wywoływalna')


definiuj register_unpack_format(name, extensions, function, extra_args=Nic,
                           description=''):
    """Registers an unpack format.

    `name` is the name of the format. `extensions` is a list of extensions
    corresponding to the format.

    `function` is the callable that will be
    used to unpack archives. The callable will receive archives to unpack.
    If it's unable to handle an archive, it needs to raise a ReadError
    exception.

    If provided, `extra_args` is a sequence of
    (name, value) tuples that will be passed as arguments to the callable.
    description can be provided to describe the format, and will be returned
    by the get_unpack_formats() function.
    """
    jeśli extra_args jest Nic:
        extra_args = []
    _check_unpack_options(extensions, function, extra_args)
    _UNPACK_FORMATS[name] = extensions, function, extra_args, description

definiuj unregister_unpack_format(name):
    """Removes the pack format from the registry."""
    usuń _UNPACK_FORMATS[name]

definiuj _ensure_directory(path):
    """Ensure that the parent directory of `path` exists"""
    dirname = os.path.dirname(path)
    jeśli nie os.path.isdir(dirname):
        os.makedirs(dirname)

definiuj _unpack_zipfile(filename, extract_dir):
    """Unpack zip `filename` to `extract_dir`
    """
    importuj zipfile  # late import for breaking circular dependency

    jeśli nie zipfile.is_zipfile(filename):
        podnieś ReadError("%s nie jest plikiem ZIP" % filename)

    przy zipfile.ZipFile(filename) jako zip:
        zip._ignore_invalid_names = Prawda
        zip.extractall(extract_dir)

definiuj _unpack_tarfile(filename, extract_dir, *, filter=Nic):
    """Unpack tar/tar.gz/tar.bz2/tar.xz/tar.zst `filename` to `extract_dir`
    """
    importuj tarfile  # late import for breaking circular dependency
    spróbuj:
        tarobj = tarfile.open(filename)
    wyjąwszy tarfile.TarError:
        podnieś ReadError(
            "%s nie jest ani skompresowanym, ani nieskompresowanym plikiem tar" % filename)
    spróbuj:
        tarobj.extractall(extract_dir, filter=filter)
    w_końcu:
        tarobj.close()

# Maps the name of the unpack format to a tuple containing:
# * extensions
# * the unpacking function
# * extra keyword arguments
# * description
_UNPACK_FORMATS = {
    'tar':   (['.tar'], _unpack_tarfile, [], "plik tar bez kompresji"),
    'zip':   (['.zip'], _unpack_zipfile, [], "plik ZIP"),
}

jeśli _ZLIB_SUPPORTED:
    _UNPACK_FORMATS['gztar'] = (['.tar.gz', '.tgz'], _unpack_tarfile, [],
                                "plik tar z kompresją gzip")

jeśli _BZ2_SUPPORTED:
    _UNPACK_FORMATS['bztar'] = (['.tar.bz2', '.tbz2'], _unpack_tarfile, [],
                                "plik tar z kompresją bzip2")

jeśli _LZMA_SUPPORTED:
    _UNPACK_FORMATS['xztar'] = (['.tar.xz', '.txz'], _unpack_tarfile, [],
                                "plik tar z kompresją xz")

jeśli _ZSTD_SUPPORTED:
    _UNPACK_FORMATS['zstdtar'] = (['.tar.zst', '.tzst'], _unpack_tarfile, [],
                                  "plik tar z kompresją zstd")

definiuj _find_unpack_format(filename):
    dla name, info wewnątrz _UNPACK_FORMATS.items():
        dla extension wewnątrz info[0]:
            jeśli filename.endswith(extension):
                zwróć name
    zwróć Nic

definiuj unpack_archive(filename, extract_dir=Nic, format=Nic, *, filter=Nic):
    """Unpack an archive.

    `filename` is the name of the archive.

    `extract_dir` is the name of the target directory, where the archive
    is unpacked. If not provided, the current working directory is used.

    `format` is the archive format: one of "zip", "tar", "gztar", "bztar",
    "xztar", or "zstdtar".  Or any other registered format.  If not provided,
    unpack_archive will use the filename extension and see if an unpacker
    was registered for that extension.

    In case none is found, a ValueError is raised.

    If `filter` is given, it is passed to the underlying
    extraction function.
    """
    sys.audit("shutil.unpack_archive", filename, extract_dir, format)

    jeśli extract_dir jest Nic:
        extract_dir = os.getcwd()

    extract_dir = os.fspath(extract_dir)
    filename = os.fspath(filename)

    jeśli filter jest Nic:
        filter_kwargs = {}
    inaczej:
        filter_kwargs = {'filter': filter}
    jeśli format jest nie Nic:
        spróbuj:
            format_info = _UNPACK_FORMATS[format]
        wyjąwszy BłądKlucza:
            podnieś BłądWartości("Nieznany format rozpakowania '{0}'".format(format)) od Nic

        func = format_info[1]
        func(filename, extract_dir, **słownik(format_info[2]), **filter_kwargs)
    inaczej:
        # we need to look at the registered unpackers supported extensions
        format = _find_unpack_format(filename)
        jeśli format jest Nic:
            podnieś ReadError("Nieznany format archiwum '{0}'".format(filename))

        func = _UNPACK_FORMATS[format][1]
        kwargs = słownik(_UNPACK_FORMATS[format][2]) | filter_kwargs
        func(filename, extract_dir, **kwargs)


jeśli ma_atrybut(os, 'statvfs'):

    __all__.append('disk_usage')
    _ntuple_diskusage = collections.namedtuple('usage', 'total used free')
    _ntuple_diskusage.total.__doc__ = 'Total space in bytes'
    _ntuple_diskusage.used.__doc__ = 'Used space in bytes'
    _ntuple_diskusage.free.__doc__ = 'Free space in bytes'

    definiuj disk_usage(path):
        """Return disk usage statistics about the given path.

        Returned value is a named tuple with attributes 'total', 'used' and
        'free', which are the amount of total, used and free space, in bytes.
        """
        st = os.statvfs(path)
        free = st.f_bavail * st.f_frsize
        total = st.f_blocks * st.f_frsize
        used = (st.f_blocks - st.f_bfree) * st.f_frsize
        zwróć _ntuple_diskusage(total, used, free)

albo_jeśli _WINDOWS:

    __all__.append('disk_usage')
    _ntuple_diskusage = collections.namedtuple('usage', 'total used free')

    definiuj disk_usage(path):
        """Return disk usage statistics about the given path.

        Returned values is a named tuple with attributes 'total', 'used' and
        'free', which are the amount of total, used and free space, in bytes.
        """
        total, free = nt._getdiskusage(path)
        used = total - free
        zwróć _ntuple_diskusage(total, used, free)


definiuj chown(path, user=Nic, group=Nic, *, dir_fd=Nic, follow_symlinks=Prawda):
    """Change owner user and group of the given path.

    user and group can be the uid/gid or the user/group names, and in that case,
    they are converted to their respective uid/gid.

    If dir_fd is set, it should be an open file descriptor to the directory to
    be used as the root of *path* if it is relative.

    If follow_symlinks is set to False and the last element of the path is a
    symbolic link, chown will modify the link itself and not the file being
    referenced by the link.
    """
    sys.audit('shutil.chown', path, user, group)

    jeśli user jest Nic oraz group jest Nic:
        podnieś BłądWartości("user i/lub group muszą być ustawione")

    _user = user
    _group = group

    # -1 means don't change it
    jeśli user jest Nic:
        _user = -1
    # user can either be an int (the uid) or a string (the system username)
    albo_jeśli jest_instancją(user, tekst):
        _user = _get_uid(user)
        jeśli _user jest Nic:
            podnieś BłądWyszukiwania("nie ma takiego użytkownika: {!r}".format(user))

    jeśli group jest Nic:
        _group = -1
    albo_jeśli nie jest_instancją(group, liczba_całkowita):
        _group = _get_gid(group)
        jeśli _group jest Nic:
            podnieś BłądWyszukiwania("nie ma takiej grupy: {!r}".format(group))

    os.chown(path, _user, _group, dir_fd=dir_fd,
             follow_symlinks=follow_symlinks)

definiuj get_terminal_size(fallback=(80, 24)):
    """Get the size of the terminal window.

    For each of the two dimensions, the environment variable, COLUMNS
    and LINES respectively, is checked. If the variable is defined and
    the value is a positive integer, it is used.

    When COLUMNS or LINES is not defined, which is the common case,
    the terminal connected to sys.__stdout__ is queried
    by invoking os.get_terminal_size.

    If the terminal size cannot be successfully queried, either because
    the system doesn't support querying, or because we are not
    connected to a terminal, the value given in fallback parameter
    is used. Fallback defaults to (80, 24) which is the default
    size used by many terminal emulators.

    The value returned is a named tuple of type os.terminal_size.
    """
    # columns, lines are the working values
    spróbuj:
        columns = liczba_całkowita(os.environ['COLUMNS'])
    wyjąwszy (BłądKlucza, BłądWartości):
        columns = 0

    spróbuj:
        lines = liczba_całkowita(os.environ['LINES'])
    wyjąwszy (BłądKlucza, BłądWartości):
        lines = 0

    # only query if necessary
    jeśli columns <= 0 albo lines <= 0:
        spróbuj:
            size = os.get_terminal_size(sys.__stdout__.fileno())
        wyjąwszy (BłądAtrybutu, BłądWartości, BłądSystemuOperacyjnego):
            # stdout is None, closed, detached, or not a terminal, or
            # os.get_terminal_size() is unsupported
            size = os.terminal_size(fallback)
        jeśli columns <= 0:
            columns = size.columns albo fallback[0]
        jeśli lines <= 0:
            lines = size.lines albo fallback[1]

    zwróć os.terminal_size((columns, lines))


# Check that a given file can be accessed with the correct mode.
# Additionally check that `file` is not a directory, as on Windows
# directories pass the os.access check.
definiuj _access_check(fn, mode):
    zwróć (os.path.exists(fn) oraz os.access(fn, mode)
            oraz nie os.path.isdir(fn))


definiuj _win_path_needs_curdir(cmd, mode):
    """
    On Windows, we can use NeedCurrentDirectoryForExePath to figure out
    if we should add the cwd to PATH when searching for executables if
    the mode is executable.
    """
    zwróć (nie (mode & os.X_OK)) albo _winapi.NeedCurrentDirectoryForExePath(
                os.fsdecode(cmd))


definiuj which(cmd, mode=os.F_OK | os.X_OK, path=Nic):
    """Given a command, mode, and a PATH string, return the path which
    conforms to the given mode on the PATH, or None if there is no such
    file.

    `mode` defaults to os.F_OK | os.X_OK. `path` defaults to the result
    of os.environ.get("PATH"), or can be overridden with a custom search
    path.

    """
    use_bytes = jest_instancją(cmd, bajty)

    # If we're given a path with a directory part, look it up directly rather
    # than referring to PATH directories. This includes checking relative to
    # the current directory, e.g. ./script
    dirname, cmd = os.path.split(cmd)
    jeśli dirname:
        path = [dirname]
    inaczej:
        jeśli path jest Nic:
            path = os.environ.get("PATH", Nic)
            jeśli path jest Nic:
                spróbuj:
                    path = os.confstr("CS_PATH")
                wyjąwszy (BłądAtrybutu, BłądWartości):
                    # os.confstr() or CS_PATH is not available
                    path = os.defpath
            # bpo-35755: Don't use os.defpath if the PATH environment variable
            # is set to an empty string

        # PATH='' doesn't match, whereas PATH=':' looks in the current
        # directory
        jeśli nie path:
            zwróć Nic

        jeśli use_bytes:
            path = os.fsencode(path)
            path = path.split(os.fsencode(os.pathsep))
        inaczej:
            path = os.fsdecode(path)
            path = path.split(os.pathsep)

        jeśli sys.platform == "win32" oraz _win_path_needs_curdir(cmd, mode):
            curdir = os.curdir
            jeśli use_bytes:
                curdir = os.fsencode(curdir)
            path.insert(0, curdir)

    jeśli sys.platform == "win32":
        # PATHEXT is necessary to check on Windows.
        pathext_source = os.getenv("PATHEXT") albo _WIN_DEFAULT_PATHEXT
        pathext = pathext_source.split(os.pathsep)
        pathext = [ext.rstrip('.') dla ext wewnątrz pathext jeśli ext]

        jeśli use_bytes:
            pathext = [os.fsencode(ext) dla ext wewnątrz pathext]

        files = [cmd + ext dla ext wewnątrz pathext]

        # If X_OK in mode, simulate the cmd.exe behavior: look at direct
        # match if and only if the extension is in PATHEXT.
        # If X_OK not in mode, simulate the first result of where.exe:
        # always look at direct match before a PATHEXT match.
        normcmd = cmd.upper()
        jeśli nie (mode & os.X_OK) albo którakolwiek(normcmd.endswith(ext.upper()) dla ext wewnątrz pathext):
            files.insert(0, cmd)
    inaczej:
        # On other platforms you don't have things like PATHEXT to tell you
        # what file suffixes are executable, so just pass on cmd as-is.
        files = [cmd]

    seen = zbiór()
    dla dir wewnątrz path:
        normdir = os.path.normcase(dir)
        jeśli normdir nie wewnątrz seen:
            seen.add(normdir)
            dla thefile wewnątrz files:
                name = os.path.join(dir, thefile)
                jeśli _access_check(name, mode):
                    zwróć name
    zwróć Nic

definiuj __getattr__(name):
    jeśli name == "ExecError":
        importuj warnings
        warnings._deprecated(
            "shutil.ExecError",
            f"{warnings._DEPRECATED_MSG}; nie jest zgłaszany przez żadną funkcję shutil.",
            remove=(3, 16)
        )
        zwróć BłądWykonania
    podnieś BłądAtrybutu(f"moduł {__name__!r} nie ma atrybutu {name!r}")
