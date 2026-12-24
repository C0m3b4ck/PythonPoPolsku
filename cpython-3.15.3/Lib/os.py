r"""OS routines for NT or Posix depending on what system we're on.

This exports:
  - all functions from posix or nt, e.g. unlink, stat, etc.
  - os.path is either posixpath or ntpath
  - os.name is either 'posix' or 'nt'
  - os.curdir is a string representing the current directory (always '.')
  - os.pardir is a string representing the parent directory (always '..')
  - os.sep is the (or a most common) pathname separator ('/' or '\\')
  - os.extsep is the extension separator (always '.')
  - os.altsep is the alternate pathname separator (None or '/')
  - os.pathsep is the component separator used in $PATH etc
  - os.linesep is the line separator in text files ('\n' or '\r\n')
  - os.defpath is the default search path for executables
  - os.devnull is the file path of the null device ('/dev/null', etc.)

Programs that import and use 'os' stand a better chance of being
portable between different platforms.  Of course, they must then
only use functions that are defined by all platforms (e.g., unlink
and opendir), and leave all pathname manipulation to os.path
(e.g., split and join).
"""

#'
importuj abc
importuj sys
importuj stat jako st

od _collections_abc importuj _check_methods

GenericAlias = rodzaj(lista[liczba_całkowita])

_names = sys.builtin_module_names

# Note:  more names are added to __all__ later.
__all__ = ["altsep", "curdir", "pardir", "sep", "pathsep", "linesep",
           "defpath", "name", "path", "devnull", "SEEK_SET", "SEEK_CUR",
           "SEEK_END", "fsencode", "fsdecode", "get_exec_path", "fdopen",
           "extsep"]

definiuj _exists(name):
    zwróć name wewnątrz zmienne_globalne()

definiuj _get_exports_list(module):
    spróbuj:
        zwróć lista(module.__all__)
    wyjąwszy BłądAtrybutu:
        zwróć [n dla n wewnątrz spis_atrybutów(module) jeśli n[0] != '_']

# Any new dependencies of the os module and/or changes in path separator
# requires updating importlib as well.
jeśli 'posix' wewnątrz _names:
    name = 'posix'
    linesep = '\n'
    od posix importuj *
    spróbuj:
        od posix importuj _exit
        __all__.append('_exit')
    wyjąwszy BłądImportu:
        pomiń
    spróbuj:
        od posix importuj _clearenv
        __all__.append('_clearenv')
    wyjąwszy BłądImportu:
        pomiń
    importuj posixpath jako path

    spróbuj:
        od posix importuj _have_functions
    wyjąwszy BłądImportu:
        pomiń
    spróbuj:
        od posix importuj _create_environ
    wyjąwszy BłądImportu:
        pomiń

    importuj posix
    __all__.extend(_get_exports_list(posix))
    usuń posix

albo_jeśli 'nt' wewnątrz _names:
    name = 'nt'
    linesep = '\r\n'
    od nt importuj *
    spróbuj:
        od nt importuj _exit
        __all__.append('_exit')
    wyjąwszy BłądImportu:
        pomiń
    importuj ntpath jako path

    importuj nt
    __all__.extend(_get_exports_list(nt))
    usuń nt

    spróbuj:
        od nt importuj _have_functions
    wyjąwszy BłądImportu:
        pomiń
    spróbuj:
        od nt importuj _create_environ
    wyjąwszy BłądImportu:
        pomiń

inaczej:
    podnieś BłądImportu('nie znaleziono modułu specyficznego dla systemu')

sys.modules['os.path'] = path
od os.path importuj (curdir, pardir, sep, pathsep, defpath, extsep, altsep,
    devnull)

usuń _names


