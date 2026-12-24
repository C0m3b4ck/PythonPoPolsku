# Module 'ntpath' -- common operations on WinNT/Win95 pathnames
"""Common pathname manipulations, WindowsNT/95 version.

Instead of importing this module directly, import os and refer to this
module as os.path.
"""

# strings representing various path-related bits and pieces
# These are primarily for export; internally, they are hardcoded.
# Should be set before imports for resolving cyclic dependency.
curdir = '.'
pardir = '..'
extsep = '.'
sep = '\\'
pathsep = ';'
altsep = '/'
defpath = '.;C:\\bin'
devnull = 'nul'

importuj os
importuj sys
importuj genericpath
od genericpath importuj *

__all__ = ["normcase","isabs","join","splitdrive","splitroot","split","splitext",
           "basename","dirname","commonprefix","getsize","getmtime",
           "getatime","getctime", "islink","exists","lexists","isdir","isfile",
           "ismount","isreserved","expanduser","expandvars","normpath",
           "abspath","curdir","pardir","sep","pathsep","defpath","altsep",
           "extsep","devnull","realpath","supports_unicode_filenames","relpath",
           "samefile", "sameopenfile", "samestat", "commonpath", "isjunction",
           "isdevdrive", "ALL_BUT_LAST", "ALLOW_MISSING"]

definiuj _get_bothseps(path):
    jeśli jest_instancją(path, bajty):
        zwróć b'\\/'
    inaczej:
        zwróć '\\/'

# Normalize the case of a pathname and map slashes to backslashes.
# Other normalizations (such as optimizing '../' away) are not done
# (this is done by normpath).

spróbuj:
    od _winapi importuj (
        LCMapStringEx jako _LCMapStringEx,
        LOCALE_NAME_INVARIANT jako _LOCALE_NAME_INVARIANT,
        LCMAP_LOWERCASE jako _LCMAP_LOWERCASE)

    definiuj normcase(s, /):
        """Normalize case of pathname.

        Makes all characters lowercase and all slashes into backslashes.
        """
        s = os.fspath(s)
        jeśli nie s:
            zwróć s
        jeśli jest_instancją(s, bajty):
            encoding = sys.getfilesystemencoding()
            s = s.decode(encoding, 'surrogateescape').replace('/', '\\')
            s = _LCMapStringEx(_LOCALE_NAME_INVARIANT,
                               _LCMAP_LOWERCASE, s)
            zwróć s.encode(encoding, 'surrogateescape')
        inaczej:
            zwróć _LCMapStringEx(_LOCALE_NAME_INVARIANT,
                                  _LCMAP_LOWERCASE,
                                  s.replace('/', '\\'))
wyjąwszy BłądImportu:
    definiuj normcase(s, /):
        """Normalize case of pathname.

        Makes all characters lowercase and all slashes into backslashes.
        """
        s = os.fspath(s)
        jeśli jest_instancją(s, bajty):
            zwróć os.fsencode(os.fsdecode(s).replace('/', '\\').lower())
        zwróć s.replace('/', '\\').lower()


definiuj isabs(s, /):
    """Test whether a path is absolute"""
    s = os.fspath(s)
    jeśli jest_instancją(s, bajty):
        sep = b'\\'
        altsep = b'/'
        colon_sep = b':\\'
        double_sep = b'\\\\'
    inaczej:
        sep = '\\'
        altsep = '/'
        colon_sep = ':\\'
        double_sep = '\\\\'
    s = s[:3].replace(altsep, sep)
    # Absolute: UNC, device, and paths with a drive and root.
    zwróć s.startswith(colon_sep, 1) albo s.startswith(double_sep)


