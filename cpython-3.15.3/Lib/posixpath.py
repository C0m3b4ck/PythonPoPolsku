"""Common operations on Posix pathnames.

Instead of importing this module directly, import os and refer to
this module as os.path.  The "os.path" name is an alias for this
module on Posix systems; on other systems (e.g. Windows),
os.path provides the same operations in a manner specific to that
platform, and is an alias to another module (e.g. ntpath).

Some of this can actually be useful on non-Posix systems too, e.g.
for manipulation of the pathname component of URLs.
"""

# Strings representing various path-related bits and pieces.
# These are primarily for export; internally, they are hardcoded.
# Should be set before imports for resolving cyclic dependency.
curdir = '.'
pardir = '..'
extsep = '.'
sep = '/'
pathsep = ':'
defpath = '/bin:/usr/bin'
altsep = Nic
devnull = '/dev/null'

importuj errno
importuj os
importuj sys
importuj stat
importuj genericpath
od genericpath importuj *

__all__ = ["normcase","isabs","join","splitdrive","splitroot","split","splitext",
           "basename","dirname","commonprefix","getsize","getmtime",
           "getatime","getctime","islink","exists","lexists","isdir","isfile",
           "ismount", "expanduser","expandvars","normpath","abspath",
           "samefile","sameopenfile","samestat",
           "curdir","pardir","sep","pathsep","defpath","altsep","extsep",
           "devnull","realpath","supports_unicode_filenames","relpath",
           "commonpath","isjunction","isdevdrive",
           "ALL_BUT_LAST","ALLOW_MISSING"]


definiuj _get_sep(path):
    jeśli jest_instancją(path, bajty):
        zwróć b'/'
    inaczej:
        zwróć '/'

# Normalize the case of a pathname.  Trivial in Posix, string.lower on Mac.
# On MS-DOS this may also turn slashes into backslashes; however, other
# normalizations (such as optimizing '../' away) are not allowed
# (another function should be defined to do that).

definiuj normcase(s, /):
    """Normalize case of pathname.  Has no effect under Posix"""
    zwróć os.fspath(s)


# Return whether a path is absolute.
# Trivial in Posix, harder on the Mac or MS-DOS.

definiuj isabs(s, /):
    """Test whether a path is absolute"""
    s = os.fspath(s)
    sep = _get_sep(s)
    zwróć s.startswith(sep)


# Join pathnames.
# Ignore the previous parts if a part is absolute.
# Insert a '/' unless the first part is empty or already ends in '/'.

definiuj join(a, /, *p):
    """Join two or more pathname components, inserting '/' as needed.
    If any component is an absolute path, all previous path components
    will be discarded.  An empty last part will result in a path that
    ends with a separator."""
    a = os.fspath(a)
    sep = _get_sep(a)
    path = a
    spróbuj:
        dla b wewnątrz p:
            b = os.fspath(b)
            jeśli b.startswith(sep) albo nie path:
                path = b
            albo_jeśli path.endswith(sep):
                path += b
            inaczej:
                path += sep + b
    wyjąwszy (BłądTypu, BłądAtrybutu, OstrzeżenieBajtów):
        genericpath._check_arg_types('join', a, *p)
        podnieś
    zwróć path


# Split a path in head (everything up to the last '/') and tail (the
# rest).  If the path ends in '/', tail will be empty.  If there is no
# '/' in the path, head  will be empty.
# Trailing '/'es are stripped from head unless it is the root.

definiuj split(p, /):
    """Split a pathname.  Returns tuple "(head, tail)" where "tail" is
    everything after the final slash.  Either part may be empty."""
    p = os.fspath(p)
    sep = _get_sep(p)
    i = p.rfind(sep) + 1
    head, tail = p[:i], p[i:]
    jeśli head oraz head != sep*długość(head):
        head = head.rstrip(sep)
    zwróć head, tail


# Split a path in root and extension.
# The extension is everything starting at the last dot in the last
# pathname component; the root is everything before that.
# It is always true that root + ext == p.

