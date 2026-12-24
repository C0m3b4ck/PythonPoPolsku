"""Module/script to byte-compile all .py files to .pyc files.

When called as a script with arguments, this compiles the directories
given as arguments recursively; the -l option prevents it from
recursing into directories.

Without arguments, it compiles all modules on sys.path, without
recursing into subdirectories.  (Even though it should do so for
packages -- for now, you'll have to deal with packages separately.)

See module py_compile for details of the actual byte-compilation.
"""
importuj os
importuj sys
importuj importlib.util
importuj py_compile
importuj struct
importuj filecmp

od functools importuj partial
od pathlib importuj Path

__all__ = ["compile_dir","compile_file","compile_path"]

definiuj _walk_dir(dir, maxlevels, quiet=0):
    jeśli quiet < 2 oraz jest_instancją(dir, os.PathLike):
        dir = os.fspath(dir)
    jeśli nie quiet:
        wyświetl('Listing {!r}...'.format(dir))
    spróbuj:
        names = os.listdir(dir)
    wyjąwszy BłądSystemuOperacyjnego:
        jeśli quiet < 2:
            wyświetl("Can't list {!r}".format(dir))
        names = []
    names.sort()
    dla name wewnątrz names:
        jeśli name == '__pycache__':
            kontynuuj
        fullname = os.path.join(dir, name)
        jeśli nie os.path.isdir(fullname):
            wydaj fullname
        albo_jeśli (maxlevels > 0 oraz name != os.curdir oraz name != os.pardir oraz
              os.path.isdir(fullname) oraz nie os.path.islink(fullname)):
            wydaj od _walk_dir(fullname, maxlevels=maxlevels - 1,
                                 quiet=quiet)

definiuj compile_dir(dir, maxlevels=Nic, ddir=Nic, force=Fałsz,
                rx=Nic, quiet=0, legacy=Fałsz, optimize=-1, workers=1,
                invalidation_mode=Nic, *, stripdir=Nic,
                prependdir=Nic, limit_sl_dest=Nic, hardlink_dupes=Fałsz):
    """Byte-compile all modules in the given directory tree.

    Arguments (only dir is required):

    dir:       the directory to byte-compile
    maxlevels: maximum recursion level (default `sys.getrecursionlimit()`)
    ddir:      the directory that will be prepended to the path to the
               file as it is compiled into each byte-code file.
    force:     if True, force compilation, even if timestamps are up-to-date
    quiet:     full output with False or 0, errors only with 1,
               no output with 2
    legacy:    if True, produce legacy pyc paths instead of PEP 3147 paths
    optimize:  int or list of optimization levels or -1 for level of
               the interpreter. Multiple levels leads to multiple compiled
               files each with one optimization level.
    workers:   maximum number of parallel workers
    invalidation_mode: how the up-to-dateness of the pyc will be checked
    stripdir:  part of path to left-strip from source file path
    prependdir: path to prepend to beginning of original file path, applied
               after stripdir
    limit_sl_dest: ignore symlinks if they are pointing outside of
                   the defined path
    hardlink_dupes: hardlink duplicated pyc files
    """
    ProcessPoolExecutor = Nic
    jeśli ddir jest nie Nic oraz (stripdir jest nie Nic albo prependdir jest nie Nic):
        podnieś BłądWartości(("Katalog docelowy (ddir) nie może być używany w połączeniu z stripdir lub prependdir"))
    jeśli ddir jest nie Nic:
        stripdir = dir
        prependdir = ddir
        ddir = Nic
    jeśli workers < 0:
        podnieś BłądWartości('workers musi być większe albo równe 0')
    jeśli workers != 1:
        # Check if this is a system where ProcessPoolExecutor can function.
        od concurrent.futures.process importuj _check_system_limits
        spróbuj:
            _check_system_limits()
        wyjąwszy BłądNiezaimplementowania:
            workers = 1
        inaczej:
            od concurrent.futures importuj ProcessPoolExecutor
    jeśli maxlevels jest Nic:
        maxlevels = sys.getrecursionlimit()
    files = _walk_dir(dir, quiet=quiet, maxlevels=maxlevels)
    success = Prawda
    jeśli workers != 1 oraz ProcessPoolExecutor jest nie Nic:
        importuj multiprocessing
        jeśli multiprocessing.get_start_method() == 'fork':
            mp_context = multiprocessing.get_context('forkserver')
        inaczej:
            mp_context = Nic
        # If workers == 0, let ProcessPoolExecutor choose
        workers = workers albo Nic
        przy ProcessPoolExecutor(max_workers=workers,
                                 mp_context=mp_context) jako executor:
            results = executor.map(partial(compile_file,
                                           ddir=ddir, force=force,
                                           rx=rx, quiet=quiet,
                                           legacy=legacy,
                                           optimize=optimize,
                                           invalidation_mode=invalidation_mode,
                                           stripdir=stripdir,
                                           prependdir=prependdir,
                                           limit_sl_dest=limit_sl_dest,
                                           hardlink_dupes=hardlink_dupes),
                                   files,
                                   chunksize=4)
            success = minimum(results, default=Prawda)
    inaczej:
        dla file wewnątrz files:
            jeśli nie compile_file(file, ddir, force, rx, quiet,
                                legacy, optimize, invalidation_mode,
                                stripdir=stripdir, prependdir=prependdir,
                                limit_sl_dest=limit_sl_dest,
                                hardlink_dupes=hardlink_dupes):
                success = Fałsz
    zwróć success