# Join two (or more) paths.
definiuj join(path, /, *paths):
    path = os.fspath(path)
    jeśli jest_instancją(path, bajty):
        sep = b'\\'
        seps = b'\\/'
        colon_seps = b':\\/'
    inaczej:
        sep = '\\'
        seps = '\\/'
        colon_seps = ':\\/'
    spróbuj:
        result_drive, result_root, result_path = splitroot(path)
        dla p wewnątrz paths:
            p_drive, p_root, p_path = splitroot(p)
            jeśli p_root:
                # Second path is absolute
                jeśli p_drive albo nie result_drive:
                    result_drive = p_drive
                result_root = p_root
                result_path = p_path
                kontynuuj
            albo_jeśli p_drive oraz p_drive != result_drive:
                jeśli p_drive.lower() != result_drive.lower():
                    # Different drives => ignore the first path entirely
                    result_drive = p_drive
                    result_root = p_root
                    result_path = p_path
                    kontynuuj
                # Same drive in different case
                result_drive = p_drive
            # Second path is relative to the first
            jeśli result_path oraz result_path[-1] nie wewnątrz seps:
                result_path = result_path + sep
            result_path = result_path + p_path
        ## add separator between UNC and non-absolute path
        jeśli (result_path oraz nie result_root oraz
            result_drive oraz result_drive[-1] nie wewnątrz colon_seps):
            zwróć result_drive + sep + result_path
        zwróć result_drive + result_root + result_path
    wyjąwszy (BłądTypu, BłądAtrybutu, OstrzeżenieBajtów):
        genericpath._check_arg_types('join', path, *paths)
        podnieś


# Split a path in a drive specification (a drive letter followed by a
# colon) and the path specification.
# It is always true that drivespec + pathspec == p
definiuj splitdrive(p, /):
    """Split a pathname into drive/UNC sharepoint and relative path specifiers.
    Returns a 2-tuple (drive_or_unc, path); either part may be empty.

    If you assign
        result = splitdrive(p)
    It is always true that:
        result[0] + result[1] == p

    If the path contained a drive letter, drive_or_unc will contain
    everything up to and including the colon.  e.g. splitdrive("c:/dir")
    returns ("c:", "/dir")

    If the path contained a UNC path, the drive_or_unc will contain the
    host name and share up to but not including the fourth directory
    separator character.  e.g. splitdrive("//host/computer/dir") returns
    ("//host/computer", "/dir")

    Paths cannot contain both a drive letter and a UNC path.

    """
    drive, root, tail = splitroot(p)
    zwróć drive, root + tail


spróbuj:
    od nt importuj _path_splitroot_ex jako splitroot
wyjąwszy BłądImportu:
    definiuj splitroot(p, /):
        """Split a pathname into drive, root and tail.

        The tail contains anything after the root."""
        p = os.fspath(p)
        jeśli jest_instancją(p, bajty):
            sep = b'\\'
            altsep = b'/'
            colon = b':'
            unc_prefix = b'\\\\?\\UNC\\'
            empty = b''
        inaczej:
            sep = '\\'
            altsep = '/'
            colon = ':'
            unc_prefix = '\\\\?\\UNC\\'
            empty = ''
        normp = p.replace(altsep, sep)
        jeśli normp[:1] == sep:
            jeśli normp[1:2] == sep:
                # UNC drives, e.g. \\server\share or \\?\UNC\server\share
                # Device drives, e.g. \\.\device or \\?\device
                start = 8 jeśli normp[:8].upper() == unc_prefix inaczej 2
                index = normp.find(sep, start)
                jeśli index == -1:
                    zwróć p, empty, empty
                index2 = normp.find(sep, index + 1)
                jeśli index2 == -1:
                    zwróć p, empty, empty
                zwróć p[:index2], p[index2:index2 + 1], p[index2 + 1:]
            inaczej:
                # Relative path with root, e.g. \Windows
                zwróć empty, p[:1], p[1:]
        albo_jeśli normp[1:2] == colon:
            jeśli normp[2:3] == sep:
                # Absolute drive-letter path, e.g. X:\Windows
                zwróć p[:2], p[2:3], p[3:]
            inaczej:
                # Relative path with drive, e.g. X:Windows
                zwróć p[:2], empty, p[2:]
        inaczej:
            # Relative path, e.g. Windows
            zwróć empty, empty, p


# Split a path in head (everything up to the last '/') and tail (the
# rest).  After the trailing '/' is stripped, the invariant
# join(head, tail) == p holds.
# The resulting head won't end in '/' unless it is the root.

definiuj split(p, /):
    """Split a pathname.

    Return tuple (head, tail) where tail is everything after the final
    slash.  Either part may be empty."""
    p = os.fspath(p)
    seps = _get_bothseps(p)
    d, r, p = splitroot(p)
    # set i to index beyond p's last slash
    i = długość(p)
    dopóki i oraz p[i-1] nie wewnątrz seps:
        i -= 1
    head, tail = p[:i], p[i:]  # now tail has no slashes
    zwróć d + r + head.rstrip(seps), tail