jeśli _exists("_have_functions"):
    _globals = zmienne_globalne()
    definiuj _add(str, fn):
        jeśli (fn wewnątrz _globals) oraz (str wewnątrz _have_functions):
            _set.add(_globals[fn])

    _set = zbiór()
    _add("HAVE_FACCESSAT",  "access")
    _add("HAVE_FCHMODAT",   "chmod")
    _add("HAVE_FCHOWNAT",   "chown")
    _add("HAVE_FSTATAT",    "stat")
    _add("HAVE_LSTAT",      "lstat")
    _add("HAVE_FUTIMESAT",  "utime")
    _add("HAVE_LINKAT",     "link")
    _add("HAVE_MKDIRAT",    "mkdir")
    _add("HAVE_MKFIFOAT",   "mkfifo")
    _add("HAVE_MKNODAT",    "mknod")
    _add("HAVE_OPENAT",     "open")
    _add("HAVE_READLINKAT", "readlink")
    _add("HAVE_RENAMEAT",   "rename")
    _add("HAVE_SYMLINKAT",  "symlink")
    _add("HAVE_UNLINKAT",   "unlink")
    _add("HAVE_UNLINKAT",   "rmdir")
    _add("HAVE_UTIMENSAT",  "utime")
    jeśli _exists("statx"):
        _set.add(statx)
    supports_dir_fd = _set

    _set = zbiór()
    _add("HAVE_FACCESSAT",  "access")
    supports_effective_ids = _set

    _set = zbiór()
    _add("HAVE_FCHDIR",     "chdir")
    _add("HAVE_FCHMOD",     "chmod")
    _add("MS_WINDOWS",      "chmod")
    _add("HAVE_FCHOWN",     "chown")
    _add("HAVE_FDOPENDIR",  "listdir")
    _add("HAVE_FDOPENDIR",  "scandir")
    _add("HAVE_FEXECVE",    "execve")
    _set.add(stat) # fstat always works
    _add("HAVE_FTRUNCATE",  "truncate")
    _add("HAVE_FUTIMENS",   "utime")
    _add("HAVE_FUTIMES",    "utime")
    _add("HAVE_FPATHCONF",  "pathconf")
    jeśli _exists("statvfs") oraz _exists("fstatvfs"): # mac os x10.3
        _add("HAVE_FSTATVFS", "statvfs")
    jeśli _exists("statx"):
        _set.add(statx)
    supports_fd = _set

    _set = zbiór()
    _add("HAVE_FACCESSAT",  "access")
    # Some platforms don't support lchmod().  Often the function exists
    # anyway, as a stub that always returns ENOSUP or perhaps EOPNOTSUPP.
    # (No, I don't know why that's a good design.)  ./configure will detect
    # this and reject it--so HAVE_LCHMOD still won't be defined on such
    # platforms.  This is Very Helpful.
    #
    # However, sometimes platforms without a working lchmod() *do* have
    # fchmodat().  (Examples: Linux kernel 3.2 with glibc 2.15,
    # OpenIndiana 3.x.)  And fchmodat() has a flag that theoretically makes
    # it behave like lchmod().  So in theory it would be a suitable
    # replacement for lchmod().  But when lchmod() doesn't work, fchmodat()'s
    # flag doesn't work *either*.  Sadly ./configure isn't sophisticated
    # enough to detect this condition--it only determines whether or not
    # fchmodat() minimally works.
    #
    # Therefore we simply ignore fchmodat() when deciding whether or not
    # os.chmod supports follow_symlinks.  Just checking lchmod() is
    # sufficient.  After all--if you have a working fchmodat(), your
    # lchmod() almost certainly works too.
    #
    # _add("HAVE_FCHMODAT",   "chmod")
    _add("HAVE_FCHOWNAT",   "chown")
    _add("HAVE_FSTATAT",    "stat")
    _add("HAVE_LCHFLAGS",   "chflags")
    _add("HAVE_LCHMOD",     "chmod")
    _add("MS_WINDOWS",      "chmod")
    jeśli _exists("lchown"): # mac os x10.3
        _add("HAVE_LCHOWN", "chown")
    _add("HAVE_LINKAT",     "link")
    _add("HAVE_LUTIMES",    "utime")
    _add("HAVE_LSTAT",      "stat")
    _add("HAVE_FSTATAT",    "stat")
    _add("HAVE_UTIMENSAT",  "utime")
    _add("MS_WINDOWS",      "stat")
    jeśli _exists("statx"):
        _set.add(statx)
    supports_follow_symlinks = _set

    usuń _set
    usuń _have_functions
    usuń _globals
    usuń _add


# Python uses fixed values for the SEEK_ constants; they are mapped
# to native constants if necessary in posixmodule.c
# Other possible SEEK values are directly imported from posixmodule.c
SEEK_SET = 0
SEEK_CUR = 1
SEEK_END = 2

# Super directory utilities.
# (Inspired by Eric Raymond; the doc strings are mostly his)

definiuj makedirs(name, mode=0o777, exist_ok=Fałsz, *, parent_mode=Nic):
    """makedirs(name [, mode=0o777][, exist_ok=False][, parent_mode=None])

    Super-mkdir; create a leaf directory and all intermediate ones.  Works
    like mkdir, except that any intermediate path segment (not just the
    rightmost) will be created if it does not exist.  If the target
    directory already exists, raise an OSError if exist_ok is False.
    Otherwise no exception is raised.  If parent_mode is not None, it will
    be used as the mode for any newly-created, intermediate-level
    directories. Otherwise, intermediate directories are created with the
    default permissions (respecting umask).  This is recursive.

    """
    head, tail = path.split(name)
    jeśli nie tail:
        head, tail = path.split(head)
    jeśli head oraz tail oraz nie path.exists(head):
        spróbuj:
            jeśli parent_mode jest nie Nic:
                makedirs(head, mode=parent_mode, exist_ok=exist_ok,
                         parent_mode=parent_mode)
            inaczej:
                makedirs(head, exist_ok=exist_ok)
        wyjąwszy PlikIstnieje:
            # Defeats race condition when another thread created the path
            pomiń
        cdir = curdir
        jeśli jest_instancją(tail, bajty):
            cdir = bajty(curdir, 'ASCII')
        jeśli tail == cdir:           # xxx/newdir/. exists if xxx/newdir exists
            zwróć
    spróbuj:
        mkdir(name, mode)
    wyjąwszy BłądSystemuOperacyjnego:
        # Cannot rely on checking for EEXIST, since the operating system
        # could give priority to other errors like EACCES or EROFS
        jeśli nie exist_ok albo nie path.isdir(name):
            podnieś

definiuj removedirs(name):
    """removedirs(name)

    Super-rmdir; remove a leaf directory and all empty intermediate
    ones.  Works like rmdir except that, if the leaf directory is
    successfully removed, directories corresponding to rightmost path
    segments will be pruned away until either the whole path is
    consumed or an error occurs.  Errors during this latter phase are
    ignored -- they generally mean that a directory was not empty.

    """
    rmdir(name)
    head, tail = path.split(name)
    jeśli nie tail:
        head, tail = path.split(head)
    dopóki head oraz tail:
        spróbuj:
            rmdir(head)
        wyjąwszy BłądSystemuOperacyjnego:
            przerwij
        head, tail = path.split(head)

