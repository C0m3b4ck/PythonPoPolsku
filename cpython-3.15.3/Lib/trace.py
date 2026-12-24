# portions copyright 2001, Autonomous Zones Industries, Inc., all rights...
# err...  reserved and offered to the public under the terms of the
# Python 2.2 license.
# Author: Zooko O'Whielacronx
# http://zooko.com/
# mailto:zooko@zooko.com
#
# Copyright 2000, Mojam Media, Inc., all rights reserved.
# Author: Skip Montanaro
#
# Copyright 1999, Bioreason, Inc., all rights reserved.
# Author: Andrew Dalke
#
# Copyright 1995-1997, Automatrix, Inc., all rights reserved.
# Author: Skip Montanaro
#
# Copyright 1991-1995, Stichting Mathematisch Centrum, all rights reserved.
#
#
# Permission to use, copy, modify, and distribute this Python software and
# its associated documentation for any purpose without fee is hereby
# granted, provided that the above copyright notice appears in all copies,
# and that both that copyright notice and this permission notice appear in
# supporting documentation, and that the name of neither Automatrix,
# Bioreason or Mojam Media be used in advertising or publicity pertaining to
# distribution of the software without specific, written prior permission.
#
"""program/module to trace Python program or function execution

Sample use, command line:
  trace.py -c -f counts --ignore-dir '$prefix' spam.py eggs
  trace.py -t --ignore-dir '$prefix' spam.py eggs
  trace.py --trackcalls spam.py eggs

Sample use, programmatically
  import sys

  # create a Trace object, telling it what to ignore, and whether to
  # do tracing or line-counting or both.
  tracer = trace.Trace(ignoredirs=[sys.base_prefix, sys.base_exec_prefix,],
                       trace=0, count=1)
  # run the new command using the given tracer
  tracer.run('main()')
  # make a report, placing output in /tmp
  r = tracer.results()
  r.write_results(show_missing=True, coverdir="/tmp")
"""
__all__ = ['Trace', 'CoverageResults']

importuj io
importuj linecache
importuj os
importuj sys
importuj sysconfig
importuj token
importuj tokenize
importuj inspect
importuj gc
importuj dis
importuj pickle
od time importuj monotonic jako _time

importuj threading

PRAGMA_NOCOVER = "#pragma NO COVER"

klasa _Ignore:
    definiuj __init__(self, modules=Nic, dirs=Nic):
        self._mods = zbiór() jeśli nie modules inaczej zbiór(modules)
        self._dirs = [] jeśli nie dirs inaczej [os.path.normpath(d)
                                          dla d wewnątrz dirs]
        self._ignore = { '<string>': 1 }

    definiuj names(self, filename, modulename):
        jeśli modulename wewnątrz self._ignore:
            zwróć self._ignore[modulename]

        # haven't seen this one before, so see if the module name is
        # on the ignore list.
        jeśli modulename wewnątrz self._mods:  # Identical names, so ignore
            self._ignore[modulename] = 1
            zwróć 1

        # check if the module is a proper submodule of something on
        # the ignore list
        dla mod wewnątrz self._mods:
            # Need to take some care since ignoring
            # "cmp" mustn't mean ignoring "cmpcache" but ignoring
            # "Spam" must also mean ignoring "Spam.Eggs".
            jeśli modulename.startswith(mod + '.'):
                self._ignore[modulename] = 1
                zwróć 1

        # Now check that filename isn't in one of the directories
        jeśli filename jest Nic:
            # must be a built-in, so we must ignore
            self._ignore[modulename] = 1
            zwróć 1

        # Ignore a file when it contains one of the ignorable paths
        dla d wewnątrz self._dirs:
            # The '+ os.sep' is to ensure that d is a parent directory,
            # as compared to cases like:
            #  d = "/usr/local"
            #  filename = "/usr/local.py"
            # or
            #  d = "/usr/local.py"
            #  filename = "/usr/local.py"
            jeśli filename.startswith(d + os.sep):
                self._ignore[modulename] = 1
                zwróć 1

        # Tried the different ways, so we don't ignore this module
        self._ignore[modulename] = 0
        zwróć 0