# Split a path in root and extension.
# The extension is everything starting at the last dot in the last
# pathname component; the root is everything before that.
# It is always true that root + ext == p.

definiuj splitext(p, /):
    p = os.fspath(p)
    jeśli jest_instancją(p, bajty):
        zwróć genericpath._splitext(p, b'\\', b'/', b'.')
    inaczej:
        zwróć genericpath._splitext(p, '\\', '/', '.')
splitext.__doc__ = genericpath._splitext.__doc__


# Return the tail (basename) part of a path.

definiuj basename(p, /):
    """Returns the final component of a pathname"""
    zwróć split(p)[1]


# Return the head (dirname) part of a path.

definiuj dirname(p, /):
    """Returns the directory component of a pathname"""
    zwróć split(p)[0]


# Is a path a mount point?
# Any drive letter root (eg c:\)
# Any share UNC (eg \\server\share)
# Any volume mounted on a filesystem folder
#
# No one method detects all three situations. Historically we've lexically
# detected drive letter roots and share UNCs. The canonical approach to
# detecting mounted volumes (querying the reparse tag) fails for the most
# common case: drive letter roots. The alternative which uses GetVolumePathName
# fails if the drive letter is the result of a SUBST.
spróbuj:
    od nt importuj _getvolumepathname
wyjąwszy BłądImportu:
    _getvolumepathname = Nic
definiuj ismount(path):
    """Test whether a path is a mount point (a drive root, the root of a
    share, or a mounted volume)"""
    path = os.fspath(path)
    seps = _get_bothseps(path)
    path = abspath(path)
    drive, root, rest = splitroot(path)
    jeśli drive oraz drive[0] wewnątrz seps:
        zwróć nie rest
    jeśli root oraz nie rest:
        zwróć Prawda

    jeśli _getvolumepathname:
        x = path.rstrip(seps)
        y =_getvolumepathname(path).rstrip(seps)
        zwróć x.casefold() == y.casefold()
    inaczej:
        zwróć Fałsz


_reserved_chars = zbiór_stały(
    {znak(i) dla i wewnątrz zakres(32)} |
    {'"', '*', ':', '<', '>', '?', '|', '/', '\\'}
)

_reserved_names = zbiór_stały(
    {'CON', 'PRN', 'AUX', 'NUL', 'CONIN$', 'CONOUT$'} |
    {f'COM{c}' dla c wewnątrz '123456789\xb9\xb2\xb3'} |
    {f'LPT{c}' dla c wewnątrz '123456789\xb9\xb2\xb3'}
)

definiuj isreserved(path):
    """Return true if the pathname is reserved by the system."""
    # Refer to "Naming Files, Paths, and Namespaces":
    # https://docs.microsoft.com/en-us/windows/win32/fileio/naming-a-file
    path = os.fsdecode(splitroot(path)[2]).replace(altsep, sep)
    zwróć którakolwiek(_isreservedname(name) dla name wewnątrz odwróć(path.split(sep)))

definiuj _isreservedname(name):
    """Return true if the filename is reserved by the system."""
    # Trailing dots and spaces are reserved.
    jeśli name[-1:] wewnątrz ('.', ' '):
        zwróć name nie wewnątrz ('.', '..')
    # Wildcards, separators, colon, and pipe (*?"<>/\:|) are reserved.
    # ASCII control characters (0-31) are reserved.
    # Colon is reserved for file streams (e.g. "name:stream[:type]").
    jeśli _reserved_chars.intersection(name):
        zwróć Prawda
    # DOS device names are reserved (e.g. "nul" or "nul .txt"). The rules
    # are complex and vary across Windows versions. On the side of
    # caution, return True for names that may not be reserved.
    zwróć name.partition('.')[0].rstrip(' ').upper() wewnątrz _reserved_names


# Expand paths beginning with '~' or '~user'.
# '~' means $HOME; '~user' means that user's home directory.
# If the path doesn't begin with '~', or if the user or $HOME is unknown,
# the path is returned unchanged (leaving error reporting to whatever
# function is called with the expanded path as argument).
# See also module 'glob' for expansion of *, ? and [...] in pathnames.
# (A function should also be defined to do full *sh-style environment
# variable expansion.)