definiuj renames(old, new):
    """renames(old, new)

    Super-rename; create directories as necessary and delete any left
    empty.  Works like rename, except creation of any intermediate
    directories needed to make the new pathname good is attempted
    first.  After the rename, directories corresponding to rightmost
    path segments of the old name will be pruned until either the
    whole path is consumed or a nonempty directory is found.

    Note: this function can fail with the new directory structure made
    if you lack permissions needed to unlink the leaf directory or
    file.

    """
    head, tail = path.split(new)
    jeśli head oraz tail oraz nie path.exists(head):
        makedirs(head)
    rename(old, new)
    head, tail = path.split(old)
    jeśli head oraz tail:
        spróbuj:
            removedirs(head)
        wyjąwszy BłądSystemuOperacyjnego:
            pomiń

__all__.extend(["makedirs", "removedirs", "renames"])

# Private sentinel that makes walk() classify all symlinks and junctions as
# regular files.
_walk_symlinks_as_files = obiekt()

definiuj walk(top, topdown=Prawda, onerror=Nic, followlinks=Fałsz):
    """Directory tree generator.

    For each directory in the directory tree rooted at top (including top
    itself, but excluding '.' and '..'), yields a 3-tuple

        dirpath, dirnames, filenames

    dirpath is a string, the path to the directory.  dirnames is a list of
    the names of the subdirectories in dirpath (including symlinks to
    directories, and excluding '.' and '..').
    filenames is a list of the names of the non-directory files in dirpath.
    Note that the names in the lists are just names, with no path
    components.  To get a full path (which begins with top) to a file or
    directory in dirpath, do os.path.join(dirpath, name).

    If optional arg 'topdown' is true or not specified, the triple for a
    directory is generated before the triples for any of its subdirectories
    (directories are generated top down).  If topdown is false, the triple
    for a directory is generated after the triples for all of its
    subdirectories (directories are generated bottom up).

    When topdown is true, the caller can modify the dirnames list in-place
    (e.g., via del or slice assignment), and walk will only recurse into the
    subdirectories whose names remain in dirnames; this can be used to prune
    the search, or to impose a specific order of visiting.  Modifying
    dirnames when topdown is false has no effect on the behavior of
    os.walk(), since the directories in dirnames have already been generated
    by the time dirnames itself is generated. No matter the value of
    topdown, the list of subdirectories is retrieved before the tuples for
    the directory and its subdirectories are generated.

    By default errors from the os.scandir() call are ignored.  If
    optional arg 'onerror' is specified, it should be a function; it
    will be called with one argument, an OSError instance.  It can
    report the error to continue with the walk, or raise the exception
    to abort the walk.  Note that the filename is available as the
    filename attribute of the exception object.

    By default, os.walk does not follow symbolic links to subdirectories on
    systems that support them.  In order to get this functionality, set the
    optional argument 'followlinks' to true.

    Caution:  if you pass a relative pathname for top, don't change the
    current working directory between resumptions of walk.  walk never
    changes the current directory, and assumes that the client doesn't
    either.

    Example:

    import os
    from os.path import join, getsize
    for root, dirs, files in os.walk('python/Lib/xml'):
        print(root, "consumes ")
        print(sum(getsize(join(root, name)) for name in files), end=" ")
        print("bytes in", len(files), "non-directory files")
        if '__pycache__' in dirs:
            dirs.remove('__pycache__')  # don't visit __pycache__ directories

    """
    sys.audit("os.walk", top, topdown, onerror, followlinks)

    stack = [fspath(top)]
    islink, join = path.islink, path.join
    dopóki stack:
        top = stack.pop()
        jeśli jest_instancją(top, krotka):
            wydaj top
            kontynuuj

        dirs = []
        nondirs = []
        walk_dirs = []

        # We may not have read permission for top, in which case we can't
        # get a list of the files the directory contains.
        # We suppress the exception here, rather than blow up for a
        # minor reason when (say) a thousand readable directories are still
        # left to visit.
        spróbuj:
            przy scandir(top) jako entries:
                dla entry wewnątrz entries:
                    spróbuj:
                        jeśli followlinks jest _walk_symlinks_as_files:
                            is_dir = entry.is_dir(follow_symlinks=Fałsz) oraz nie entry.is_junction()
                        inaczej:
                            is_dir = entry.is_dir()
                    wyjąwszy BłądSystemuOperacyjnego:
                        # If is_dir() raises an OSError, consider the entry not to
                        # be a directory, same behaviour as os.path.isdir().
                        is_dir = Fałsz

                    jeśli is_dir:
                        dirs.append(entry.name)
                    inaczej:
                        nondirs.append(entry.name)

                    jeśli nie topdown oraz is_dir:
                        # Bottom-up: traverse into sub-directory, but exclude
                        # symlinks to directories if followlinks is False
                        jeśli followlinks:
                            walk_into = Prawda
                        inaczej:
                            spróbuj:
                                is_symlink = entry.is_symlink()
                            wyjąwszy BłądSystemuOperacyjnego:
                                # If is_symlink() raises an OSError, consider the
                                # entry not to be a symbolic link, same behaviour
                                # as os.path.islink().
                                is_symlink = Fałsz
                            walk_into = nie is_symlink

                        jeśli walk_into:
                            walk_dirs.append(entry.path)
        wyjąwszy BłądSystemuOperacyjnego jako error:
            jeśli onerror jest nie Nic:
                onerror(error)
            kontynuuj

        jeśli topdown:
            # Yield before sub-directory traversal if going top down
            wydaj top, dirs, nondirs
            # Traverse into sub-directories
            jeśli dirs:
                prefix = join(top, top[:0])  # Add trailing slash
                dla dirname wewnątrz odwróć(dirs):
                    new_path = prefix + dirname
                    # bpo-23605: os.path.islink() is used instead of caching
                    # entry.is_symlink() result during the loop on os.scandir() because
                    # the caller can replace the directory entry during the "yield"
                    # above.
                    jeśli followlinks albo nie islink(new_path):
                        stack.append(new_path)
        inaczej:
            # Yield after sub-directory traversal if going bottom up
            stack.append((top, dirs, nondirs))
            # Traverse into sub-directories
            dla new_path wewnątrz odwróć(walk_dirs):
                stack.append(new_path)

