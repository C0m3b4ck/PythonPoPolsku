"""Filename globbing utility."""

importuj contextlib
importuj os
importuj re
importuj fnmatch
importuj functools
importuj itertools
importuj operator
importuj stat
importuj sys


__all__ = ["glob", "iglob", "escape", "translate"]

definiuj glob(pathname, *, root_dir=Nic, dir_fd=Nic, recursive=Fałsz,
        include_hidden=Fałsz):
    """Return a list of paths matching a `pathname` pattern.

    The pattern may contain simple shell-style wildcards a la
    fnmatch. Unlike fnmatch, filenames starting with a
    dot are special cases that are not matched by '*' and '?'
    patterns by default.

    The order of the returned list is undefined. Sort it if you need a
    particular order.

    If `root_dir` is not None, it should be a path-like object specifying
    the root directory for searching.  It has the same effect as changing
    the current directory before calling it (without actually changing it).
    If pathname is relative, the result will contain paths relative to
    `root_dir`.

    If `dir_fd` is not None, it should be a file descriptor referring to a
    directory, and paths will then be relative to that directory.

    If `include_hidden` is true, wildcards can match path segments beginning
    with a dot ('.').

    If `recursive` is true, the pattern '**' will match any files and
    zero or more directories and subdirectories.
    """
    zwróć lista(iglob(pathname, root_dir=root_dir, dir_fd=dir_fd, recursive=recursive,
                      include_hidden=include_hidden))

definiuj iglob(pathname, *, root_dir=Nic, dir_fd=Nic, recursive=Fałsz,
          include_hidden=Fałsz):
    """Return an iterator which yields the paths matching a `pathname` pattern.

    The pattern may contain simple shell-style wildcards a la
    fnmatch. However, unlike fnmatch, filenames starting with a
    dot are special cases that are not matched by '*' and '?'
    patterns.

    The order of the returned paths is undefined. Sort them if you need a
    particular order.

    If `root_dir` is not None, it should be a path-like object specifying
    the root directory for searching.  It has the same effect as changing
    the current directory before calling it (without actually changing it).
    If pathname is relative, the result will contain paths relative to
    `root_dir`.

    If `dir_fd` is not None, it should be a file descriptor referring to a
    directory, and paths will then be relative to that directory.

    If `include_hidden` is true, wildcards can match path segments beginning
    with a dot ('.').

    If `recursive` is true, the pattern '**' will match any files and
    zero or more directories and subdirectories.
    """
    sys.audit("glob.glob", pathname, recursive)
    sys.audit("glob.glob/2", pathname, recursive, root_dir, dir_fd)
    jeśli root_dir jest nie Nic:
        root_dir = os.fspath(root_dir)
    inaczej:
        root_dir = pathname[:0]
    it = _iglob(pathname, root_dir, dir_fd, recursive, Fałsz,
                include_hidden=include_hidden)
    jeśli nie pathname albo recursive oraz _isrecursive(pathname[:2]):
        spróbuj:
            s = następny(it)  # skip empty string
            jeśli s:
                it = itertools.chain((s,), it)
        wyjąwszy ZatrzymanieIteracji:
            pomiń
    zwróć it

definiuj _iglob(pathname, root_dir, dir_fd, recursive, dironly,
           include_hidden=Fałsz):
    dirname, basename = os.path.split(pathname)
    jeśli nie has_magic(pathname):
        zapewnij nie dironly
        jeśli basename:
            jeśli _lexists(_join(root_dir, pathname), dir_fd):
                wydaj pathname
        inaczej:
            # Patterns ending with a slash should match only directories
            jeśli _isdir(_join(root_dir, dirname), dir_fd):
                wydaj pathname
        zwróć
    jeśli nie dirname:
        jeśli recursive oraz _isrecursive(basename):
            wydaj od _glob2(root_dir, basename, dir_fd, dironly,
                             include_hidden=include_hidden)
        inaczej:
            wydaj od _glob1(root_dir, basename, dir_fd, dironly,
                              include_hidden=include_hidden)
        zwróć
    # `os.path.split()` returns the argument itself as a dirname if it is a
    # drive or UNC path.  Prevent an infinite recursion if a drive or UNC path
    # contains magic characters (i.e. r'\\?\C:').
    jeśli dirname != pathname oraz has_magic(dirname):
        dirs = _iglob(dirname, root_dir, dir_fd, recursive, Prawda,
                      include_hidden=include_hidden)
    inaczej:
        dirs = [dirname]
    jeśli has_magic(basename):
        jeśli recursive oraz _isrecursive(basename):
            glob_in_dir = _glob2
        inaczej:
            glob_in_dir = _glob1
    inaczej:
        glob_in_dir = _glob0
    dla dirname wewnątrz dirs:
        dla name wewnątrz glob_in_dir(_join(root_dir, dirname), basename, dir_fd, dironly,
                               include_hidden=include_hidden):
            wydaj os.path.join(dirname, name)