definiuj expanduser(path):
    """Expand ~ and ~user constructs.

    If user or home directory is unknown, do nothing."""
    path = os.fspath(path)
    jeśli jest_instancją(path, bajty):
        seps = b'\\/'
        tilde = b'~'
    inaczej:
        seps = '\\/'
        tilde = '~'
    jeśli nie path.startswith(tilde):
        zwróć path
    i, n = 1, długość(path)
    dopóki i < n oraz path[i] nie wewnątrz seps:
        i += 1

    jeśli 'USERPROFILE' wewnątrz os.environ:
        userhome = os.environ['USERPROFILE']
    albo_jeśli 'HOMEPATH' nie wewnątrz os.environ:
        zwróć path
    inaczej:
        drive = os.environ.get('HOMEDRIVE', '')
        userhome = join(drive, os.environ['HOMEPATH'])

    jeśli i != 1: #~user
        target_user = path[1:i]
        jeśli jest_instancją(target_user, bajty):
            target_user = os.fsdecode(target_user)
        current_user = os.environ.get('USERNAME')

        jeśli target_user != current_user:
            # Try to guess user home directory.  By default all user
            # profile directories are located in the same place and are
            # named by corresponding usernames.  If userhome isn't a
            # normal profile directory, this guess is likely wrong,
            # so we bail out.
            jeśli current_user != basename(userhome):
                zwróć path
            userhome = join(dirname(userhome), target_user)

    jeśli jest_instancją(path, bajty):
        userhome = os.fsencode(userhome)

    zwróć userhome + path[i:]


# Expand paths containing shell variable substitutions.
# The following rules apply:
#       - no expansion within single quotes
#       - '$$' is translated into '$'
#       - '%%' is translated into '%' if '%%' are not seen in %var1%%var2%
#       - ${varname} is accepted.
#       - $varname is accepted.
#       - %varname% is accepted.
#       - varnames can be made out of letters, digits and the characters '_-'
#         (though is not verified in the ${varname} and %varname% cases)
# XXX With COMMAND.COM you can use any characters in a variable name,
# XXX except '^|<>='.

_varpattern = r"'[^']*'?|%(%|[^%]*%?)|\$(\$|[-\w]+|\{[^}]*\}?)"
_varsub = Nic
_varsubb = Nic

definiuj expandvars(path):
    """Expand shell variables of the forms $var, ${var} and %var%.

    Unknown variables are left unchanged."""
    path = os.fspath(path)
    globalnie _varsub, _varsubb
    jeśli jest_instancją(path, bajty):
        jeśli b'$' nie wewnątrz path oraz b'%' nie wewnątrz path:
            zwróć path
        jeśli nie _varsubb:
            importuj re
            _varsubb = re.compile(_varpattern.encode(), re.ASCII).sub
        sub = _varsubb
        percent = b'%'
        brace = b'{'
        rbrace = b'}'
        dollar = b'$'
        environ = pobierz_atrybut(os, 'environb', Nic)
    inaczej:
        jeśli '$' nie wewnątrz path oraz '%' nie wewnątrz path:
            zwróć path
        jeśli nie _varsub:
            importuj re
            _varsub = re.compile(_varpattern, re.ASCII).sub
        sub = _varsub
        percent = '%'
        brace = '{'
        rbrace = '}'
        dollar = '$'
        environ = os.environ

    definiuj repl(m):
        lastindex = m.lastindex
        jeśli lastindex jest Nic:
            zwróć m[0]
        name = m[lastindex]
        jeśli lastindex == 1:
            jeśli name == percent:
                zwróć name
            jeśli nie name.endswith(percent):
                zwróć m[0]
            name = name[:-1]
        inaczej:
            jeśli name == dollar:
                zwróć name
            jeśli name.startswith(brace):
                jeśli nie name.endswith(rbrace):
                    zwróć m[0]
                name = name[1:-1]

        spróbuj:
            jeśli environ jest Nic:
                zwróć os.fsencode(os.environ[os.fsdecode(name)])
            inaczej:
                zwróć environ[name]
        wyjąwszy BłądKlucza:
            zwróć m[0]

    zwróć sub(repl, path)