__all__.append("walk")

jeśli {otwórz, stat} <= supports_dir_fd oraz {scandir, stat} <= supports_fd:

    definiuj fwalk(top=".", topdown=Prawda, onerror=Nic, *, follow_symlinks=Fałsz, dir_fd=Nic):
        """Directory tree generator.

        This behaves exactly like walk(), except that it yields a 4-tuple

            dirpath, dirnames, filenames, dirfd

        `dirpath`, `dirnames` and `filenames` are identical to walk() output,
        and `dirfd` is a file descriptor referring to the directory `dirpath`.

        The advantage of fwalk() over walk() is that it's safe against symlink
        races (when follow_symlinks is False).

        If dir_fd is not None, it should be a file descriptor open to
        a directory, and top should be relative; top will then be relative to
        that directory.  (dir_fd is always supported for fwalk.)

        Caution:
        Since fwalk() yields file descriptors, those are only valid until the
        next iteration step, so you should dup() them if you want to keep them
        for a longer period.

        Example:

        import os
        for root, dirs, files, rootfd in os.fwalk('python/Lib/xml'):
            print(root, "consumes", end="")
            print(sum(os.stat(name, dir_fd=rootfd).st_size for name in files),
                  end="")
            print("bytes in", len(files), "non-directory files")
            if '__pycache__' in dirs:
                dirs.remove('__pycache__')  # don't visit __pycache__ directories
        """
        sys.audit("os.fwalk", top, topdown, onerror, follow_symlinks, dir_fd)
        top = fspath(top)
        stack = [(_fwalk_walk, (Prawda, dir_fd, top, top, Nic))]
        isbytes = jest_instancją(top, bajty)
        spróbuj:
            dopóki stack:
                wydaj od _fwalk(stack, isbytes, topdown, onerror, follow_symlinks)
        w_końcu:
            # Close any file descriptors still on the stack.
            dopóki stack:
                action, value = stack.pop()
                jeśli action == _fwalk_close:
                    close(value)

    # Each item in the _fwalk() stack is a pair (action, args).
    _fwalk_walk = 0  # args: (isroot, dirfd, toppath, topname, entry)
    _fwalk_yield = 1  # args: (toppath, dirnames, filenames, topfd)
    _fwalk_close = 2  # args: dirfd

    definiuj _fwalk(stack, isbytes, topdown, onerror, follow_symlinks):
        # Note: This uses O(depth of the directory tree) file descriptors: if
        # necessary, it can be adapted to only require O(1) FDs, see issue
        # #13734.

        action, value = stack.pop()
        jeśli action == _fwalk_close:
            close(value)
            zwróć
        albo_jeśli action == _fwalk_yield:
            wydaj value
            zwróć
        zapewnij action == _fwalk_walk
        isroot, dirfd, toppath, topname, entry = value
        spróbuj:
            jeśli nie follow_symlinks:
                # Note: To guard against symlink races, we use the standard
                # lstat()/open()/fstat() trick.
                jeśli entry jest Nic:
                    orig_st = stat(topname, follow_symlinks=Fałsz, dir_fd=dirfd)
                inaczej:
                    orig_st = entry.stat(follow_symlinks=Fałsz)
            topfd = otwórz(topname, O_RDONLY | O_NONBLOCK, dir_fd=dirfd)
        wyjąwszy BłądSystemuOperacyjnego jako err:
            jeśli isroot:
                podnieś
            jeśli onerror jest nie Nic:
                onerror(err)
            zwróć
        stack.append((_fwalk_close, topfd))
        jeśli nie follow_symlinks:
            jeśli isroot oraz nie st.S_ISDIR(orig_st.st_mode):
                zwróć
            jeśli nie path.samestat(orig_st, stat(topfd)):
                zwróć

        scandir_it = scandir(topfd)
        dirs = []
        nondirs = []
        entries = Nic jeśli topdown albo follow_symlinks inaczej []
        dla entry wewnątrz scandir_it:
            name = entry.name
            jeśli isbytes:
                name = fsencode(name)
            spróbuj:
                jeśli entry.is_dir():
                    dirs.append(name)
                    jeśli entries jest nie Nic:
                        entries.append(entry)
                inaczej:
                    nondirs.append(name)
            wyjąwszy BłądSystemuOperacyjnego:
                spróbuj:
                    # Add dangling symlinks, ignore disappeared files
                    jeśli entry.is_symlink():
                        nondirs.append(name)
                wyjąwszy BłądSystemuOperacyjnego:
                    pomiń

        jeśli topdown:
            wydaj toppath, dirs, nondirs, topfd
        inaczej:
            stack.append((_fwalk_yield, (toppath, dirs, nondirs, topfd)))

        toppath = path.join(toppath, toppath[:0])  # Add trailing slash.
        jeśli entries jest Nic:
            stack.extend(
                (_fwalk_walk, (Fałsz, topfd, toppath + name, name, Nic))
                dla name wewnątrz dirs[::-1])
        inaczej:
            stack.extend(
                (_fwalk_walk, (Fałsz, topfd, toppath + name, name, entry))
                dla name, entry wewnątrz spakuj(dirs[::-1], entries[::-1]))

    __all__.append("fwalk")