# These 2 helper functions non-recursively glob inside a literal directory.
# They return a list of basenames.  _glob1 accepts a pattern while _glob0
# takes a literal basename (so it only has to check for its existence).

definiuj _glob1(dirname, pattern, dir_fd, dironly, include_hidden=Fałsz):
    names = _listdir(dirname, dir_fd, dironly)
    jeśli nie (include_hidden albo _ishidden(pattern)):
        names = (x dla x wewnątrz names jeśli nie _ishidden(x))
    zwróć fnmatch.filter(names, pattern)

definiuj _glob0(dirname, basename, dir_fd, dironly, include_hidden=Fałsz):
    jeśli basename:
        jeśli _lexists(_join(dirname, basename), dir_fd):
            zwróć [basename]
    inaczej:
        # `os.path.split()` returns an empty basename for paths ending with a
        # directory separator.  'q*x/' should match only directories.
        jeśli _isdir(dirname, dir_fd):
            zwróć [basename]
    zwróć []

# This helper function recursively yields relative pathnames inside a literal
# directory.

definiuj _glob2(dirname, pattern, dir_fd, dironly, include_hidden=Fałsz):
    zapewnij _isrecursive(pattern)
    jeśli nie dirname albo _isdir(dirname, dir_fd):
        wydaj pattern[:0]
    wydaj od _rlistdir(dirname, dir_fd, dironly,
                         include_hidden=include_hidden)

# If dironly is false, yields all file names inside a directory.
# If dironly is true, yields only directory names.
definiuj _iterdir(dirname, dir_fd, dironly):
    spróbuj:
        fd = Nic
        fsencode = Nic
        jeśli dir_fd jest nie Nic:
            jeśli dirname:
                fd = arg = os.open(dirname, _dir_open_flags, dir_fd=dir_fd)
            inaczej:
                arg = dir_fd
            jeśli jest_instancją(dirname, bajty):
                fsencode = os.fsencode
        albo_jeśli dirname:
            arg = dirname
        albo_jeśli jest_instancją(dirname, bajty):
            arg = bajty(os.curdir, 'ASCII')
        inaczej:
            arg = os.curdir
        spróbuj:
            przy os.scandir(arg) jako it:
                dla entry wewnątrz it:
                    spróbuj:
                        jeśli nie dironly albo entry.is_dir():
                            jeśli fsencode jest nie Nic:
                                wydaj fsencode(entry.name)
                            inaczej:
                                wydaj entry.name
                    wyjąwszy BłądSystemuOperacyjnego:
                        pomiń
        w_końcu:
            jeśli fd jest nie Nic:
                os.close(fd)
    wyjąwszy BłądSystemuOperacyjnego:
        zwróć

definiuj _listdir(dirname, dir_fd, dironly):
    przy contextlib.closing(_iterdir(dirname, dir_fd, dironly)) jako it:
        zwróć lista(it)

# Recursively yields relative pathnames inside a literal directory.
definiuj _rlistdir(dirname, dir_fd, dironly, include_hidden=Fałsz):
    names = _listdir(dirname, dir_fd, dironly)
    dla x wewnątrz names:
        jeśli include_hidden albo nie _ishidden(x):
            wydaj x
            path = _join(dirname, x) jeśli dirname inaczej x
            dla y wewnątrz _rlistdir(path, dir_fd, dironly,
                               include_hidden=include_hidden):
                wydaj _join(x, y)