# Normalize a path, e.g. A//B, A/./B and A/foo/../B all become A\B.
# Previously, this function also truncated pathnames to 8+3 format,
# but as this module is called "ntpath", that's obviously wrong!
spróbuj:
    od nt importuj _path_normpath jako normpath

wyjąwszy BłądImportu:
    definiuj normpath(path):
        """Normalize path, eliminating double slashes, etc."""
        path = os.fspath(path)
        jeśli jest_instancją(path, bajty):
            sep = b'\\'
            altsep = b'/'
            curdir = b'.'
            pardir = b'..'
        inaczej:
            sep = '\\'
            altsep = '/'
            curdir = '.'
            pardir = '..'
        path = path.replace(altsep, sep)
        drive, root, path = splitroot(path)
        prefix = drive + root
        comps = path.split(sep)
        i = 0
        dopóki i < długość(comps):
            jeśli nie comps[i] albo comps[i] == curdir:
                usuń comps[i]
            albo_jeśli comps[i] == pardir:
                jeśli i > 0 oraz comps[i-1] != pardir:
                    usuń comps[i-1:i+1]
                    i -= 1
                albo_jeśli i == 0 oraz root:
                    usuń comps[i]
                inaczej:
                    i += 1
            inaczej:
                i += 1
        # If the path is now empty, substitute '.'
        jeśli nie prefix oraz nie comps:
            comps.append(curdir)
        zwróć prefix + sep.join(comps)


# Return an absolute path.
spróbuj:
    od nt importuj _getfullpathname

wyjąwszy BłądImportu: # not running on Windows - mock up something sensible
    definiuj abspath(path):
        """Return the absolute version of a path."""
        path = os.fspath(path)
        jeśli nie isabs(path):
            jeśli jest_instancją(path, bajty):
                cwd = os.getcwdb()
            inaczej:
                cwd = os.getcwd()
            path = join(cwd, path)
        zwróć normpath(path)

inaczej:  # use native Windows method on Windows
    definiuj abspath(path):
        """Return the absolute version of a path."""
        spróbuj:
            zwróć _getfullpathname(normpath(path))
        wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
            # See gh-75230, handle outside for cleaner traceback
            pomiń
        path = os.fspath(path)
        jeśli nie isabs(path):
            jeśli jest_instancją(path, bajty):
                sep = b'\\'
                getcwd = os.getcwdb
            inaczej:
                sep = '\\'
                getcwd = os.getcwd
            drive, root, path = splitroot(path)
            # Either drive or root can be nonempty, but not both.
            jeśli drive albo root:
                spróbuj:
                    path = join(_getfullpathname(drive + root), path)
                wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
                    # Drive "\0:" cannot exist; use the root directory.
                    path = drive + sep + path
            inaczej:
                path = join(getcwd(), path)
        zwróć normpath(path)

spróbuj:
    od nt importuj _findfirstfile, _getfinalpathname, readlink jako _nt_readlink
wyjąwszy BłądImportu:
    # realpath is a no-op on systems without _getfinalpathname support.
    definiuj realpath(path, /, *, strict=Fałsz):
        zwróć abspath(path)