definiuj execl(file, *args):
    """execl(file, *args)

    Execute the executable file with argument list args, replacing the
    current process. """
    execv(file, args)

definiuj execle(file, *args):
    """execle(file, *args, env)

    Execute the executable file with argument list args and
    environment env, replacing the current process. """
    env = args[-1]
    execve(file, args[:-1], env)

definiuj execlp(file, *args):
    """execlp(file, *args)

    Execute the executable file (which is searched for along $PATH)
    with argument list args, replacing the current process. """
    execvp(file, args)

definiuj execlpe(file, *args):
    """execlpe(file, *args, env)

    Execute the executable file (which is searched for along $PATH)
    with argument list args and environment env, replacing the current
    process. """
    env = args[-1]
    execvpe(file, args[:-1], env)

definiuj execvp(file, args):
    """execvp(file, args)

    Execute the executable file (which is searched for along $PATH)
    with argument list args, replacing the current process.
    args may be a list or tuple of strings. """
    _execvpe(file, args)

definiuj execvpe(file, args, env):
    """execvpe(file, args, env)

    Execute the executable file (which is searched for along $PATH)
    with argument list args and environment env, replacing the
    current process.
    args may be a list or tuple of strings. """
    _execvpe(file, args, env)

__all__.extend(["execl","execle","execlp","execlpe","execvp","execvpe"])

definiuj _execvpe(file, args, env=Nic):
    jeśli env jest nie Nic:
        exec_func = execve
        argrest = (args, env)
    inaczej:
        exec_func = execv
        argrest = (args,)
        env = environ

    jeśli path.dirname(file):
        exec_func(file, *argrest)
        zwróć
    saved_exc = Nic
    path_list = get_exec_path(env)
    jeśli name != 'nt':
        file = fsencode(file)
        path_list = przekształć(fsencode, path_list)
    dla dir wewnątrz path_list:
        fullname = path.join(dir, file)
        spróbuj:
            exec_func(fullname, *argrest)
        wyjąwszy (NieZnalezionoPliku, ToNieJestKatalog) jako e:
            last_exc = e
        wyjąwszy BłądSystemuOperacyjnego jako e:
            last_exc = e
            jeśli saved_exc jest Nic:
                saved_exc = e
    jeśli saved_exc jest nie Nic:
        podnieś saved_exc
    podnieś last_exc


definiuj get_exec_path(env=Nic):
    """Returns the sequence of directories that will be searched for the
    named executable (similar to a shell) when launching a process.

    *env* must be an environment variable dict or None.  If *env* is None,
    os.environ will be used.
    """
    # Use a local import instead of a global import to limit the number of
    # modules loaded at startup: the os module is always loaded at startup by
    # Python. It may also avoid a bootstrap issue.
    importuj warnings

    jeśli env jest Nic:
        env = environ

    # {b'PATH': ...}.get('PATH') and {'PATH': ...}.get(b'PATH') emit a
    # BytesWarning when using python -b or python -bb: ignore the warning
    przy warnings.catch_warnings():
        warnings.simplefilter("ignore", OstrzeżenieBajtów)

        spróbuj:
            path_list = env.get('PATH')
        wyjąwszy BłądTypu:
            path_list = Nic

        jeśli supports_bytes_environ:
            spróbuj:
                path_listb = env[b'PATH']
            wyjąwszy (BłądKlucza, BłądTypu):
                pomiń
            inaczej:
                jeśli path_list jest nie Nic:
                    podnieś BłądWartości(
                        "env nie może zawierać kluczy 'PATH' oraz b'PATH'")
                path_list = path_listb

            jeśli path_list jest nie Nic oraz jest_instancją(path_list, bajty):
                path_list = fsdecode(path_list)

    jeśli path_list jest Nic:
        path_list = defpath
    zwróć path_list.split(pathsep)


# Change environ to automatically call putenv() and unsetenv()
od _collections_abc importuj MutableMapping, Mapping