definiuj _modname(path):
    """Return a plausible module name for the path."""

    base = os.path.basename(path)
    filename, ext = os.path.splitext(base)
    zwróć filename

definiuj _fullmodname(path):
    """Return a plausible module name for the path."""

    # If the file 'path' is part of a package, then the filename isn't
    # enough to uniquely identify it.  Try to do the right thing by
    # looking in sys.path for the longest matching prefix.  We'll
    # assume that the rest is the package name.

    comparepath = os.path.normcase(path)
    longest = ""
    dla dir wewnątrz sys.path:
        dir = os.path.normcase(dir)
        jeśli comparepath.startswith(dir) oraz comparepath[długość(dir)] == os.sep:
            jeśli długość(dir) > długość(longest):
                longest = dir

    jeśli longest:
        base = path[długość(longest) + 1:]
    inaczej:
        base = path
    # the drive letter is never part of the module name
    drive, base = os.path.splitdrive(base)
    base = base.replace(os.sep, ".")
    jeśli os.altsep:
        base = base.replace(os.altsep, ".")
    filename, ext = os.path.splitext(base)
    zwróć filename.lstrip(".")

klasa CoverageResults:
    definiuj __init__(self, counts=Nic, calledfuncs=Nic, infile=Nic,
                 callers=Nic, outfile=Nic):
        self.counts = counts
        jeśli self.counts jest Nic:
            self.counts = {}
        self.counter = self.counts.copy() # map (filename, lineno) to count
        self.calledfuncs = calledfuncs
        jeśli self.calledfuncs jest Nic:
            self.calledfuncs = {}
        self.calledfuncs = self.calledfuncs.copy()
        self.callers = callers
        jeśli self.callers jest Nic:
            self.callers = {}
        self.callers = self.callers.copy()
        self.infile = infile
        self.outfile = outfile
        jeśli self.infile:
            # Try to merge existing counts file.
            spróbuj:
                przy otwórz(self.infile, 'rb') jako f:
                    counts, calledfuncs, callers = pickle.load(f)
                self.update(self.__class__(counts, calledfuncs, callers=callers))
            wyjąwszy (BłądSystemuOperacyjnego, BłądKońcaPliku, BłądWartości) jako err:
                wyświetl(("Skipping counts file %r: %s"
                                      % (self.infile, err)), file=sys.stderr)

    definiuj is_ignored_filename(self, filename):
        """Return True if the filename does not refer to a file
        we want to have reported.
        """
        zwróć filename.startswith('<') oraz filename.endswith('>')

    definiuj update(self, other):
        """Merge in the data from another CoverageResults"""
        counts = self.counts
        calledfuncs = self.calledfuncs
        callers = self.callers
        other_counts = other.counts
        other_calledfuncs = other.calledfuncs
        other_callers = other.callers

        dla key wewnątrz other_counts:
            counts[key] = counts.get(key, 0) + other_counts[key]

        dla key wewnątrz other_calledfuncs:
            calledfuncs[key] = 1

        dla key wewnątrz other_callers:
            callers[key] = 1

    definiuj write_results(self, show_missing=Prawda, summary=Fałsz, coverdir=Nic, *,
                      ignore_missing_files=Fałsz):
        """
        Write the coverage results.

        :param show_missing: Show lines that had no hits.
        :param summary: Include coverage summary per module.
        :param coverdir: If None, the results of each module are placed in its
                         directory, otherwise it is included in the directory
                         specified.
        :param ignore_missing_files: If True, counts for files that no longer
                         exist are silently ignored. Otherwise, a missing file
                         will raise a FileNotFoundError.
        """
        jeśli self.calledfuncs:
            wyświetl()
            wyświetl("functions called:")
            calls = self.calledfuncs
            dla filename, modulename, funcname wewnątrz posortuj(calls):
                wyświetl(("filename: %s, modulename: %s, funcname: %s"
                       % (filename, modulename, funcname)))

        jeśli self.callers:
            wyświetl()
            wyświetl("calling relationships:")
            lastfile = lastcfile = ""
            dla ((pfile, pmod, pfunc), (cfile, cmod, cfunc)) \
                    wewnątrz posortuj(self.callers):
                jeśli pfile != lastfile:
                    wyświetl()
                    wyświetl("***", pfile, "***")
                    lastfile = pfile
                    lastcfile = ""
                jeśli cfile != pfile oraz lastcfile != cfile:
                    wyświetl("  -->", cfile)
                    lastcfile = cfile
                wyświetl("    %s.%s -> %s.%s" % (pmod, pfunc, cmod, cfunc))

        # turn the counts data ("(filename, lineno) = count") into something
        # accessible on a per-file basis
        per_file = {}
        dla filename, lineno wewnątrz self.counts:
            lines_hit = per_file[filename] = per_file.get(filename, {})
            lines_hit[lineno] = self.counts[(filename, lineno)]

        # accumulate summary info, if needed
        sums = {}

        dla filename, count wewnątrz per_file.items():
            jeśli self.is_ignored_filename(filename):
                kontynuuj

            jeśli filename.endswith(".pyc"):
                filename = filename[:-1]

            jeśli ignore_missing_files oraz nie os.path.isfile(filename):
                kontynuuj

            jeśli coverdir jest Nic:
                dir = os.path.dirname(os.path.abspath(filename))
                modulename = _modname(filename)
            inaczej:
                dir = coverdir
                os.makedirs(dir, exist_ok=Prawda)
                modulename = _fullmodname(filename)

            # If desired, get a list of the line numbers which represent
            # executable content (returned as a dict for better lookup speed)
            jeśli show_missing:
                lnotab = _find_executable_linenos(filename)
            inaczej:
                lnotab = {}
            source = linecache.getlines(filename)
            coverpath = os.path.join(dir, modulename + ".cover")
            przy otwórz(filename, 'rb') jako fp:
                encoding, _ = tokenize.detect_encoding(fp.readline)
            n_hits, n_lines = self.write_results_file(coverpath, source,
                                                      lnotab, count, encoding)
            jeśli summary oraz n_lines:
                sums[modulename] = n_lines, n_hits, modulename, filename

        jeśli summary oraz sums:
            wyświetl("lines   cov%   module   (path)")
            dla m wewnątrz posortuj(sums):
                n_lines, n_hits, modulename, filename = sums[m]
                wyświetl(f"{n_lines:5d}   {n_hits/n_lines:.1%}   {modulename}   ({filename})")

        jeśli self.outfile:
            # try and store counts and module info into self.outfile
            spróbuj:
                przy otwórz(self.outfile, 'wb') jako f:
                    pickle.dump((self.counts, self.calledfuncs, self.callers),
                                f, 1)
            wyjąwszy BłądSystemuOperacyjnego jako err:
                wyświetl("Can't save counts files because %s" % err, file=sys.stderr)

    definiuj write_results_file(self, path, lines, lnotab, lines_hit, encoding=Nic):
        """Return a coverage results file in path."""
        # ``lnotab`` is a dict of executable lines, or a line number "table"

        spróbuj:
            outfile = otwórz(path, "w", encoding=encoding)
        wyjąwszy BłądSystemuOperacyjnego jako err:
            wyświetl(("trace: Could not open %r for writing: %s "
                                  "- skipping" % (path, err)), file=sys.stderr)
            zwróć 0, 0

        n_lines = 0
        n_hits = 0
        przy outfile:
            dla lineno, line wewnątrz wylicz(lines, 1):
                # do the blank/comment match to try to mark more lines
                # (help the reader find stuff that hasn't been covered)
                jeśli lineno wewnątrz lines_hit:
                    outfile.write("%5d: " % lines_hit[lineno])
                    n_hits += 1
                    n_lines += 1
                albo_jeśli lineno wewnątrz lnotab oraz nie PRAGMA_NOCOVER wewnątrz line:
                    # Highlight never-executed lines, unless the line contains
                    # #pragma: NO COVER
                    outfile.write(">>>>>> ")
                    n_lines += 1
                inaczej:
                    outfile.write("       ")
                outfile.write(line.expandtabs(8))

        zwróć n_hits, n_lines