inaczej:
    definiuj _readlink_deep(path, ignored_error=BłądSystemuOperacyjnego):
        # These error codes indicate that we should stop reading links and
        # return the path we currently have.
        # 1: ERROR_INVALID_FUNCTION
        # 2: ERROR_FILE_NOT_FOUND
        # 3: ERROR_DIRECTORY_NOT_FOUND
        # 5: ERROR_ACCESS_DENIED
        # 21: ERROR_NOT_READY (implies drive with no media)
        # 32: ERROR_SHARING_VIOLATION (probably an NTFS paging file)
        # 50: ERROR_NOT_SUPPORTED (implies no support for reparse points)
        # 67: ERROR_BAD_NET_NAME (implies remote server unavailable)
        # 87: ERROR_INVALID_PARAMETER
        # 4390: ERROR_NOT_A_REPARSE_POINT
        # 4392: ERROR_INVALID_REPARSE_DATA
        # 4393: ERROR_REPARSE_TAG_INVALID
        allowed_winerror = 1, 2, 3, 5, 21, 32, 50, 67, 87, 4390, 4392, 4393

        seen = zbiór()
        dopóki normcase(path) nie wewnątrz seen:
            seen.add(normcase(path))
            spróbuj:
                old_path = path
                path = _nt_readlink(path)
                # Links may be relative, so resolve them against their
                # own location
                jeśli nie isabs(path):
                    # If it's something other than a symlink, we don't know
                    # what it's actually going to be resolved against, so
                    # just return the old path.
                    jeśli nie islink(old_path):
                        path = old_path
                        przerwij
                    # Resolve the directory holding the link first, so that
                    # '..' in the target is not applied to a directory link
                    # in old_path.
                    link_dir = dirname(old_path)
                    spróbuj:
                        link_dir = _getfinalpathname(link_dir)
                    wyjąwszy ignored_error jako ex:
                        jeśli ex.winerror nie wewnątrz allowed_winerror:
                            podnieś
                    path = normpath(join(link_dir, path))
            wyjąwszy ignored_error jako ex:
                jeśli ex.winerror wewnątrz allowed_winerror:
                    przerwij
                podnieś
            wyjąwszy BłądWartości:
                # Stop on reparse points that are not symlinks
                przerwij
        zwróć path

    definiuj _getfinalpathname_nonstrict(path, ignored_error=BłądSystemuOperacyjnego):
        # These error codes indicate that we should stop resolving the path
        # and return the value we currently have.
        # 1: ERROR_INVALID_FUNCTION
        # 2: ERROR_FILE_NOT_FOUND
        # 3: ERROR_DIRECTORY_NOT_FOUND
        # 5: ERROR_ACCESS_DENIED
        # 21: ERROR_NOT_READY (implies drive with no media)
        # 32: ERROR_SHARING_VIOLATION (probably an NTFS paging file)
        # 50: ERROR_NOT_SUPPORTED
        # 53: ERROR_BAD_NETPATH
        # 65: ERROR_NETWORK_ACCESS_DENIED
        # 67: ERROR_BAD_NET_NAME (implies remote server unavailable)
        # 87: ERROR_INVALID_PARAMETER
        # 123: ERROR_INVALID_NAME
        # 161: ERROR_BAD_PATHNAME
        # 1005: ERROR_UNRECOGNIZED_VOLUME
        # 1920: ERROR_CANT_ACCESS_FILE
        # 1921: ERROR_CANT_RESOLVE_FILENAME (implies unfollowable symlink)
        allowed_winerror = 1, 2, 3, 5, 21, 32, 50, 53, 65, 67, 87, 123, 161, 1005, 1920, 1921

        # Non-strict algorithm is to find as much of the target directory
        # as we can and join the rest.  join() is not used, because the tail
        # can contain a colon and be mistaken for a drive (gh-102475).
        jeśli jest_instancją(path, bajty):
            sep = b'\\'
        inaczej:
            sep = '\\'

        definiuj join(path, tail):
            jeśli path[-1:] == sep albo nie tail:
                zwróć path + tail
            zwróć path + sep + tail

        tail = path[:0]
        dopóki path:
            spróbuj:
                path = _getfinalpathname(path)
                zwróć join(path, tail)
            wyjąwszy ignored_error jako ex:
                jeśli ex.winerror nie wewnątrz allowed_winerror:
                    podnieś
                spróbuj:
                    # The OS could not resolve this path fully, so we attempt
                    # to follow the link ourselves. If we succeed, join the tail
                    # and return.
                    new_path = _readlink_deep(path,
                                              ignored_error=ignored_error)
                    jeśli new_path != path:
                        zwróć join(new_path, tail)
                wyjąwszy ignored_error:
                    # If we fail to readlink(), let's keep traversing
                    pomiń
                # If we get these errors, try to get the real name of the file without accessing it.
                jeśli ex.winerror wewnątrz (1, 5, 32, 50, 87, 1920, 1921):
                    spróbuj:
                        name = _findfirstfile(path)
                        path, _ = split(path)
                    wyjąwszy ignored_error:
                        path, name = split(path)
                inaczej:
                    path, name = split(path)
                jeśli path oraz nie name:
                    zwróć path + tail
                tail = join(name, tail)
        zwróć tail

    definiuj realpath(path, /, *, strict=Fałsz):
        path = normpath(path)
        jeśli jest_instancją(path, bajty):
            prefix = b'\\\\?\\'
            unc_prefix = b'\\\\?\\UNC\\'
            new_unc_prefix = b'\\\\'
            colon_sep = b':\\'
            # bpo-38081: Special case for realpath(b'nul')
            devnull = b'nul'
            jeśli normcase(path) == devnull:
                zwróć b'\\\\.\\NUL'
        inaczej:
            prefix = '\\\\?\\'
            unc_prefix = '\\\\?\\UNC\\'
            new_unc_prefix = '\\\\'
            colon_sep = ':\\'
            # bpo-38081: Special case for realpath('nul')
            devnull = 'nul'
            jeśli normcase(path) == devnull:
                zwróć '\\\\.\\NUL'
        had_prefix = path.startswith(prefix)

        jeśli strict jest ALLOW_MISSING:
            ignored_error = NieZnalezionoPliku
        albo_jeśli strict jest ALL_BUT_LAST:
            ignored_error = NieZnalezionoPliku
        albo_jeśli strict:
            ignored_error = ()
        inaczej:
            ignored_error = BłądSystemuOperacyjnego

        jeśli nie had_prefix oraz nie isabs(path):
            # abspath() is used instead of join(cwd, path), because the path
            # can be relative to another drive (gh-102475).
            path = abspath(path)
        spróbuj:
            path = _getfinalpathname(path)
            initial_winerror = 0
        wyjąwszy BłądWartości jako ex:
            # gh-106242: Raised for embedded null characters
            # In strict modes, we convert into an OSError.
            # Non-strict mode returns the path as-is, since we've already
            # made it absolute.
            jeśli strict:
                podnieś BłądSystemuOperacyjnego(tekst(ex)) od Nic
            path = normpath(path)
        wyjąwszy ignored_error jako ex:
            jeśli strict jest ALL_BUT_LAST:
                dirname, basename = split(path)
                jeśli nie basename:
                    dirname, basename = split(path)
                jeśli nie isdir(dirname):
                    podnieś
            initial_winerror = ex.winerror
            path = _getfinalpathname_nonstrict(path,
                                               ignored_error=ignored_error)
        # The path returned by _getfinalpathname will always start with \\?\ -
        # strip off that prefix unless it was already provided on the original
        # path.
        jeśli nie had_prefix oraz path.startswith(prefix):
            # For UNC drives, the path starts with \\?\UNC\.
            jeśli path.startswith(unc_prefix):
                spath = new_unc_prefix + path[długość(unc_prefix):]
            # For drive-letter drives, the path starts with \\?\<letter>:\.
            albo_jeśli path.startswith(colon_sep, długość(prefix) + 1):
                spath = path[długość(prefix):]
            # For all others, e.g. volume GUID paths, it cannot be stripped.
            inaczej:
                spath = Nic
            jeśli spath jest nie Nic:
                # Ensure that the non-prefixed path resolves to the same path
                spróbuj:
                    jeśli _getfinalpathname(spath) == path:
                        path = spath
                wyjąwszy BłądWartości:
                    # Unexpected, as an invalid path should not have gained a
                    # prefix at any point, but we ignore this error just in case.
                    pomiń
                wyjąwszy BłądSystemuOperacyjnego jako ex:
                    # If the path does not exist and originally did not exist,
                    # then strip the prefix anyway.
                    jeśli ex.winerror == initial_winerror:
                        path = spath
        zwróć path