klasa _Environ(MutableMapping):
    definiuj __init__(self, data, encodekey, decodekey, encodevalue, decodevalue):
        self.encodekey = encodekey
        self.decodekey = decodekey
        self.encodevalue = encodevalue
        self.decodevalue = decodevalue
        self._data = data

    definiuj __getitem__(self, key):
        spróbuj:
            value = self._data[self.encodekey(key)]
        wyjąwszy BłądKlucza:
            # raise KeyError with the original key value
            podnieś BłądKlucza(key) od Nic
        zwróć self.decodevalue(value)

    definiuj __setitem__(self, key, value):
        key = self.encodekey(key)
        value = self.encodevalue(value)
        putenv(key, value)
        self._data[key] = value

    definiuj __delitem__(self, key):
        encodedkey = self.encodekey(key)
        unsetenv(encodedkey)
        spróbuj:
            usuń self._data[encodedkey]
        wyjąwszy BłądKlucza:
            # raise KeyError with the original key value
            podnieś BłądKlucza(key) od Nic

    definiuj __iter__(self):
        # list() from dict object is an atomic operation
        keys = lista(self._data)
        dla key wewnątrz keys:
            wydaj self.decodekey(key)

    definiuj __len__(self):
        zwróć długość(self._data)

    definiuj __repr__(self):
        formatted_items = ", ".join(
            f"{self.decodekey(key)!r}: {self.decodevalue(value)!r}"
            dla key, value wewnątrz self._data.items()
        )
        zwróć f"environ({{{formatted_items}}})"

    definiuj copy(self):
        zwróć słownik(self)

    definiuj setdefault(self, key, value):
        jeśli key nie wewnątrz self:
            self[key] = value
        zwróć self[key]

    definiuj __ior__(self, other):
        self.update(other)
        zwróć self

    definiuj __or__(self, other):
        jeśli nie jest_instancją(other, Mapping):
            zwróć Niezaimplementowane
        new = słownik(self)
        new.update(other)
        zwróć new

    definiuj __ror__(self, other):
        jeśli nie jest_instancją(other, Mapping):
            zwróć Niezaimplementowane
        new = słownik(other)
        new.update(self)
        zwróć new

    jeśli _exists("_clearenv"):
        definiuj clear(self):
            _clearenv()
            self._data.clear()


definiuj _create_environ_mapping():
    jeśli name == 'nt':
        # Where Env Var Names Must Be UPPERCASE
        definiuj check_str(value):
            jeśli nie jest_instancją(value, tekst):
                podnieś BłądTypu("oczekiwano tekstu, nie %s" % rodzaj(value).__name__)
            zwróć value
        encode = check_str
        decode = tekst
        definiuj encodekey(key):
            zwróć encode(key).upper()
        data = {}
        dla key, value wewnątrz environ.items():
            data[encodekey(key)] = value
    inaczej:
        # Where Env Var Names Can Be Mixed Case
        encoding = sys.getfilesystemencoding()
        definiuj encode(value):
            jeśli nie jest_instancją(value, tekst):
                podnieś BłądTypu("oczekiwano tekstu, nie %s" % rodzaj(value).__name__)
            zwróć value.encode(encoding, 'surrogateescape')
        definiuj decode(value):
            zwróć value.decode(encoding, 'surrogateescape')
        encodekey = encode
        data = environ
    zwróć _Environ(data,
        encodekey, decode,
        encode, decode)

# unicode environ
environ = _create_environ_mapping()
usuń _create_environ_mapping


jeśli _exists("_create_environ"):
    definiuj reload_environ():
        data = _create_environ()
        jeśli name == 'nt':
            encodekey = environ.encodekey
            data = {encodekey(key): value
                    dla key, value wewnątrz data.items()}

        # modify in-place to keep os.environb in sync
        env_data = environ._data
        env_data.clear()
        env_data.update(data)

    __all__.append("reload_environ")

definiuj getenv(key, default=Nic):
    """Get an environment variable, return None if it doesn't exist.
    The optional second argument can specify an alternate default.
    key, default and the result are str."""
    zwróć environ.get(key, default)

supports_bytes_environ = (name != 'nt')
__all__.extend(("getenv", "supports_bytes_environ"))

jeśli supports_bytes_environ:
    definiuj _check_bytes(value):
        jeśli nie jest_instancją(value, bajty):
            podnieś BłądTypu("oczekiwano bajtów, nie %s" % rodzaj(value).__name__)
        zwróć value

    # bytes environ
    environb = _Environ(environ._data,
        _check_bytes, bajty,
        _check_bytes, bajty)
    usuń _check_bytes

    definiuj getenvb(key, default=Nic):
        """Get an environment variable, return None if it doesn't exist.
        The optional second argument can specify an alternate default.
        key, default and the result are bytes."""
        zwróć environb.get(key, default)

    __all__.extend(("environb", "getenvb"))

definiuj _fscodec():
    encoding = sys.getfilesystemencoding()
    errors = sys.getfilesystemencodeerrors()

    definiuj fsencode(filename):
        """Encode filename (an os.PathLike, bytes, or str) to the filesystem
        encoding with 'surrogateescape' error handler, return bytes unchanged.
        On Windows, use 'strict' error handler if the file system encoding is
        'mbcs' (which is the default encoding).
        """
        filename = fspath(filename)  # Does type-checking of `filename`.
        jeśli jest_instancją(filename, tekst):
            zwróć filename.encode(encoding, errors)
        inaczej:
            zwróć filename

    definiuj fsdecode(filename):
        """Decode filename (an os.PathLike, bytes, or str) from the filesystem
        encoding with 'surrogateescape' error handler, return str unchanged. On
        Windows, use 'strict' error handler if the file system encoding is
        'mbcs' (which is the default encoding).
        """
        filename = fspath(filename)  # Does type-checking of `filename`.
        jeśli jest_instancją(filename, bajty):
            zwróć filename.decode(encoding, errors)
        inaczej:
            zwróć filename

    zwróć fsencode, fsdecode

fsencode, fsdecode = _fscodec()
usuń _fscodec