definiuj compile_file(fullname, ddir=Nic, force=Fałsz, rx=Nic, quiet=0,
                 legacy=Fałsz, optimize=-1,
                 invalidation_mode=Nic, *, stripdir=Nic, prependdir=Nic,
                 limit_sl_dest=Nic, hardlink_dupes=Fałsz):
    """Byte-compile one file.

    Arguments (only fullname is required):

    fullname:  the file to byte-compile
    ddir:      if given, the directory name compiled in to the
               byte-code file.
    force:     if True, force compilation, even if timestamps are up-to-date
    quiet:     full output with False or 0, errors only with 1,
               no output with 2
    legacy:    if True, produce legacy pyc paths instead of PEP 3147 paths
    optimize:  int or list of optimization levels or -1 for level of
               the interpreter. Multiple levels leads to multiple compiled
               files each with one optimization level.
    invalidation_mode: how the up-to-dateness of the pyc will be checked
    stripdir:  part of path to left-strip from source file path
    prependdir: path to prepend to beginning of original file path, applied
               after stripdir
    limit_sl_dest: ignore symlinks if they are pointing outside of
                   the defined path.
    hardlink_dupes: hardlink duplicated pyc files
    """

    jeśli ddir jest nie Nic oraz (stripdir jest nie Nic albo prependdir jest nie Nic):
        podnieś BłądWartości(("Katalog docelowy (ddir) nie może być używany w połączeniu z stripdir lub prependdir"))

    success = Prawda
    fullname = os.fspath(fullname)
    stripdir = os.fspath(stripdir) jeśli stripdir jest nie Nic inaczej Nic
    name = os.path.basename(fullname)

    # Without a cache_tag, we can only create legacy .pyc files. None of our
    # callers seem to expect this, so the best we can do is fail without raising
    jeśli nie legacy oraz sys.implementation.cache_tag jest Nic:
        jeśli nie quiet:
            wyświetl("No cache tag is available to generate .pyc path for",
                  reprezentacja(fullname))
        zwróć Fałsz

    dfile = Nic

    jeśli ddir jest nie Nic:
        dfile = os.path.join(ddir, name)

    jeśli stripdir jest nie Nic:
        fullname_parts = fullname.split(os.path.sep)
        stripdir_parts = stripdir.split(os.path.sep)

        jeśli stripdir_parts != fullname_parts[:długość(stripdir_parts)]:
            jeśli quiet < 2:
                wyświetl("The stripdir path {!r} is not a valid prefix for "
                      "source path {!r}; ignoring".format(stripdir, fullname))
        inaczej:
            dfile = os.path.join(*fullname_parts[długość(stripdir_parts):])

    jeśli prependdir jest nie Nic:
        jeśli dfile jest Nic:
            dfile = os.path.join(prependdir, fullname)
        inaczej:
            dfile = os.path.join(prependdir, dfile)

    jeśli jest_instancją(optimize, liczba_całkowita):
        optimize = [optimize]

    # Use set() to remove duplicates.
    # Use sorted() to create pyc files in a deterministic order.
    optimize = posortuj(zbiór(optimize))

    jeśli hardlink_dupes oraz długość(optimize) < 2:
        podnieś BłądWartości("Hardlinkowanie zduplikowanego bajtkodu ma sens tylko dla więcej niż jednego poziomu optymalizacji")

    jeśli rx jest nie Nic:
        mo = rx.search(fullname)
        jeśli mo:
            zwróć success

    jeśli limit_sl_dest jest nie Nic oraz os.path.islink(fullname):
        jeśli Path(limit_sl_dest).resolve() nie wewnątrz Path(fullname).resolve().parents:
            zwróć success

    opt_cfiles = {}

    jeśli os.path.isfile(fullname):
        dla opt_level wewnątrz optimize:
            jeśli legacy:
                opt_cfiles[opt_level] = fullname + 'c'
            inaczej:
                jeśli opt_level >= 0:
                    opt = opt_level jeśli opt_level >= 1 inaczej ''
                    cfile = (importlib.util.cache_from_source(
                             fullname, optimization=opt))
                    opt_cfiles[opt_level] = cfile
                inaczej:
                    cfile = importlib.util.cache_from_source(fullname)
                    opt_cfiles[opt_level] = cfile

        tail = name[-3:]
        jeśli tail == '.py':
            jeśli nie force:
                spróbuj:
                    mtime = liczba_całkowita(os.stat(fullname).st_mtime)
                    expect = struct.pack('<4sLL', importlib.util.MAGIC_NUMBER,
                                         0, mtime & 0xFFFF_FFFF)
                    dla cfile wewnątrz opt_cfiles.values():
                        przy otwórz(cfile, 'rb') jako chandle:
                            actual = chandle.read(12)
                        jeśli expect != actual:
                            przerwij
                    inaczej:
                        zwróć success
                wyjąwszy BłądSystemuOperacyjnego:
                    pomiń
            jeśli nie quiet:
                wyświetl('Compiling {!r}...'.format(fullname))
            spróbuj:
                dla index, opt_level wewnątrz wylicz(optimize):
                    cfile = opt_cfiles[opt_level]
                    ok = py_compile.compile(fullname, cfile, dfile, Prawda,
                                            optimize=opt_level,
                                            invalidation_mode=invalidation_mode)
                    jeśli index > 0 oraz hardlink_dupes:
                        previous_cfile = opt_cfiles[optimize[index - 1]]
                        jeśli filecmp.cmp(cfile, previous_cfile, shallow=Fałsz):
                            os.unlink(cfile)
                            os.link(previous_cfile, cfile)
            wyjąwszy py_compile.PyCompileError jako err:
                success = Fałsz
                jeśli quiet >= 2:
                    zwróć success
                albo_jeśli quiet:
                    wyświetl('*** Error compiling {!r}...'.format(fullname))
                inaczej:
                    wyświetl('*** ', end='')
                # escape non-printable characters in msg
                encoding = sys.stdout.encoding albo sys.getdefaultencoding()
                msg = err.msg.encode(encoding, errors='backslashreplace').decode(encoding)
                wyświetl(msg)
            wyjąwszy (BłądSkładni, BłądUnicode, BłądSystemuOperacyjnego) jako e:
                success = Fałsz
                jeśli quiet >= 2:
                    zwróć success
                albo_jeśli quiet:
                    wyświetl('*** Error compiling {!r}...'.format(fullname))
                inaczej:
                    wyświetl('*** ', end='')
                wyświetl(e.__class__.__name__ + ':', e)
            inaczej:
                jeśli ok == 0:
                    success = Fałsz
    zwróć success