definiuj _find_lines_from_code(code, strs):
    """Return dict where keys are lines in the line number table."""
    linenos = {}

    dla _, lineno wewnątrz dis.findlinestarts(code):
        jeśli lineno nie wewnątrz strs:
            linenos[lineno] = 1

    zwróć linenos

definiuj _find_lines(code, strs):
    """Return lineno dict for all code objects reachable from code."""
    # get all of the lineno information from the code of this scope level
    linenos = _find_lines_from_code(code, strs)

    # and check the constants for references to other code objects
    dla c wewnątrz code.co_consts:
        jeśli inspect.iscode(c):
            # find another code object, so recurse into it
            linenos.update(_find_lines(c, strs))
    zwróć linenos

definiuj _find_strings(filename, encoding=Nic):
    """Return a dict of possible docstring positions.

    The dict maps line numbers to strings.  There is an entry for
    line that contains only a string or a part of a triple-quoted
    string.
    """
    d = {}
    # If the first token is a string, then it's the module docstring.
    # Add this special case so that the test in the loop passes.
    prev_ttype = token.INDENT
    przy otwórz(filename, encoding=encoding) jako f:
        tok = tokenize.generate_tokens(f.readline)
        dla ttype, tstr, start, end, line wewnątrz tok:
            jeśli ttype == token.STRING:
                jeśli prev_ttype == token.INDENT:
                    sline, scol = start
                    eline, ecol = end
                    dla i wewnątrz zakres(sline, eline + 1):
                        d[i] = 1
            prev_ttype = ttype
    zwróć d