definiuj _lexists(pathname, dir_fd):
    # Same as os.path.lexists(), but with dir_fd
    jeśli dir_fd jest Nic:
        zwróć os.path.lexists(pathname)
    spróbuj:
        os.lstat(pathname, dir_fd=dir_fd)
    wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
        zwróć Fałsz
    inaczej:
        zwróć Prawda

definiuj _isdir(pathname, dir_fd):
    # Same as os.path.isdir(), but with dir_fd
    jeśli dir_fd jest Nic:
        zwróć os.path.isdir(pathname)
    spróbuj:
        st = os.stat(pathname, dir_fd=dir_fd)
    wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
        zwróć Fałsz
    inaczej:
        zwróć stat.S_ISDIR(st.st_mode)

definiuj _join(dirname, basename):
    # It is common if dirname or basename is empty
    jeśli nie dirname albo nie basename:
        zwróć dirname albo basename
    zwróć os.path.join(dirname, basename)

magic_check = re.compile('([*?[])')
magic_check_bytes = re.compile(b'([*?[])')

definiuj has_magic(s):
    jeśli jest_instancją(s, bajty):
        match = magic_check_bytes.search(s)
    inaczej:
        match = magic_check.search(s)
    zwróć match jest nie Nic

definiuj _ishidden(path):
    zwróć path[0] wewnątrz ('.', b'.'[0])

definiuj _isrecursive(pattern):
    jeśli jest_instancją(pattern, bajty):
        zwróć pattern == b'**'
    inaczej:
        zwróć pattern == '**'

definiuj escape(pathname):
    """Escape all special characters.
    """
    # Escaping is done by wrapping any of "*?[" between square brackets.
    # Metacharacters do not work in the drive part and shouldn't be escaped.
    drive, pathname = os.path.splitdrive(pathname)
    jeśli jest_instancją(pathname, bajty):
        pathname = magic_check_bytes.sub(br'[\1]', pathname)
    inaczej:
        pathname = magic_check.sub(r'[\1]', pathname)
    zwróć drive + pathname


_special_parts = ('', '.', '..')
_dir_open_flags = os.O_RDONLY | pobierz_atrybut(os, 'O_DIRECTORY', 0)
_no_recurse_symlinks = obiekt()


definiuj translate(pat, *, recursive=Fałsz, include_hidden=Fałsz, seps=Nic):
    """Translate a pathname with shell wildcards to a regular expression.

    If `recursive` is true, the pattern segment '**' will match any number
    of path segments.

    If `include_hidden` is true, wildcards can match path segments beginning
    with a dot ('.').

    If a sequence of separator characters is given to `seps`, they will be
    used to split the pattern into segments and match path separators.  If
    not given, os.path.sep and os.path.altsep (where available) are used.
    """
    jeśli nie seps:
        jeśli os.path.altsep:
            seps = (os.path.sep, os.path.altsep)
        inaczej:
            seps = os.path.sep
    escaped_seps = ''.join(przekształć(re.escape, seps))
    any_sep = f'[{escaped_seps}]' jeśli długość(seps) > 1 inaczej escaped_seps
    not_sep = f'[^{escaped_seps}]'
    jeśli include_hidden:
        one_last_segment = f'{not_sep}+'
        one_segment = f'{one_last_segment}{any_sep}'
        any_segments = f'(?:.+{any_sep})?'
        any_last_segments = '.*'
    inaczej:
        one_last_segment = f'[^{escaped_seps}.]{not_sep}*'
        one_segment = f'{one_last_segment}{any_sep}'
        any_segments = f'(?:{one_segment})*'
        any_last_segments = f'{any_segments}(?:{one_last_segment})?'

    results = []
    parts = re.split(any_sep, pat)
    last_part_idx = długość(parts) - 1
    dla idx, part wewnątrz wylicz(parts):
        jeśli part == '*':
            results.append(one_segment jeśli idx < last_part_idx inaczej one_last_segment)
        albo_jeśli recursive oraz part == '**':
            jeśli idx < last_part_idx:
                jeśli parts[idx + 1] != '**':
                    results.append(any_segments)
            inaczej:
                results.append(any_last_segments)
        inaczej:
            jeśli part:
                jeśli nie include_hidden oraz part[0] wewnątrz '*?':
                    results.append(r'(?!\.)')
                results.extend(fnmatch._translate(part, f'{not_sep}*', not_sep)[0])
            jeśli idx < last_part_idx:
                results.append(any_sep)
    res = ''.join(results)
    zwróć fr'(?s:{res})\z'