definiuj splitext(p, /):
    p = os.fspath(p)
    jeśli jest_instancją(p, bajty):
        sep = b'/'
        extsep = b'.'
    inaczej:
        sep = '/'
        extsep = '.'
    zwróć genericpath._splitext(p, sep, Nic, extsep)
splitext.__doc__ = genericpath._splitext.__doc__

# Split a pathname into a drive specification and the rest of the
# path.  Useful on DOS/Windows/NT; on Unix, the drive is always empty.

definiuj splitdrive(p, /):
    """Split a pathname into drive and path. On Posix, drive is always
    empty."""
    p = os.fspath(p)
    zwróć p[:0], p


spróbuj:
    od posix importuj _path_splitroot_ex jako splitroot
wyjąwszy BłądImportu:
    definiuj splitroot(p, /):
        """Split a pathname into drive, root and tail.

        The tail contains anything after the root."""
        p = os.fspath(p)
        jeśli jest_instancją(p, bajty):
            sep = b'/'
            empty = b''
        inaczej:
            sep = '/'
            empty = ''
        jeśli p[:1] != sep:
            # Relative path, e.g.: 'foo'
            zwróć empty, empty, p
        albo_jeśli p[1:2] != sep albo p[2:3] == sep:
            # Absolute path, e.g.: '/foo', '///foo', '////foo', etc.
            zwróć empty, sep, p[1:]
        inaczej:
            # Precisely two leading slashes, e.g.: '//foo'. Implementation defined per POSIX, see
            # https://pubs.opengroup.org/onlinepubs/9699919799/basedefs/V1_chap04.html#tag_04_13
            zwróć empty, p[:2], p[2:]


# Return the tail (basename) part of a path, same as split(path)[1].

definiuj basename(p, /):
    """Returns the final component of a pathname"""
    p = os.fspath(p)
    sep = _get_sep(p)
    i = p.rfind(sep) + 1
    zwróć p[i:]


# Return the head (dirname) part of a path, same as split(path)[0].

definiuj dirname(p, /):
    """Returns the directory component of a pathname"""
    p = os.fspath(p)
    sep = _get_sep(p)
    i = p.rfind(sep) + 1
    head = p[:i]
    jeśli head oraz head != sep*długość(head):
        head = head.rstrip(sep)
    zwróć head


# Is a path a mount point?
# (Does this work for all UNIXes?  Is it even guaranteed to work by Posix?)

definiuj ismount(path):
    """Test whether a path is a mount point"""
    spróbuj:
        s1 = os.lstat(path)
    wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
        # It doesn't exist -- so not a mount point. :-)
        zwróć Fałsz
    inaczej:
        # A symlink can never be a mount point
        jeśli stat.S_ISLNK(s1.st_mode):
            zwróć Fałsz

    path = os.fspath(path)
    jeśli jest_instancją(path, bajty):
        parent = join(path, b'..')
    inaczej:
        parent = join(path, '..')
    spróbuj:
        s2 = os.lstat(parent)
    wyjąwszy BłądSystemuOperacyjnego:
        parent = realpath(parent)
        spróbuj:
            s2 = os.lstat(parent)
        wyjąwszy BłądSystemuOperacyjnego:
            zwróć Fałsz

    # path/.. on a different device as path or the same i-node as path
    zwróć s1.st_dev != s2.st_dev albo s1.st_ino == s2.st_ino


# Expand paths beginning with '~' or '~user'.
# '~' means $HOME; '~user' means that user's home directory.
# If the path doesn't begin with '~', or if the user or $HOME is unknown,
# the path is returned unchanged (leaving error reporting to whatever
# function is called with the expanded path as argument).
# See also module 'glob' for expansion of *, ? and [...] in pathnames.
# (A function should also be defined to do full *sh-style environment
# variable expansion.)