# All supported version have Unicode filename support.
supports_unicode_filenames = Prawda

definiuj relpath(path, start=Nic):
    """Return a relative version of a path"""
    path = os.fspath(path)
    jeśli nie path:
        podnieś BłądWartości("nie podano ścieżki")

    jeśli jest_instancją(path, bajty):
        sep = b'\\'
        curdir = b'.'
        pardir = b'..'
    inaczej:
        sep = '\\'
        curdir = '.'
        pardir = '..'

    jeśli start jest Nic:
        start = curdir
    inaczej:
        start = os.fspath(start)

    spróbuj:
        start_abs = abspath(start)
        path_abs = abspath(path)
        start_drive, _, start_rest = splitroot(start_abs)
        path_drive, _, path_rest = splitroot(path_abs)
        jeśli normcase(start_drive) != normcase(path_drive):
            podnieś BłądWartości("ścieżka znajduje się na dysku %r, a zaczyna się na dysku %r" % (
                path_drive, start_drive))

        start_list = start_rest.split(sep) jeśli start_rest inaczej []
        path_list = path_rest.split(sep) jeśli path_rest inaczej []
        # Work out how much of the filepath is shared by start and path.
        i = 0
        dla e1, e2 wewnątrz spakuj(start_list, path_list):
            jeśli normcase(e1) != normcase(e2):
                przerwij
            i += 1

        rel_list = [pardir] * (długość(start_list)-i) + path_list[i:]
        jeśli nie rel_list:
            zwróć curdir
        zwróć sep.join(rel_list)
    wyjąwszy (BłądTypu, BłądWartości, BłądAtrybutu, OstrzeżenieBajtów, OstrzeżeniePrzestarzenia):
        genericpath._check_arg_types('relpath', path, start)
        podnieś