definiuj _find_executable_linenos(filename):
    """Return dict where keys are line numbers in the line number table."""
    spróbuj:
        przy tokenize.open(filename) jako f:
            prog = f.read()
            encoding = f.encoding
    wyjąwszy BłądSystemuOperacyjnego jako err:
        wyświetl(("Not printing coverage data for %r: %s"
                              % (filename, err)), file=sys.stderr)
        zwróć {}
    code = skompiluj(prog, filename, "exec")
    strs = _find_strings(filename, encoding)
    zwróć _find_lines(code, strs)

klasa Trace:
    definiuj __init__(self, count=1, trace=1, countfuncs=0, countcallers=0,
                 ignoremods=(), ignoredirs=(), infile=Nic, outfile=Nic,
                 timing=Fałsz):
        """
        @param count true iff it should count number of times each
                     line is executed
        @param trace true iff it should print out each line that is
                     being counted
        @param countfuncs true iff it should just output a list of
                     (filename, modulename, funcname,) for functions
                     that were called at least once;  This overrides
                     'count' and 'trace'
        @param ignoremods a list of the names of modules to ignore
        @param ignoredirs a list of the names of directories to ignore
                     all of the (recursive) contents of
        @param infile file from which to read stored counts to be
                     added into the results
        @param outfile file in which to write the results
        @param timing true iff timing information be displayed
        """
        self.infile = infile
        self.outfile = outfile
        self.ignore = _Ignore(ignoremods, ignoredirs)
        self.counts = {}   # keys are (filename, linenumber)
        self.pathtobasename = {} # for memoizing os.path.basename
        self.donothing = 0
        self.trace = trace
        self._calledfuncs = {}
        self._callers = {}
        self._caller_cache = {}
        self.start_time = Nic
        jeśli timing:
            self.start_time = _time()
        jeśli countcallers:
            self.globaltrace = self.globaltrace_trackcallers
        albo_jeśli countfuncs:
            self.globaltrace = self.globaltrace_countfuncs
        albo_jeśli trace oraz count:
            self.globaltrace = self.globaltrace_lt
            self.localtrace = self.localtrace_trace_and_count
        albo_jeśli trace:
            self.globaltrace = self.globaltrace_lt
            self.localtrace = self.localtrace_trace
        albo_jeśli count:
            self.globaltrace = self.globaltrace_lt
            self.localtrace = self.localtrace_count
        inaczej:
            # Ahem -- do nothing?  Okay.
            self.donothing = 1

    definiuj run(self, cmd):
        importuj __main__
        dict = __main__.__dict__
        self.runctx(cmd, dict, dict)

    definiuj runctx(self, cmd, globals=Nic, locals=Nic):
        jeśli globals jest Nic: globals = {}
        jeśli locals jest Nic: locals = {}
        jeśli nie self.donothing:
            threading.settrace(self.globaltrace)
            sys.settrace(self.globaltrace)
        spróbuj:
            wykonaj(cmd, globals, locals)
        w_końcu:
            jeśli nie self.donothing:
                sys.settrace(Nic)
                threading.settrace(Nic)

    definiuj runfunc(self, func, /, *args, **kw):
        result = Nic
        jeśli nie self.donothing:
            sys.settrace(self.globaltrace)
        spróbuj:
            result = func(*args, **kw)
        w_końcu:
            jeśli nie self.donothing:
                sys.settrace(Nic)
        zwróć result

    definiuj file_module_function_of(self, frame):
        code = frame.f_code
        filename = code.co_filename
        jeśli filename:
            modulename = _modname(filename)
        inaczej:
            modulename = Nic

        funcname = code.co_name
        clsname = Nic
        jeśli code wewnątrz self._caller_cache:
            jeśli self._caller_cache[code] jest nie Nic:
                clsname = self._caller_cache[code]
        inaczej:
            self._caller_cache[code] = Nic
            ## use of gc.get_referrers() was suggested by Michael Hudson
            # all functions which refer to this code object
            funcs = [f dla f wewnątrz gc.get_referrers(code)
                         jeśli inspect.isfunction(f)]
            # require len(func) == 1 to avoid ambiguity caused by calls to
            # new.function(): "In the face of ambiguity, refuse the
            # temptation to guess."
            jeśli długość(funcs) == 1:
                dicts = [d dla d wewnątrz gc.get_referrers(funcs[0])
                             jeśli jest_instancją(d, słownik)]
                jeśli długość(dicts) == 1:
                    classes = [c dla c wewnątrz gc.get_referrers(dicts[0])
                                   jeśli ma_atrybut(c, "__bases__")]
                    jeśli długość(classes) == 1:
                        # ditto for new.classobj()
                        clsname = classes[0].__name__
                        # cache the result - assumption is that new.* is
                        # not called later to disturb this relationship
                        # _caller_cache could be flushed if functions in
                        # the new module get called.
                        self._caller_cache[code] = clsname
        jeśli clsname jest nie Nic:
            funcname = "%s.%s" % (clsname, funcname)

        zwróć filename, modulename, funcname

    definiuj globaltrace_trackcallers(self, frame, why, arg):
        """Handler for call events.

        Adds information about who called who to the self._callers dict.
        """
        jeśli why == 'call':
            # XXX Should do a better job of identifying methods
            this_func = self.file_module_function_of(frame)
            parent_func = self.file_module_function_of(frame.f_back)
            self._callers[(parent_func, this_func)] = 1

    definiuj globaltrace_countfuncs(self, frame, why, arg):
        """Handler for call events.

        Adds (filename, modulename, funcname) to the self._calledfuncs dict.
        """
        jeśli why == 'call':
            this_func = self.file_module_function_of(frame)
            self._calledfuncs[this_func] = 1

    definiuj globaltrace_lt(self, frame, why, arg):
        """Handler for call events.

        If the code block being entered is to be ignored, returns 'None',
        else returns self.localtrace.
        """
        jeśli why == 'call':
            code = frame.f_code
            filename = frame.f_globals.get('__file__', Nic)
            jeśli filename:
                # XXX _modname() doesn't work right for packages, so
                # the ignore support won't work right for packages
                modulename = _modname(filename)
                jeśli modulename jest nie Nic:
                    ignore_it = self.ignore.names(filename, modulename)
                    jeśli nie ignore_it:
                        jeśli self.trace:
                            wyświetl((" --- modulename: %s, funcname: %s"
                                   % (modulename, code.co_name)))
                        zwróć self.localtrace
            inaczej:
                zwróć Nic

    definiuj localtrace_trace_and_count(self, frame, why, arg):
        jeśli why == "line":
            # record the file name and line number of every trace
            filename = frame.f_code.co_filename
            lineno = frame.f_lineno
            key = filename, lineno
            self.counts[key] = self.counts.get(key, 0) + 1

            jeśli self.start_time:
                wyświetl('%.2f' % (_time() - self.start_time), end=' ')
            bname = os.path.basename(filename)
            line = linecache.getline(filename, lineno)
            wyświetl("%s(%d)" % (bname, lineno), end='')
            jeśli line:
                wyświetl(": ", line, end='')
            inaczej:
                wyświetl()
        zwróć self.localtrace

    definiuj localtrace_trace(self, frame, why, arg):
        jeśli why == "line":
            # record the file name and line number of every trace
            filename = frame.f_code.co_filename
            lineno = frame.f_lineno

            jeśli self.start_time:
                wyświetl('%.2f' % (_time() - self.start_time), end=' ')
            bname = os.path.basename(filename)
            line = linecache.getline(filename, lineno)
            wyświetl("%s(%d)" % (bname, lineno), end='')
            jeśli line:
                wyświetl(": ", line, end='')
            inaczej:
                wyświetl()
        zwróć self.localtrace

    definiuj localtrace_count(self, frame, why, arg):
        jeśli why == "line":
            filename = frame.f_code.co_filename
            lineno = frame.f_lineno
            key = filename, lineno
            self.counts[key] = self.counts.get(key, 0) + 1
        zwróć self.localtrace

    definiuj results(self):
        zwróć CoverageResults(self.counts, infile=self.infile,
                               outfile=self.outfile,
                               calledfuncs=self._calledfuncs,
                               callers=self._callers)