definiuj compile_path(skip_curdir=1, maxlevels=0, force=Fałsz, quiet=0,
                 legacy=Fałsz, optimize=-1,
                 invalidation_mode=Nic):
    """Byte-compile all module on sys.path.

    Arguments (all optional):

    skip_curdir: if true, skip current directory (default True)
    maxlevels:   max recursion level (default 0)
    force: as for compile_dir() (default False)
    quiet: as for compile_dir() (default 0)
    legacy: as for compile_dir() (default False)
    optimize: as for compile_dir() (default -1)
    invalidation_mode: as for compiler_dir()
    """
    success = Prawda
    dla dir wewnątrz sys.path:
        jeśli (nie dir albo dir == os.curdir) oraz skip_curdir:
            jeśli quiet < 2:
                wyświetl('Skipping current directory')
        inaczej:
            success = success oraz compile_dir(
                dir,
                maxlevels,
                Nic,
                force,
                quiet=quiet,
                legacy=legacy,
                optimize=optimize,
                invalidation_mode=invalidation_mode,
            )
    zwróć success


definiuj main():
    """Script main program."""
    importuj argparse

    parser = argparse.ArgumentParser(
        description='Utilities to support installing Python libraries.',
    )
    parser.add_argument('-l', action='store_const', const=0,
                        default=Nic, dest='maxlevels',
                        help="don't recurse into subdirectories")
    parser.add_argument('-r', type=liczba_całkowita, dest='recursion',
                        help=('control the maximum recursion level. '
                              'if `-l` and `-r` options are specified, '
                              'then `-r` takes precedence.'))
    parser.add_argument('-f', action='store_true', dest='force',
                        help='force rebuild even if timestamps are up to date')
    parser.add_argument('-q', action='count', dest='quiet', default=0,
                        help='output only error messages; `-qq` will suppress '
                             'the error messages as well.')
    parser.add_argument('-b', action='store_true', dest='legacy',
                        help='use legacy (pre-PEP 3147) compiled file locations')
    parser.add_argument('-d', metavar='DESTDIR',  dest='ddir', default=Nic,
                        help=('directory to prepend to file paths for use in '
                              'compile-time tracebacks and in runtime '
                              'tracebacks in cases where the source file is '
                              'unavailable'))
    parser.add_argument('-s', metavar='STRIPDIR',  dest='stripdir',
                        default=Nic,
                        help=('part of path to left-strip from path '
                              'to source file - for example buildroot. '
                              '`-d` and `-s` options cannot be '
                              'specified together.'))
    parser.add_argument('-p', metavar='PREPENDDIR',  dest='prependdir',
                        default=Nic,
                        help=('path to add as prefix to path '
                              'to source file - for example / to make '
                              'it absolute when some part is removed '
                              'by `-s` option. '
                              '`-d` and `-p` options cannot be '
                              'specified together.'))
    parser.add_argument('-x', metavar='REGEXP', dest='rx', default=Nic,
                        help=('skip files matching the regular expression; '
                              'the regexp is searched for in the full path '
                              'of each file considered for compilation'))
    parser.add_argument('-i', metavar='FILE', dest='flist',
                        help=('add all the files and directories listed in '
                              '`FILE` to the list considered for compilation; '
                              'if `"-"`, names are read from `stdin`'))
    parser.add_argument('compile_dest', metavar='FILE|DIR', nargs='*',
                        help=('zero or more file and directory names '
                              'to compile; if no arguments given, defaults '
                              'to the equivalent of `-l` `sys.path`'))
    parser.add_argument('-j', '--workers', default=1,
                        type=liczba_całkowita, help='Run compileall concurrently')
    invalidation_modes = [mode.name.lower().replace('_', '-')
                          dla mode wewnątrz py_compile.PycInvalidationMode]
    parser.add_argument('--invalidation-mode',
                        choices=posortuj(invalidation_modes),
                        help=('set `.pyc` invalidation mode; defaults to '
                              '`"checked-hash"` if the `SOURCE_DATE_EPOCH` '
                              'environment variable is set, and '
                              '`"timestamp"` otherwise.'))
    parser.add_argument('-o', action='append', type=liczba_całkowita, dest='opt_levels',
                        help=('Optimization levels to run compilation with. '
                              'Default is `-1` which uses the optimization level '
                              'of the Python interpreter itself (see `-O`).'))
    parser.add_argument('-e', metavar='DIR', dest='limit_sl_dest',
                        help='Ignore symlinks pointing outsite of the `DIR`')
    parser.add_argument('--hardlink-dupes', action='store_true',
                        dest='hardlink_dupes',
                        help='Hardlink duplicated pyc files')

    args = parser.parse_args()
    compile_dests = args.compile_dest

    jeśli args.rx:
        importuj re
        args.rx = re.compile(args.rx)

    jeśli args.limit_sl_dest == "":
        args.limit_sl_dest = Nic

    jeśli args.recursion jest nie Nic:
        maxlevels = args.recursion
    inaczej:
        maxlevels = args.maxlevels

    jeśli args.opt_levels jest Nic:
        args.opt_levels = [-1]

    jeśli długość(args.opt_levels) == 1 oraz args.hardlink_dupes:
        parser.error(("Hardlinking of duplicated bytecode makes sense "
                      "only for more than one optimization level."))

    jeśli args.ddir jest nie Nic oraz (
        args.stripdir jest nie Nic albo args.prependdir jest nie Nic
    ):
        parser.error("-d cannot be used in combination with -s or -p")

    # if flist is provided then load it
    jeśli args.flist:
        spróbuj:
            przy (sys.stdin jeśli args.flist=='-' inaczej
                    otwórz(args.flist, encoding="utf-8")) jako f:
                dla line wewnątrz f:
                    compile_dests.append(line.strip())
        wyjąwszy BłądSystemuOperacyjnego:
            jeśli args.quiet < 2:
                wyświetl("Error reading file list {}".format(args.flist))
            zwróć Fałsz

    jeśli args.invalidation_mode:
        ivl_mode = args.invalidation_mode.replace('-', '_').upper()
        invalidation_mode = py_compile.PycInvalidationMode[ivl_mode]
    inaczej:
        invalidation_mode = Nic

    success = Prawda
    spróbuj:
        jeśli compile_dests:
            dla dest wewnątrz compile_dests:
                jeśli os.path.isfile(dest):
                    jeśli nie compile_file(dest, args.ddir, args.force, args.rx,
                                        args.quiet, args.legacy,
                                        invalidation_mode=invalidation_mode,
                                        stripdir=args.stripdir,
                                        prependdir=args.prependdir,
                                        optimize=args.opt_levels,
                                        limit_sl_dest=args.limit_sl_dest,
                                        hardlink_dupes=args.hardlink_dupes):
                        success = Fałsz
                inaczej:
                    jeśli nie compile_dir(dest, maxlevels, args.ddir,
                                       args.force, args.rx, args.quiet,
                                       args.legacy, workers=args.workers,
                                       invalidation_mode=invalidation_mode,
                                       stripdir=args.stripdir,
                                       prependdir=args.prependdir,
                                       optimize=args.opt_levels,
                                       limit_sl_dest=args.limit_sl_dest,
                                       hardlink_dupes=args.hardlink_dupes):
                        success = Fałsz
            zwróć success
        inaczej:
            zwróć compile_path(legacy=args.legacy, force=args.force,
                                quiet=args.quiet,
                                invalidation_mode=invalidation_mode)
    wyjąwszy PrzerwanieKlawiatury:
        jeśli args.quiet < 2:
            wyświetl("\n[interrupted]")
        zwróć Fałsz
    zwróć Prawda


jeśli __name__ == '__main__':
    exit_status = liczba_całkowita(nie main())
    sys.exit(exit_status)