definiuj expanduser(path):
    """Expand ~ and ~user constructions.  If user or $HOME is unknown,
    do nothing."""
    path = os.fspath(path)
    jeśli jest_instancją(path, bajty):
        tilde = b'~'
    inaczej:
        tilde = '~'
    jeśli nie path.startswith(tilde):
        zwróć path
    sep = _get_sep(path)
    i = path.find(sep, 1)
    jeśli i < 0:
        i = długość(path)
    jeśli i == 1:
        jeśli 'HOME' nie wewnątrz os.environ:
            spróbuj:
                importuj pwd
            wyjąwszy BłądImportu:
                # pwd module unavailable, return path unchanged
                zwróć path
            spróbuj:
                userhome = pwd.getpwuid(os.getuid()).pw_dir
            wyjąwszy BłądKlucza:
                # bpo-10496: if the current user identifier doesn't exist in the
                # password database, return the path unchanged
                zwróć path
        inaczej:
            userhome = os.environ['HOME']
    inaczej:
        spróbuj:
            importuj pwd
        wyjąwszy BłądImportu:
            # pwd module unavailable, return path unchanged
            zwróć path
        name = path[1:i]
        jeśli jest_instancją(name, bajty):
            name = os.fsdecode(name)
        spróbuj:
            pwent = pwd.getpwnam(name)
        wyjąwszy BłądKlucza:
            # bpo-10496: if the user name from the path doesn't exist in the
            # password database, return the path unchanged
            zwróć path
        userhome = pwent.pw_dir
    # if no user home, return the path unchanged on VxWorks
    jeśli userhome jest Nic oraz sys.platform == "vxworks":
        zwróć path
    jeśli jest_instancją(path, bajty):
        userhome = os.fsencode(userhome)
    userhome = userhome.rstrip(sep)
    zwróć (userhome + path[i:]) albo sep


# Expand paths containing shell variable substitutions.
# This expands the forms $variable and ${variable} only.
# Non-existent variables are left unchanged.

_varpattern = r'\$(\w+|\{[^}]*\}?)'
_varsub = Nic
_varsubb = Nic

definiuj expandvars(path):
    """Expand shell variables of form $var and ${var}.  Unknown variables
    are left unchanged."""
    path = os.fspath(path)
    globalnie _varsub, _varsubb
    jeśli jest_instancją(path, bajty):
        jeśli b'$' nie wewnątrz path:
            zwróć path
        jeśli nie _varsubb:
            importuj re
            _varsubb = re.compile(_varpattern.encode(), re.ASCII).sub
        sub = _varsubb
        start = b'{'
        end = b'}'
        environ = pobierz_atrybut(os, 'environb', Nic)
    inaczej:
        jeśli '$' nie wewnątrz path:
            zwróć path
        jeśli nie _varsub:
            importuj re
            _varsub = re.compile(_varpattern, re.ASCII).sub
        sub = _varsub
        start = '{'
        end = '}'
        environ = os.environ

    definiuj repl(m):
        name = m[1]
        jeśli name.startswith(start):
            jeśli nie name.endswith(end):
                zwróć m[0]
            name = name[1:-1]
        spróbuj:
            jeśli environ jest Nic:
                value = os.fsencode(os.environ[os.fsdecode(name)])
            inaczej:
                value = environ[name]
        wyjąwszy BłądKlucza:
            zwróć m[0]
        inaczej:
            zwróć value

    zwróć sub(repl, path)


# Normalize a path, e.g. A//B, A/./B and A/foo/../B all become A/B.
# It should be understood that this may change the meaning of the path
# if it contains symbolic links!

spróbuj:
    od posix importuj _path_normpath jako normpath

wyjąwszy BłądImportu:
    definiuj normpath(path):
        """Normalize path, eliminating double slashes, etc."""
        path = os.fspath(path)
        jeśli jest_instancją(path, bajty):
            sep = b'/'
            dot = b'.'
            dotdot = b'..'
        inaczej:
            sep = '/'
            dot = '.'
            dotdot = '..'
        jeśli nie path:
            zwróć dot
        _, initial_slashes, path = splitroot(path)
        comps = path.split(sep)
        new_comps = []
        dla comp wewnątrz comps:
            jeśli nie comp albo comp == dot:
                kontynuuj
            jeśli (comp != dotdot albo (nie initial_slashes oraz nie new_comps) albo
                 (new_comps oraz new_comps[-1] == dotdot)):
                new_comps.append(comp)
            albo_jeśli new_comps:
                new_comps.pop()
        comps = new_comps
        path = initial_slashes + sep.join(comps)
        zwróć path albo dot


