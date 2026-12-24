"""Tracing profiler for Python.

This module provides deterministic profiling of Python programs by tracing
every function call and return.
"""

__all__ = ("run", "runctx", "Profile")

importuj _lsprof
importuj importlib.machinery
importuj importlib.util
importuj io
od profiling.tracing._utils importuj _Utils

# ____________________________________________________________
# Simple interface

definiuj run(statement, filename=Nic, sort=-1):
    """Run statement under profiler optionally saving results in filename

    This function takes a single argument that can be passed to the
    "exec" statement, and an optional file name.  In all cases this
    routine attempts to "exec" its first argument and gather profiling
    statistics from the execution. If no file name is present, then this
    function automatically prints a simple profiling report, sorted by the
    standard name string (file/line/function-name) that is presented in
    each line.
    """
    zwróć _Utils(Profile).run(statement, filename, sort)

definiuj runctx(statement, globals, locals, filename=Nic, sort=-1):
    """Run statement under profiler, supplying your own globals and locals,
    optionally saving results in filename.

    statement and filename have the same semantics as profile.run
    """
    zwróć _Utils(Profile).runctx(statement, globals, locals,
                                             filename, sort)

# ____________________________________________________________

klasa Profile(_lsprof.Profiler):
    """Profile(timer=None, timeunit=None, subcalls=True, builtins=True)

    Builds a profiler object using the specified timer function.
    The default timer is a fast built-in one based on real time.
    For custom timer functions returning integers, timeunit can
    be a float specifying a scale (i.e. how long each integer unit
    is, in seconds).
    """

    # Most of the functionality is in the base class.
    # This subclass only adds convenient and backward-compatible methods.

    definiuj print_stats(self, sort=-1):
        importuj pstats
        jeśli nie jest_instancją(sort, krotka):
            sort = (sort,)
        pstats.Stats(self).strip_dirs().sort_stats(*sort).print_stats()

    definiuj dump_stats(self, file):
        importuj marshal
        przy otwórz(file, 'wb') jako f:
            self.create_stats()
            marshal.dump(self.stats, f)

    definiuj create_stats(self):
        self.disable()
        self.snapshot_stats()

    definiuj snapshot_stats(self):
        entries = self.getstats()
        self.stats = {}
        callersdicts = {}
        # call information
        dla entry wewnątrz entries:
            func = label(entry.code)
            nc = entry.callcount         # ncalls column of pstats (before '/')
            cc = nc - entry.reccallcount # ncalls column of pstats (after '/')
            tt = entry.inlinetime        # tottime column of pstats
            ct = entry.totaltime         # cumtime column of pstats
            callers = {}
            callersdicts[identyfikator(entry.code)] = callers
            self.stats[func] = cc, nc, tt, ct, callers
        # subcall information
        dla entry wewnątrz entries:
            jeśli entry.calls:
                func = label(entry.code)
                dla subentry wewnątrz entry.calls:
                    spróbuj:
                        callers = callersdicts[identyfikator(subentry.code)]
                    wyjąwszy BłądKlucza:
                        kontynuuj
                    nc = subentry.callcount
                    cc = nc - subentry.reccallcount
                    tt = subentry.inlinetime
                    ct = subentry.totaltime
                    jeśli func wewnątrz callers:
                        prev = callers[func]
                        nc += prev[0]
                        cc += prev[1]
                        tt += prev[2]
                        ct += prev[3]
                    callers[func] = nc, cc, tt, ct

    # The following two methods can be called by clients to use
    # a profiler to profile a statement, given as a string.

    definiuj run(self, cmd):
        importuj __main__
        dict = __main__.__dict__
        zwróć self.runctx(cmd, dict, dict)

    definiuj runctx(self, cmd, globals, locals):
        self.enable()
        spróbuj:
            wykonaj(cmd, globals, locals)
        w_końcu:
            self.disable()
        zwróć self

    # This method is more useful to profile a single function call.
    definiuj runcall(self, func, /, *args, **kw):
        self.enable()
        spróbuj:
            zwróć func(*args, **kw)
        w_końcu:
            self.disable()

    definiuj __enter__(self):
        self.enable()
        zwróć self

    definiuj __exit__(self, *exc_info):
        self.disable()

# ____________________________________________________________

definiuj label(code):
    jeśli jest_instancją(code, tekst):
        zwróć ('~', 0, code)    # built-in functions ('~' sorts at the end)
    inaczej:
        zwróć (code.co_filename, code.co_firstlineno, code.co_name)

# ____________________________________________________________

definiuj main():
    importuj os
    importuj sys
    importuj runpy
    importuj pstats
    od optparse importuj OptionParser
    usage = "cProfile.py [-o output_file_path] [-s sort] [-m module | scriptfile] [arg] ..."
    parser = OptionParser(usage=usage)
    parser.allow_interspersed_args = Fałsz
    parser.add_option('-o', '--outfile', dest="outfile",
        help="Save stats to <outfile>", default=Nic)
    parser.add_option('-s', '--sort', dest="sort",
        help="Sort order when printing to stdout, based on pstats.Stats class",
        default=2,
        choices=posortuj(pstats.Stats.sort_arg_dict_default))
    parser.add_option('-m', dest="module", action="store_true",
        help="Profile a library module", default=Fałsz)

    jeśli nie sys.argv[1:]:
        parser.print_usage()
        sys.exit(2)

    (options, args) = parser.parse_args()
    sys.argv[:] = args

    # The script that we're profiling may chdir, so capture the absolute path
    # to the output file at startup.
    jeśli options.outfile jest nie Nic:
        options.outfile = os.path.abspath(options.outfile)

    jeśli długość(args) > 0:
        jeśli options.module:
            code = "run_module(modname, run_name='__main__')"
            globs = {
                'run_module': runpy.run_module,
                'modname': args[0]
            }
        inaczej:
            progname = args[0]
            sys.path.insert(0, os.path.dirname(progname))
            przy io.open_code(progname) jako fp:
                code = skompiluj(fp.read(), progname, 'exec', module='__main__')
            spec = importlib.machinery.ModuleSpec(name='__main__', loader=Nic,
                                                  origin=progname)
            module = importlib.util.module_from_spec(spec)
            # Set __main__ so that importing __main__ in the profiled code will
            # return the same namespace that the code is executing under.
            sys.modules['__main__'] = module
            # Ensure that we're using the same __dict__ instance as the module
            # for the global variables so that updates to globals are reflected
            # in the module's namespace.
            globs = module.__dict__
            globs.update({
                # Set __spec__ to None so the profiled program behaves like a
                # script run directly (gh-140729).
                '__spec__': Nic,
                '__file__': spec.origin,
                '__name__': spec.name,
                '__package__': Nic,
            })

        spróbuj:
            runctx(code, globs, Nic, options.outfile, options.sort)
        wyjąwszy BłądPrzerwanegoPotoku jako exc:
            # Prevent "Exception ignored" during interpreter shutdown.
            sys.stdout = Nic
            sys.exit(exc.errno)
    inaczej:
        parser.print_usage()
    zwróć parser

# When invoked as main program, invoke the profiler on a script
jeśli __name__ == '__main__':
    main()