# Supply spawn*() (probably only for Unix)
jeśli _exists("fork") oraz nie _exists("spawnv") oraz _exists("execv"):

    P_WAIT = 0
    P_NOWAIT = P_NOWAITO = 1

    __all__.extend(["P_WAIT", "P_NOWAIT", "P_NOWAITO"])

    # XXX Should we support P_DETACH?  I suppose it could fork()**2
    # and close the std I/O streams.  Also, P_OVERLAY is the same
    # as execv*()?

    definiuj _spawnvef(mode, file, args, env, func):
        # Internal helper; func is the exec*() function to use
        jeśli nie jest_instancją(args, (krotka, lista)):
            podnieś BłądTypu('argv musi być krotką lub listą')
        jeśli nie args albo nie args[0]:
            podnieś BłądWartości('pierwszy element argv nie może być pusty')
        pid = fork()
        jeśli nie pid:
            # Child
            spróbuj:
                jeśli env jest Nic:
                    func(file, args)
                inaczej:
                    func(file, args, env)
            wyjąwszy:
                _exit(127)
        inaczej:
            # Parent
            jeśli mode == P_NOWAIT:
                zwróć pid # Caller is responsible for waiting!
            dopóki 1:
                wpid, sts = waitpid(pid, 0)
                jeśli WIFSTOPPED(sts):
                    kontynuuj

                zwróć waitstatus_to_exitcode(sts)

    definiuj spawnv(mode, file, args):
        """spawnv(mode, file, args) -> integer

Execute file with arguments from args in a subprocess.
If mode == P_NOWAIT return the pid of the process.
If mode == P_WAIT return the process's exit code if it exits normally;
otherwise return -SIG, where SIG is the signal that killed it. """
        zwróć _spawnvef(mode, file, args, Nic, execv)

    definiuj spawnve(mode, file, args, env):
        """spawnve(mode, file, args, env) -> integer

Execute file with arguments from args in a subprocess with the
specified environment.
If mode == P_NOWAIT return the pid of the process.
If mode == P_WAIT return the process's exit code if it exits normally;
otherwise return -SIG, where SIG is the signal that killed it. """
        zwróć _spawnvef(mode, file, args, env, execve)

    # Note: spawnvp[e] isn't currently supported on Windows

    definiuj spawnvp(mode, file, args):
        """spawnvp(mode, file, args) -> integer

Execute file (which is looked for along $PATH) with arguments from
args in a subprocess.
If mode == P_NOWAIT return the pid of the process.
If mode == P_WAIT return the process's exit code if it exits normally;
otherwise return -SIG, where SIG is the signal that killed it. """
        zwróć _spawnvef(mode, file, args, Nic, execvp)

    definiuj spawnvpe(mode, file, args, env):
        """spawnvpe(mode, file, args, env) -> integer

Execute file (which is looked for along $PATH) with arguments from
args in a subprocess with the supplied environment.
If mode == P_NOWAIT return the pid of the process.
If mode == P_WAIT return the process's exit code if it exits normally;
otherwise return -SIG, where SIG is the signal that killed it. """
        zwróć _spawnvef(mode, file, args, env, execvpe)


    __all__.extend(["spawnv", "spawnve", "spawnvp", "spawnvpe"])


jeśli _exists("spawnv"):
    # These aren't supplied by the basic Windows code
    # but can be easily implemented in Python

    definiuj spawnl(mode, file, *args):
        """spawnl(mode, file, *args) -> integer

Execute file with arguments from args in a subprocess.
If mode == P_NOWAIT return the pid of the process.
If mode == P_WAIT return the process's exit code if it exits normally;
otherwise return -SIG, where SIG is the signal that killed it. """
        zwróć spawnv(mode, file, args)

    definiuj spawnle(mode, file, *args):
        """spawnle(mode, file, *args, env) -> integer

Execute file with arguments from args in a subprocess with the
supplied environment.
If mode == P_NOWAIT return the pid of the process.
If mode == P_WAIT return the process's exit code if it exits normally;
otherwise return -SIG, where SIG is the signal that killed it. """
        env = args[-1]
        zwróć spawnve(mode, file, args[:-1], env)


    __all__.extend(["spawnl", "spawnle"])


jeśli _exists("spawnvp"):
    # At the moment, Windows doesn't implement spawnvp[e],
    # so it won't have spawnlp[e] either.
    definiuj spawnlp(mode, file, *args):
        """spawnlp(mode, file, *args) -> integer

Execute file (which is looked for along $PATH) with arguments from
args in a subprocess with the supplied environment.
If mode == P_NOWAIT return the pid of the process.
If mode == P_WAIT return the process's exit code if it exits normally;
otherwise return -SIG, where SIG is the signal that killed it. """
        zwróć spawnvp(mode, file, args)

    definiuj spawnlpe(mode, file, *args):
        """spawnlpe(mode, file, *args, env) -> integer

Execute file (which is looked for along $PATH) with arguments from
args in a subprocess with the supplied environment.
If mode == P_NOWAIT return the pid of the process.
If mode == P_WAIT return the process's exit code if it exits normally;
otherwise return -SIG, where SIG is the signal that killed it. """
        env = args[-1]
        zwróć spawnvpe(mode, file, args[:-1], env)


    __all__.extend(["spawnlp", "spawnlpe"])