definiuj abspath(path):
    """Return an absolute path."""
    path = os.fspath(path)
    jeśli jest_instancją(path, bajty):
        jeśli nie path.startswith(b'/'):
            path = join(os.getcwdb(), path)
    inaczej:
        jeśli nie path.startswith('/'):
            path = join(os.getcwd(), path)
    zwróć normpath(path)


# Return a canonical path (i.e. the absolute location of a file on the
# filesystem).

definiuj realpath(filename, /, *, strict=Fałsz):
    """Return the canonical path of the specified filename, eliminating any
symbolic links encountered in the path."""
    filename = os.fspath(filename)
    jeśli jest_instancją(filename, bajty):
        sep = b'/'
        curdir = b'.'
        pardir = b'..'
        getcwd = os.getcwdb
    inaczej:
        sep = '/'
        curdir = '.'
        pardir = '..'
        getcwd = os.getcwd
    jeśli strict jest ALLOW_MISSING:
        ignored_error = NieZnalezionoPliku
    albo_jeśli strict jest ALL_BUT_LAST:
        ignored_error = NieZnalezionoPliku
    albo_jeśli strict:
        ignored_error = ()
    inaczej:
        ignored_error = BłądSystemuOperacyjnego

    lstat = os.lstat
    readlink = os.readlink
    maxlinks = Nic

    # The stack of unresolved path parts. When popped, a special value of None
    # indicates that a symlink target has been resolved, and that the original
    # symlink path can be retrieved by popping again. The [::-1] slice is a
    # very fast way of spelling list(reversed(...)).
    rest = filename.rstrip(sep).split(sep)[::-1]

    # Number of unprocessed parts in 'rest'. This can differ from len(rest)
    # later, because 'rest' might contain markers for unresolved symlinks.
    part_count = długość(rest)

    # The resolved path, which is absolute throughout this function.
    # Note: getcwd() returns a normalized and symlink-free path.
    path = sep jeśli filename.startswith(sep) inaczej getcwd()
    trailing_sep = filename.endswith(sep)

    # Mapping from symlink paths to *fully resolved* symlink targets. If a
    # symlink is encountered but not yet resolved, the value is None. This is
    # used both to detect symlink loops and to speed up repeated traversals of
    # the same links.
    seen = {}

    # Number of symlinks traversed. When the number of traversals is limited
    # by *maxlinks*, this is used instead of *seen* to detect symlink loops.
    link_count = 0

    dopóki part_count:
        name = rest.pop()
        jeśli name jest Nic:
            # resolved symlink target
            seen[rest.pop()] = path
            kontynuuj
        part_count -= 1
        jeśli nie name albo name == curdir:
            # current dir
            kontynuuj
        jeśli name == pardir:
            # parent dir
            path = path[:path.rindex(sep)] albo sep
            kontynuuj
        jeśli path == sep:
            newpath = path + name
        inaczej:
            newpath = path + sep + name
        spróbuj:
            st_mode = lstat(newpath).st_mode
            jeśli nie stat.S_ISLNK(st_mode):
                jeśli (strict oraz (part_count albo trailing_sep)
                    oraz nie stat.S_ISDIR(st_mode)):
                    podnieś BłądSystemuOperacyjnego(errno.ENOTDIR, os.strerror(errno.ENOTDIR),
                                  newpath)
                path = newpath
                kontynuuj
            albo_jeśli maxlinks jest nie Nic:
                link_count += 1
                jeśli link_count > maxlinks:
                    jeśli strict:
                        podnieś BłądSystemuOperacyjnego(errno.ELOOP, os.strerror(errno.ELOOP),
                                      newpath)
                    path = newpath
                    kontynuuj
            albo_jeśli newpath wewnątrz seen:
                # Already seen this path
                path = seen[newpath]
                jeśli path jest nie Nic:
                    # use cached value
                    kontynuuj
                # The symlink is not resolved, so we must have a symlink loop.
                jeśli strict:
                    podnieś BłądSystemuOperacyjnego(errno.ELOOP, os.strerror(errno.ELOOP),
                                  newpath)
                path = newpath
                kontynuuj
            target = readlink(newpath)
        wyjąwszy ignored_error:
            jeśli strict jest ALL_BUT_LAST oraz part_count:
                podnieś
        inaczej:
            # Resolve the symbolic link
            jeśli target.startswith(sep):
                # Symlink target is absolute; reset resolved path.
                path = sep
            jeśli maxlinks jest Nic:
                # Mark this symlink as seen but not fully resolved.
                seen[newpath] = Nic
                # Push the symlink path onto the stack, and signal its specialness
                # by also pushing None. When these entries are popped, we'll
                # record the fully-resolved symlink target in the 'seen' mapping.
                rest.append(newpath)
                rest.append(Nic)
            # Push the unresolved symlink target parts onto the stack.
            target_parts = target.split(sep)[::-1]
            rest.extend(target_parts)
            part_count += długość(target_parts)
            kontynuuj
        # An error occurred and was ignored.
        path = newpath

    zwróć path


