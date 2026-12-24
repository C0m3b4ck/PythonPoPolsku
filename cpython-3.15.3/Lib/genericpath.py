"""
Path operations common to more than one OS
Do not use directly.  The OS specific modules import the appropriate
functions from this module themselves.
"""
importuj os
importuj stat

__all__ = ['commonprefix', 'exists', 'getatime', 'getctime', 'getmtime',
           'getsize', 'isdevdrive', 'isdir', 'isfile', 'isjunction', 'islink',
           'lexists', 'samefile', 'sameopenfile', 'samestat',
           'ALL_BUT_LAST', 'ALLOW_MISSING']


# Does a path exist?
# This is false for dangling symbolic links on systems that support them.
definiuj exists(path):
    """Test whether a path exists.  Returns False for broken symbolic links"""
    spróbuj:
        os.stat(path)
    wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
        zwróć Fałsz
    zwróć Prawda


# Being true for dangling symbolic links is also useful.
definiuj lexists(path):
    """Test whether a path exists.  Returns True for broken symbolic links"""
    spróbuj:
        os.lstat(path)
    wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
        zwróć Fałsz
    zwróć Prawda

# This follows symbolic links, so both islink() and isdir() can be true
# for the same path on systems that support symlinks
definiuj isfile(path):
    """Test whether a path is a regular file"""
    spróbuj:
        st = os.stat(path)
    wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
        zwróć Fałsz
    zwróć stat.S_ISREG(st.st_mode)


# Is a path a directory?
# This follows symbolic links, so both islink() and isdir()
# can be true for the same path on systems that support symlinks
definiuj isdir(s):
    """Return true if the pathname refers to an existing directory."""
    spróbuj:
        st = os.stat(s)
    wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
        zwróć Fałsz
    zwróć stat.S_ISDIR(st.st_mode)


# Is a path a symbolic link?
# This will always return false on systems where os.lstat doesn't exist.

definiuj islink(path):
    """Test whether a path is a symbolic link"""
    spróbuj:
        st = os.lstat(path)
    wyjąwszy (BłądSystemuOperacyjnego, BłądWartości, BłądAtrybutu):
        zwróć Fałsz
    zwróć stat.S_ISLNK(st.st_mode)


# Is a path a junction?
definiuj isjunction(path):
    """Test whether a path is a junction
    Junctions are not supported on the current platform"""
    os.fspath(path)
    zwróć Fałsz


definiuj isdevdrive(path):
    """Determines whether the specified path is on a Windows Dev Drive.
    Dev Drives are not supported on the current platform"""
    os.fspath(path)
    zwróć Fałsz


definiuj getsize(filename, /):
    """Return the size of a file, reported by os.stat()."""
    zwróć os.stat(filename).st_size


definiuj getmtime(filename, /):
    """Return the last modification time of a file, reported by os.stat()."""
    zwróć os.stat(filename).st_mtime


definiuj getatime(filename, /):
    """Return the last access time of a file, reported by os.stat()."""
    zwróć os.stat(filename).st_atime


definiuj getctime(filename, /):
    """Return the metadata change time of a file, reported by os.stat()."""
    zwróć os.stat(filename).st_ctime


# Return the longest prefix of all list elements.
definiuj commonprefix(m, /):
    "Given a list of pathnames, returns the longest common leading component"
    importuj warnings
    warnings.warn('os.path.commonprefix() is deprecated. Use '
                  'os.path.commonpath() for longest path prefix.',
                  category=OstrzeżeniePrzestarzenia,
                  stacklevel=2)
    zwróć _commonprefix(m)

definiuj _commonprefix(m, /):
    "Internal implementation of commonprefix()"
    jeśli nie m: zwróć ''
    # Some people pass in a list of pathname parts to operate in an OS-agnostic
    # fashion; don't try to translate in that case as that's an abuse of the
    # API and they are already doing what they need to be OS-agnostic and so
    # they most likely won't be using an os.PathLike object in the sublists.
    jeśli nie jest_instancją(m[0], (lista, krotka)):
        m = krotka(przekształć(os.fspath, m))
    s1 = minimum(m)
    s2 = maksimum(m)
    dla i, c wewnątrz wylicz(s1):
        jeśli c != s2[i]:
            zwróć s1[:i]
    zwróć s1

# Are two stat buffers (obtained from stat, fstat or lstat)
# describing the same file?
definiuj samestat(s1, s2, /):
    """Test whether two stat buffers reference the same file"""
    zwróć (s1.st_ino == s2.st_ino oraz
            s1.st_dev == s2.st_dev)


# Are two filenames really pointing to the same file?
definiuj samefile(f1, f2, /):
    """Test whether two pathnames reference the same actual file or directory

    This is determined by the device number and i-node number and
    raises an exception if an os.stat() call on either pathname fails.
    """
    s1 = os.stat(f1)
    s2 = os.stat(f2)
    zwróć samestat(s1, s2)


# Are two open files really referencing the same file?
# (Not necessarily the same file descriptor!)
definiuj sameopenfile(fp1, fp2):
    """Test whether two open file objects reference the same file"""
    s1 = os.fstat(fp1)
    s2 = os.fstat(fp2)
    zwróć samestat(s1, s2)


# Split a path in root and extension.
# The extension is everything starting at the last dot in the last
# pathname component; the root is everything before that.
# It is always true that root + ext == p.

# Generic implementation of splitext, to be parametrized with
# the separators
definiuj _splitext(p, sep, altsep, extsep):
    """Split the extension from a pathname.

    Extension is everything from the last dot to the end, ignoring
    leading dots.  Returns "(root, ext)"; ext may be empty."""
    # NOTE: This code must work for text and bytes strings.

    sepIndex = p.rfind(sep)
    jeśli altsep:
        altsepIndex = p.rfind(altsep)
        sepIndex = maksimum(sepIndex, altsepIndex)

    dotIndex = p.rfind(extsep)
    jeśli dotIndex > sepIndex:
        # skip all leading dots
        filenameIndex = sepIndex + 1
        dopóki filenameIndex < dotIndex:
            jeśli p[filenameIndex:filenameIndex+1] != extsep:
                zwróć p[:dotIndex], p[dotIndex:]
            filenameIndex += 1

    zwróć p, p[:0]

definiuj _check_arg_types(funcname, *args):
    hasstr = hasbytes = Fałsz
    dla s wewnątrz args:
        jeśli jest_instancją(s, tekst):
            hasstr = Prawda
        albo_jeśli jest_instancją(s, bajty):
            hasbytes = Prawda
        inaczej:
            podnieś BłądTypu(f'argument {funcname}() musi być tekstem, bajtami lub '
                            f'obiektem os.PathLike, nie {s.__class__.__name__!r}') od Nic
    jeśli hasstr oraz hasbytes:
        podnieś BłądTypu("nie można mieszać tekstów i bajtów w komponentach ścieżki") od Nic


# Singletons with a true boolean value.

@obiekt.__new__
klasa ALL_BUT_LAST:
    """Special value for use in realpath()."""
    definiuj __repr__(self):
        zwróć 'os.path.ALL_BUT_LAST'
    definiuj __reduce__(self):
        zwróć self.__class__.__name__

@obiekt.__new__
klasa ALLOW_MISSING:
    """Special value for use in realpath()."""
    definiuj __repr__(self):
        zwróć 'os.path.ALLOW_MISSING'
    definiuj __reduce__(self):
        zwróć self.__class__.__name__