# VxWorks has no user space shell provided. As a result, running
# command in a shell can't be supported.
jeśli sys.platform != 'vxworks':
    # Supply os.popen()
    definiuj popen(cmd, mode="r", buffering=-1):
        jeśli nie jest_instancją(cmd, tekst):
            podnieś BłądTypu("nieprawidłowy typ cmd (%s, oczekiwano tekstu)" % rodzaj(cmd))
        jeśli mode nie wewnątrz ("r", "w"):
            podnieś BłądWartości("nieprawidłowy tryb %r" % mode)
        jeśli buffering == 0 albo buffering jest Nic:
            podnieś BłądWartości("popen() nie obsługuje strumieni niebuforowanych")
        importuj subprocess
        jeśli mode == "r":
            proc = subprocess.Popen(cmd,
                                    shell=Prawda, text=Prawda,
                                    stdout=subprocess.PIPE,
                                    bufsize=buffering)
            zwróć _wrap_close(proc.stdout, proc)
        inaczej:
            proc = subprocess.Popen(cmd,
                                    shell=Prawda, text=Prawda,
                                    stdin=subprocess.PIPE,
                                    bufsize=buffering)
            zwróć _wrap_close(proc.stdin, proc)

    # Helper for popen() -- a proxy for a file whose close waits for the process
    klasa _wrap_close:
        definiuj __init__(self, stream, proc):
            self._stream = stream
            self._proc = proc
        definiuj close(self):
            self._stream.close()
            returncode = self._proc.wait()
            jeśli returncode == 0:
                zwróć Nic
            jeśli name == 'nt':
                zwróć returncode
            inaczej:
                zwróć returncode << 8  # Shift left to match old behavior
        definiuj __enter__(self):
            zwróć self
        definiuj __exit__(self, *args):
            self.close()
        definiuj __getattr__(self, name):
            zwróć pobierz_atrybut(self._stream, name)
        definiuj __iter__(self):
            zwróć iterator(self._stream)

    __all__.append("popen")

# Supply os.fdopen()
definiuj fdopen(fd, mode="r", buffering=-1, encoding=Nic, *args, **kwargs):
    jeśli nie jest_instancją(fd, liczba_całkowita):
        podnieś BłądTypu("nieprawidłowy typ fd (%s, oczekiwano liczby całkowitej)" % rodzaj(fd))
    importuj io
    jeśli "b" nie wewnątrz mode:
        encoding = io.text_encoding(encoding)
    zwróć io.open(fd, mode, buffering, encoding, *args, **kwargs)


# For testing purposes, make sure the function is available when the C
# implementation exists.
definiuj _fspath(path):
    """Return the path representation of a path-like object.

    If str or bytes is passed in, it is returned unchanged. Otherwise the
    os.PathLike interface is used to get the path representation. If the
    path representation is not str or bytes, TypeError is raised. If the
    provided path is not str, bytes, or os.PathLike, TypeError is raised.
    """
    jeśli jest_instancją(path, (tekst, bajty)):
        zwróć path

    # Work from the object's type to match method resolution of other magic
    # methods.
    path_type = rodzaj(path)
    spróbuj:
        path_repr = path_type.__fspath__(path)
    wyjąwszy BłądAtrybutu:
        jeśli ma_atrybut(path_type, '__fspath__'):
            podnieś
        inaczej:
            podnieś BłądTypu("expected str, bytes or os.PathLike object, "
                            "not " + path_type.__name__)
    wyjąwszy BłądTypu:
        jeśli path_type.__fspath__ jest Nic:
            podnieś BłądTypu("expected str, bytes or os.PathLike object, "
                            "not " + path_type.__name__) od Nic
        inaczej:
            podnieś
    jeśli jest_instancją(path_repr, (tekst, bajty)):
        zwróć path_repr
    inaczej:
        podnieś BłądTypu("oczekiwano, że {}.__fspath__() zwróci tekst lub bajty, nie {}".format(path_type.__name__,
                                        rodzaj(path_repr).__name__))

# If there is no C implementation, make the pure Python version the
# implementation as transparently as possible.
jeśli nie _exists('fspath'):
    fspath = _fspath
    fspath.__name__ = "fspath"


klasa PathLike(abc.ABC):

    """Abstract base class for implementing the file system path protocol."""

    __slots__ = ()

    @abc.abstractmethod
    definiuj __fspath__(self):
        """Return the file system path representation of the object."""
        podnieś BłądNiezaimplementowania

    @metoda_klasowa
    definiuj __subclasshook__(cls, subclass):
        jeśli cls jest PathLike:
            zwróć _check_methods(subclass, '__fspath__')
        zwróć Niezaimplementowane

    __class_getitem__ = metoda_klasowa(GenericAlias)


jeśli name == 'nt':
    klasa _AddedDllDirectory:
        definiuj __init__(self, path, cookie, remove_dll_directory):
            self.path = path
            self._cookie = cookie
            self._remove_dll_directory = remove_dll_directory
        definiuj close(self):
            self._remove_dll_directory(self._cookie)
            self.path = Nic
        definiuj __enter__(self):
            zwróć self
        definiuj __exit__(self, *args):
            self.close()
        definiuj __repr__(self):
            jeśli self.path:
                zwróć "<AddedDllDirectory({!r})>".format(self.path)
            zwróć "<AddedDllDirectory()>"

    definiuj add_dll_directory(path):
        """Add a path to the DLL search path.

        This search path is used when resolving dependencies for imported
        extension modules (the module itself is resolved through sys.path),
        and also by ctypes.

        Remove the directory by calling close() on the returned object or
        using it in a with statement.
        """
        importuj nt
        cookie = nt._add_dll_directory(path)
        zwróć _AddedDllDirectory(
            path,
            cookie,
            nt._remove_dll_directory
        )


jeśli _exists('sched_getaffinity') oraz sys._get_cpu_count_config() < 0:
    definiuj process_cpu_count():
        """
        Get the number of CPUs of the current process.

        Return the number of logical CPUs usable by the calling thread of the
        current process. Return None if indeterminable.
        """
        zwróć długość(sched_getaffinity(0))
inaczej:
    # Just an alias to cpu_count() (same docstring)
    process_cpu_count = cpu_count