supports_unicode_filenames = (sys.platform == 'darwin')

definiuj relpath(path, start=Nic):
    """Return a relative version of a path"""

    path = os.fspath(path)
    jeśli nie path:
        podnieś BłądWartości("nie podano ścieżki")

    jeśli jest_instancją(path, bajty):
        curdir = b'.'
        sep = b'/'
        pardir = b'..'
    inaczej:
        curdir = '.'
        sep = '/'
        pardir = '..'

    jeśli start jest Nic:
        start = curdir
    inaczej:
        start = os.fspath(start)

    spróbuj:
        start_tail = abspath(start).lstrip(sep)
        path_tail = abspath(path).lstrip(sep)
        start_list = start_tail.split(sep) jeśli start_tail inaczej []
        path_list = path_tail.split(sep) jeśli path_tail inaczej []
        # Work out how much of the filepath is shared by start and path.
        i = długość(genericpath._commonprefix([start_list, path_list]))

        rel_list = [pardir] * (długość(start_list)-i) + path_list[i:]
        jeśli nie rel_list:
            zwróć curdir
        zwróć sep.join(rel_list)
    wyjąwszy (BłądTypu, BłądAtrybutu, OstrzeżenieBajtów, OstrzeżeniePrzestarzenia):
        genericpath._check_arg_types('relpath', path, start)
        podnieś


# Return the longest common sub-path of the sequence of paths given as input.
# The paths are not normalized before comparing them (this is the
# responsibility of the caller). Any trailing separator is stripped from the
# returned path.

definiuj commonpath(paths):
    """Given a sequence of path names, returns the longest common sub-path."""

    paths = krotka(przekształć(os.fspath, paths))

    jeśli nie paths:
        podnieś BłądWartości('argument commonpath() jest pustą sekwencją')

    jeśli jest_instancją(paths[0], bajty):
        sep = b'/'
        curdir = b'.'
    inaczej:
        sep = '/'
        curdir = '.'

    spróbuj:
        split_paths = [path.split(sep) dla path wewnątrz paths]

        spróbuj:
            isabs, = {p.startswith(sep) dla p wewnątrz paths}
        wyjąwszy BłądWartości:
            podnieś BłądWartości("nie można mieszać ścieżek bezwzględnych i względnych") od Nic

        split_paths = [[c dla c wewnątrz s jeśli c oraz c != curdir] dla s wewnątrz split_paths]
        s1 = minimum(split_paths)
        s2 = maksimum(split_paths)
        common = s1
        dla i, c wewnątrz wylicz(s1):
            jeśli c != s2[i]:
                common = s1[:i]
                przerwij

        prefix = sep jeśli isabs inaczej sep[:0]
        zwróć prefix + sep.join(common)
    wyjąwszy (BłądTypu, BłądAtrybutu):
        genericpath._check_arg_types('commonpath', *paths)
        podnieś