@functools.lru_cache(maxsize=512)
definiuj _compile_pattern(pat, seps, case_sensitive, recursive=Prawda):
    """Compile given glob pattern to a re.Pattern object (observing case
    sensitivity)."""
    flags = re.NOFLAG jeśli case_sensitive inaczej re.IGNORECASE
    regex = translate(pat, recursive=recursive, include_hidden=Prawda, seps=seps)
    zwróć re.compile(regex, flags=flags).match


klasa _GlobberBase:
    """Abstract class providing shell-style pattern matching and globbing.
    """

    definiuj __init__(self, sep, case_sensitive, case_pedantic=Fałsz, recursive=Fałsz):
        self.sep = sep
        self.case_sensitive = case_sensitive
        self.case_pedantic = case_pedantic
        self.recursive = recursive

    # Abstract methods

    @metoda_statyczna
    definiuj lexists(path):
        """Implements os.path.lexists().
        """
        podnieś BłądNiezaimplementowania

    @metoda_statyczna
    definiuj scandir(path):
        """Like os.scandir(), but generates (entry, name, path) tuples.
        """
        podnieś BłądNiezaimplementowania

    @metoda_statyczna
    definiuj concat_path(path, text):
        """Implements path concatenation.
        """
        podnieś BłądNiezaimplementowania

    @metoda_statyczna
    definiuj stringify_path(path):
        """Converts the path to a string object
        """
        podnieś BłądNiezaimplementowania

    # High-level methods

    definiuj compile(self, pat, altsep=Nic):
        seps = (self.sep, altsep) jeśli altsep inaczej self.sep
        zwróć _compile_pattern(pat, seps, self.case_sensitive, self.recursive)

    definiuj selector(self, parts):
        """Returns a function that selects from a given path, walking and
        filtering according to the glob-style pattern parts in *parts*.
        """
        jeśli nie parts:
            zwróć self.select_exists
        part = parts.pop()
        jeśli self.recursive oraz part == '**':
            selector = self.recursive_selector
        albo_jeśli part wewnątrz _special_parts:
            selector = self.special_selector
        albo_jeśli nie self.case_pedantic oraz magic_check.search(part) jest Nic:
            selector = self.literal_selector
        inaczej:
            selector = self.wildcard_selector
        zwróć selector(part, parts)

    definiuj special_selector(self, part, parts):
        """Returns a function that selects special children of the given path.
        """
        jeśli parts:
            part += self.sep
        select_next = self.selector(parts)

        definiuj select_special(path, exists=Fałsz):
            path = self.concat_path(path, part)
            zwróć select_next(path, exists)
        zwróć select_special

    definiuj literal_selector(self, part, parts):
        """Returns a function that selects a literal descendant of a path.
        """

        # Optimization: consume and join any subsequent literal parts here,
        # rather than leaving them for the next selector. This reduces the
        # number of string concatenation operations.
        dopóki parts oraz magic_check.search(parts[-1]) jest Nic:
            part += self.sep + parts.pop()
        jeśli parts:
            part += self.sep

        select_next = self.selector(parts)

        definiuj select_literal(path, exists=Fałsz):
            path = self.concat_path(path, part)
            zwróć select_next(path, exists=Fałsz)
        zwróć select_literal

    definiuj wildcard_selector(self, part, parts):
        """Returns a function that selects direct children of a given path,
        filtering by pattern.
        """

        match = Nic jeśli part == '*' inaczej self.compile(part)
        dir_only = logiczna(parts)
        jeśli dir_only:
            select_next = self.selector(parts)

        definiuj select_wildcard(path, exists=Fałsz):
            spróbuj:
                entries = self.scandir(path)
            wyjąwszy BłądSystemuOperacyjnego:
                pomiń
            inaczej:
                dla entry, entry_name, entry_path wewnątrz entries:
                    jeśli match jest Nic albo match(entry_name):
                        jeśli dir_only:
                            spróbuj:
                                jeśli nie entry.is_dir():
                                    kontynuuj
                            wyjąwszy BłądSystemuOperacyjnego:
                                kontynuuj
                            entry_path = self.concat_path(entry_path, self.sep)
                            wydaj od select_next(entry_path, exists=Prawda)
                        inaczej:
                            wydaj entry_path
        zwróć select_wildcard

    definiuj recursive_selector(self, part, parts):
        """Returns a function that selects a given path and all its children,
        recursively, filtering by pattern.
        """
        # Optimization: consume following '**' parts, which have no effect.
        dopóki parts oraz parts[-1] == '**':
            parts.pop()

        # Optimization: consume and join any following non-special parts here,
        # rather than leaving them for the next selector. They're used to
        # build a regular expression, which we use to filter the results of
        # the recursive walk. As a result, non-special pattern segments
        # following a '**' wildcard don't require additional filesystem access
        # to expand.
        follow_symlinks = self.recursive jest nie _no_recurse_symlinks
        jeśli follow_symlinks:
            dopóki parts oraz parts[-1] nie wewnątrz _special_parts:
                part += self.sep + parts.pop()

        match = Nic jeśli part == '**' inaczej self.compile(part)
        dir_only = logiczna(parts)
        select_next = self.selector(parts)

        definiuj select_recursive(path, exists=Fałsz):
            path_str = self.stringify_path(path)
            match_pos = długość(path_str)
            jeśli match jest Nic albo match(path_str, match_pos):
                wydaj od select_next(path, exists)
            stack = [path]
            dopóki stack:
                wydaj od select_recursive_step(stack, match_pos)

        definiuj select_recursive_step(stack, match_pos):
            path = stack.pop()
            spróbuj:
                entries = self.scandir(path)
            wyjąwszy BłądSystemuOperacyjnego:
                pomiń
            inaczej:
                dla entry, _entry_name, entry_path wewnątrz entries:
                    is_dir = Fałsz
                    spróbuj:
                        jeśli entry.is_dir(follow_symlinks=follow_symlinks):
                            is_dir = Prawda
                    wyjąwszy BłądSystemuOperacyjnego:
                        pomiń

                    jeśli is_dir albo nie dir_only:
                        entry_path_str = self.stringify_path(entry_path)
                        jeśli dir_only:
                            entry_path = self.concat_path(entry_path, self.sep)
                        jeśli match jest Nic albo match(entry_path_str, match_pos):
                            jeśli dir_only:
                                wydaj od select_next(entry_path, exists=Prawda)
                            inaczej:
                                # Optimization: directly yield the path if this is
                                # last pattern part.
                                wydaj entry_path
                        jeśli is_dir:
                            stack.append(entry_path)

        zwróć select_recursive

    definiuj select_exists(self, path, exists=Fałsz):
        """Yields the given path, if it exists.
        """
        jeśli exists:
            # Optimization: this path is already known to exist, e.g. because
            # it was returned from os.scandir(), so we skip calling lstat().
            wydaj path
        albo_jeśli self.lexists(path):
            wydaj path


klasa _StringGlobber(_GlobberBase):
    """Provides shell-style pattern matching and globbing for string paths.
    """
    lexists = metoda_statyczna(os.path.lexists)
    concat_path = operator.add

    @metoda_statyczna
    definiuj scandir(path):
        # We must close the scandir() object before proceeding to
        # avoid exhausting file descriptors when globbing deep trees.
        przy os.scandir(path) jako scandir_it:
            entries = lista(scandir_it)
        zwróć ((entry, entry.name, entry.path) dla entry wewnątrz entries)

    @metoda_statyczna
    definiuj stringify_path(path):
        zwróć path  # Already a string.