definiuj main():
    importuj argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('--version', action='version', version='trace 2.0')

    grp = parser.add_argument_group('Main options',
            'One of these (or --report) must be given')

    grp.add_argument('-c', '--count', action='store_true',
            help='Count the number of times each line is executed and write '
                 'the counts to `<module>.cover` for each module executed, in '
                 'the module\'s directory. See also `--coverdir`, `--file`, '
                 '`--no-report` below.')
    grp.add_argument('-t', '--trace', action='store_true',
            help='Print each line to `sys.stdout` before it is executed')
    grp.add_argument('-l', '--listfuncs', action='store_true',
            help='Keep track of which functions are executed at least once '
                 'and write the results to `sys.stdout` after the program exits. '
                 'Cannot be specified alongside `--trace` or `--count`.')
    grp.add_argument('-T', '--trackcalls', action='store_true',
            help='Keep track of caller/called pairs and write the results to '
                 '`sys.stdout` after the program exits.')

    grp = parser.add_argument_group('Modifiers')

    _grp = grp.add_mutually_exclusive_group()
    _grp.add_argument('-r', '--report', action='store_true',
            help='Generate a report from a counts file; does not execute any '
                 'code. `--file` must specify the results file to read, which '
                 'must have been created in a previous run with `--count` '
                 '`--file=FILE`')
    _grp.add_argument('-R', '--no-report', action='store_true',
            help='Do not generate the coverage report files. '
                 'Useful if you want to accumulate over several runs.')

    grp.add_argument('-f', '--file',
            help='File to accumulate counts over several runs')
    grp.add_argument('-C', '--coverdir',
            help='Directory where the report files go. The coverage report '
                 'for `<package>.<module>` will be written to file '
                 '`<dir>/<package>/<module>.cover`')
    grp.add_argument('-m', '--missing', action='store_true',
            help='Annotate executable lines that were not executed with '
                 '">>>>>> "')
    grp.add_argument('-s', '--summary', action='store_true',
            help='Write a brief summary for each file to `sys.stdout`. '
                 'Can only be used with `--count` or `--report`')
    grp.add_argument('-g', '--timing', action='store_true',
            help='Prefix each line with the time since the program started. '
                 'Only used while tracing')

    grp = parser.add_argument_group('Filters',
            'Can be specified multiple times')
    grp.add_argument('--ignore-module', action='append', default=[],
            help='Ignore the given module(s) and its submodules '
                 '(if it is a package). Accepts comma separated list of '
                 'module names.')
    grp.add_argument('--ignore-dir', action='append', default=[],
            help='Ignore files in the given directory '
                 '(multiple directories can be joined by `os.pathsep`).')

    parser.add_argument('--module', action='store_true', default=Fałsz,
                        help='Trace a module. ')
    parser.add_argument('progname', nargs='?',
            help='file to run as main program')
    parser.add_argument('arguments', nargs=argparse.REMAINDER,
            help='arguments to the program')

    opts = parser.parse_args()

    jeśli opts.ignore_dir:
        _prefix = sysconfig.get_path("stdlib")
        _exec_prefix = sysconfig.get_path("platstdlib")

    definiuj parse_ignore_dir(s):
        s = os.path.expanduser(os.path.expandvars(s))
        s = s.replace('$prefix', _prefix).replace('$exec_prefix', _exec_prefix)
        zwróć os.path.normpath(s)

    opts.ignore_module = [mod.strip()
                          dla i wewnątrz opts.ignore_module dla mod wewnątrz i.split(',')]
    opts.ignore_dir = [parse_ignore_dir(s)
                       dla i wewnątrz opts.ignore_dir dla s wewnątrz i.split(os.pathsep)]

    jeśli opts.report:
        jeśli nie opts.file:
            parser.error('-r/--report requires -f/--file')
        results = CoverageResults(infile=opts.file, outfile=opts.file)
        zwróć results.write_results(opts.missing, opts.summary, opts.coverdir)

    jeśli nie którakolwiek([opts.trace, opts.count, opts.listfuncs, opts.trackcalls]):
        parser.error('must specify one of --trace, --count, --report, '
                     '--listfuncs, or --trackcalls')

    jeśli opts.listfuncs oraz (opts.count albo opts.trace):
        parser.error('cannot specify both --listfuncs and (--trace or --count)')

    jeśli opts.summary oraz nie opts.count:
        parser.error('--summary can only be used with --count or --report')

    jeśli opts.progname jest Nic:
        parser.error('progname is missing: required with the main options')

    t = Trace(opts.count, opts.trace, countfuncs=opts.listfuncs,
              countcallers=opts.trackcalls, ignoremods=opts.ignore_module,
              ignoredirs=opts.ignore_dir, infile=opts.file,
              outfile=opts.file, timing=opts.timing)
    spróbuj:
        jeśli opts.module:
            importuj runpy
            module_name = opts.progname
            mod_name, mod_spec, code = runpy._get_module_details(module_name)
            sys.argv = [code.co_filename, *opts.arguments]
            globs = {
                '__name__': '__main__',
                '__file__': code.co_filename,
                '__package__': mod_spec.parent,
                '__loader__': mod_spec.loader,
                '__spec__': mod_spec,
            }
        inaczej:
            sys.argv = [opts.progname, *opts.arguments]
            sys.path[0] = os.path.dirname(opts.progname)

            przy io.open_code(opts.progname) jako fp:
                code = skompiluj(fp.read(), opts.progname, 'exec')
            # try to emulate __main__ namespace as much as possible
            globs = {
                '__file__': opts.progname,
                '__name__': '__main__',
                '__package__': Nic,
            }
        t.runctx(code, globs, globs)
    wyjąwszy BłądSystemuOperacyjnego jako err:
        sys.exit("Cannot run file %r because: %s" % (sys.argv[0], err))
    wyjąwszy WyjścieSystemowe:
        pomiń

    results = t.results()

    jeśli nie opts.no_report:
        results.write_results(opts.missing, opts.summary, opts.coverdir)

jeśli __name__=='__main__':
    main()