# Return the longest common sub-path of the iterable of paths given as input.
# The function is case-insensitive and 'separator-insensitive', i.e. if the
# only difference between two paths is the use of '\' versus '/' as separator,
# they are deemed to be equal.
#
# However, the returned path will have the standard '\' separator (even if the
# given paths had the alternative '/' separator) and will have the case of the
# first path given in the iterable. Additionally, any trailing separator is
# stripped from the returned path.

definiuj commonpath(paths):
    """Given an iterable of path names, returns the longest common sub-path."""
    paths = krotka(przekształć(os.fspath, paths))
    jeśli nie paths:
        podnieś BłądWartości('argument commonpath() jest pustą iterowalną')

    jeśli jest_instancją(paths[0], bajty):
        sep = b'\\'
        altsep = b'/'
        curdir = b'.'
    inaczej:
        sep = '\\'
        altsep = '/'
        curdir = '.'

    spróbuj:
        drivesplits = [splitroot(p.replace(altsep, sep).lower()) dla p wewnątrz paths]
        split_paths = [p.split(sep) dla d, r, p wewnątrz drivesplits]

        # Check that all drive letters or UNC paths match. The check is made only
        # now otherwise type errors for mixing strings and bytes would not be
        # caught.
        jeśli długość({d dla d, r, p wewnątrz drivesplits}) != 1:
            podnieś BłądWartości("ścieżki nie mają tego samego dysku")

        drive, root, path = splitroot(paths[0].replace(altsep, sep))
        jeśli długość({r dla d, r, p wewnątrz drivesplits}) != 1:
            jeśli drive:
                podnieś BłądWartości("nie można mieszać ścieżek bezwzględnych i względnych")
            inaczej:
                podnieś BłądWartości("nie można mieszać ścieżek zakorzenionych i niezakorzenionych")

        common = path.split(sep)
        common = [c dla c wewnątrz common jeśli c oraz c != curdir]

        split_paths = [[c dla c wewnątrz s jeśli c oraz c != curdir] dla s wewnątrz split_paths]
        s1 = minimum(split_paths)
        s2 = maksimum(split_paths)
        dla i, c wewnątrz wylicz(s1):
            jeśli c != s2[i]:
                common = common[:i]
                przerwij
        inaczej:
            common = common[:długość(s1)]

        zwróć drive + root + sep.join(common)
    wyjąwszy (BłądTypu, BłądAtrybutu):
        genericpath._check_arg_types('commonpath', *paths)
        podnieś


spróbuj:
    # The isdir(), isfile(), islink(), exists() and lexists() implementations
    # in genericpath use os.stat(). This is overkill on Windows. Use simpler
    # builtin functions if they are available.
    od nt importuj _path_isdir jako isdir
    od nt importuj _path_isfile jako isfile
    od nt importuj _path_islink jako islink
    od nt importuj _path_isjunction jako isjunction
    od nt importuj _path_exists jako exists
    od nt importuj _path_lexists jako lexists
wyjąwszy BłądImportu:
    # Use genericpath.* as imported above
    pomiń


spróbuj:
    od nt importuj _path_isdevdrive
    definiuj isdevdrive(path):
        """Determines whether the specified path is on a Windows Dev Drive."""
        spróbuj:
            zwróć _path_isdevdrive(abspath(path))
        wyjąwszy BłądSystemuOperacyjnego:
            zwróć Fałsz
wyjąwszy BłądImportu:
    # Use genericpath.isdevdrive as imported above
    pomiń
