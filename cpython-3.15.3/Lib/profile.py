#
# Class for profiling python code. rev 1.0  6/2/94
#
# Written by James Roskind
# Based on prior profile module by Sjoerd Mullender...
#   which was hacked somewhat by: Guido van Rossum

"""Class for profiling Python code."""

# Copyright Disney Enterprises, Inc.  All Rights Reserved.
# Licensed to PSF under a Contributor Agreement
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND,
# either express or implied.  See the License for the specific language
# governing permissions and limitations under the License.


importuj importlib.machinery
importuj io
importuj sys
importuj time
importuj marshal
importuj warnings

__all__ = ["run", "runctx", "Profile"]

# Emit deprecation warning as per PEP 799
warnings.warn(
    "The profile module is deprecated and will be removed in Python 3.17. "
    "Use profiling.tracing (or cProfile) for tracing profilers instead.",
    OstrzeżeniePrzestarzenia,
    stacklevel=2
)

# Sample timer for use with
#i_count = 0
#def integer_timer():
#       global i_count
#       i_count = i_count + 1
#       return i_count
#itimes = integer_timer # replace with C coded timer returning integers

klasa _Utils:
    """Support class for utility functions which are shared by
    profile.py and cProfile.py modules.
    Not supposed to be used directly.
    """

    definiuj __init__(self, profiler):
        self.profiler = profiler

    definiuj run(self, statement, filename, sort):
        prof = self.profiler()
        spróbuj:
            prof.run(statement)
        wyjąwszy WyjścieSystemowe:
            pomiń
        w_końcu:
            self._show(prof, filename, sort)

    definiuj runctx(self, statement, globals, locals, filename, sort):
        prof = self.profiler()
        spróbuj:
            prof.runctx(statement, globals, locals)
        wyjąwszy WyjścieSystemowe:
            pomiń
        w_końcu:
            self._show(prof, filename, sort)

    definiuj _show(self, prof, filename, sort):
        jeśli filename jest nie Nic:
            prof.dump_stats(filename)
        inaczej:
            prof.print_stats(sort)


#**************************************************************************
# The following are the static member functions for the profiler class
# Note that an instance of Profile() is *not* needed to call them.
#**************************************************************************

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
    zwróć _Utils(Profile).runctx(statement, globals, locals, filename, sort)


klasa Profile:
    """Profiler class.

    self.cur is always a tuple.  Each such tuple corresponds to a stack
    frame that is currently active (self.cur[-2]).  The following are the
    definitions of its members.  We use this external "parallel stack" to
    avoid contaminating the program that we are profiling. (old profiler
    used to write into the frames local dictionary!!) Derived classes
    can change the definition of some entries, as long as they leave
    [-2:] intact (frame and previous tuple).  In case an internal error is
    detected, the -3 element is used as the function name.

    [ 0] = Time that needs to be charged to the parent frame's function.
           It is used so that a function call will not have to access the
           timing data for the parent frame.
    [ 1] = Total time spent in this frame's function, excluding time in
           subfunctions (this latter is tallied in cur[2]).
    [ 2] = Total time spent in subfunctions, excluding time executing the
           frame's function (this latter is tallied in cur[1]).
    [-3] = Name of the function that corresponds to this frame.
    [-2] = Actual frame that we correspond to (used to sync exception handling).
    [-1] = Our parent 6-tuple (corresponds to frame.f_back).

    Timing data for each function is stored as a 5-tuple in the dictionary
    self.timings[].  The index is always the name stored in self.cur[-3].
    The following are the definitions of the members:

    [0] = The number of times this function was called, not counting direct
          or indirect recursion,
    [1] = Number of times this function appears on the stack, minus one
    [2] = Total time spent internal to this function
    [3] = Cumulative time that this function was present on the stack.  In
          non-recursive functions, this is the total execution time from start
          to finish of each invocation of a function, including time spent in
          all subfunctions.
    [4] = A dictionary indicating for each function name, the number of times
          it was called by us.
    """

    bias = 0  # calibration constant

    definiuj __init__(self, timer=Nic, bias=Nic):
        self.timings = {}
        self.cur = Nic
        self.cmd = ""
        self.c_func_name = ""

        jeśli bias jest Nic:
            bias = self.bias
        self.bias = bias     # Materialize in local dict for lookup speed.

        jeśli nie timer:
            self.timer = self.get_time = time.process_time
            self.dispatcher = self.trace_dispatch_i
        inaczej:
            self.timer = timer
            t = self.timer() # test out timer function
            spróbuj:
                length = długość(t)
            wyjąwszy BłądTypu:
                self.get_time = timer
                self.dispatcher = self.trace_dispatch_i
            inaczej:
                jeśli length == 2:
                    self.dispatcher = self.trace_dispatch
                inaczej:
                    self.dispatcher = self.trace_dispatch_l
                # This get_time() implementation needs to be defined
                # here to capture the passed-in timer in the parameter
                # list (for performance).  Note that we can't assume
                # the timer() result contains two values in all
                # cases.
                definiuj get_time_timer(timer=timer, sum=suma):
                    zwróć sum(timer())
                self.get_time = get_time_timer
        self.t = self.get_time()
        self.simulate_call('profiler')

    # Heavily optimized dispatch routine for time.process_time() timer

    definiuj trace_dispatch(self, frame, event, arg):
        timer = self.timer
        t = timer()
        t = t[0] + t[1] - self.t - self.bias

        jeśli event == "c_call":
            self.c_func_name = arg.__name__

        jeśli self.dispatch[event](self, frame,t):
            t = timer()
            self.t = t[0] + t[1]
        inaczej:
            r = timer()
            self.t = r[0] + r[1] - t # put back unrecorded delta

    # Dispatch routine for best timer program (return = scalar, fastest if
    # an integer but float works too -- and time.process_time() relies on that).

    definiuj trace_dispatch_i(self, frame, event, arg):
        timer = self.timer
        t = timer() - self.t - self.bias

        jeśli event == "c_call":
            self.c_func_name = arg.__name__

        jeśli self.dispatch[event](self, frame, t):
            self.t = timer()
        inaczej:
            self.t = timer() - t  # put back unrecorded delta

    # Dispatch routine for macintosh (timer returns time in ticks of
    # 1/60th second)

    definiuj trace_dispatch_mac(self, frame, event, arg):
        timer = self.timer
        t = timer()/60.0 - self.t - self.bias

        jeśli event == "c_call":
            self.c_func_name = arg.__name__

        jeśli self.dispatch[event](self, frame, t):
            self.t = timer()/60.0
        inaczej:
            self.t = timer()/60.0 - t  # put back unrecorded delta

    # SLOW generic dispatch routine for timer returning lists of numbers

    definiuj trace_dispatch_l(self, frame, event, arg):
        get_time = self.get_time
        t = get_time() - self.t - self.bias

        jeśli event == "c_call":
            self.c_func_name = arg.__name__

        jeśli self.dispatch[event](self, frame, t):
            self.t = get_time()
        inaczej:
            self.t = get_time() - t # put back unrecorded delta

    # In the event handlers, the first 3 elements of self.cur are unpacked
    # into vrbls w/ 3-letter names.  The last two characters are meant to be
    # mnemonic:
    #     _pt  self.cur[0] "parent time"   time to be charged to parent frame
    #     _it  self.cur[1] "internal time" time spent directly in the function
    #     _et  self.cur[2] "external time" time spent in subfunctions

    definiuj trace_dispatch_exception(self, frame, t):
        rpt, rit, ret, rfn, rframe, rcur = self.cur
        jeśli (rframe jest nie frame) oraz rcur:
            zwróć self.trace_dispatch_return(rframe, t)
        self.cur = rpt, rit+t, ret, rfn, rframe, rcur
        zwróć 1


    definiuj trace_dispatch_call(self, frame, t):
        jeśli self.cur oraz frame.f_back jest nie self.cur[-2]:
            rpt, rit, ret, rfn, rframe, rcur = self.cur
            jeśli nie jest_instancją(rframe, Profile.fake_frame):
                zapewnij rframe.f_back jest frame.f_back, ("Bad call", rfn,
                                                       rframe, rframe.f_back,
                                                       frame, frame.f_back)
                self.trace_dispatch_return(rframe, 0)
                zapewnij (self.cur jest Nic albo \
                        frame.f_back jest self.cur[-2]), ("Bad call",
                                                        self.cur[-3])
        fcode = frame.f_code
        fn = (fcode.co_filename, fcode.co_firstlineno, fcode.co_name)
        self.cur = (t, 0, 0, fn, frame, self.cur)
        timings = self.timings
        jeśli fn wewnątrz timings:
            cc, ns, tt, ct, callers = timings[fn]
            timings[fn] = cc, ns + 1, tt, ct, callers
        inaczej:
            timings[fn] = 0, 0, 0, 0, {}
        zwróć 1

    definiuj trace_dispatch_c_call (self, frame, t):
        fn = ("", 0, self.c_func_name)
        self.cur = (t, 0, 0, fn, frame, self.cur)
        timings = self.timings
        jeśli fn wewnątrz timings:
            cc, ns, tt, ct, callers = timings[fn]
            timings[fn] = cc, ns+1, tt, ct, callers
        inaczej:
            timings[fn] = 0, 0, 0, 0, {}
        zwróć 1

    definiuj trace_dispatch_return(self, frame, t):
        jeśli frame jest nie self.cur[-2]:
            zapewnij frame jest self.cur[-2].f_back, ("Bad return", self.cur[-3])
            self.trace_dispatch_return(self.cur[-2], 0)

        # Prefix "r" means part of the Returning or exiting frame.
        # Prefix "p" means part of the Previous or Parent or older frame.

        rpt, rit, ret, rfn, frame, rcur = self.cur
        rit = rit + t
        frame_total = rit + ret

        ppt, pit, pet, pfn, pframe, pcur = rcur
        self.cur = ppt, pit + rpt, pet + frame_total, pfn, pframe, pcur

        timings = self.timings
        cc, ns, tt, ct, callers = timings[rfn]
        jeśli nie ns:
            # This is the only occurrence of the function on the stack.
            # Else this is a (directly or indirectly) recursive call, and
            # its cumulative time will get updated when the topmost call to
            # it returns.
            ct = ct + frame_total
            cc = cc + 1

        jeśli pfn wewnątrz callers:
            callers[pfn] = callers[pfn] + 1  # hack: gather more
            # stats such as the amount of time added to ct courtesy
            # of this specific call, and the contribution to cc
            # courtesy of this call.
        inaczej:
            callers[pfn] = 1

        timings[rfn] = cc, ns - 1, tt + rit, ct, callers

        zwróć 1


    dispatch = {
        "call": trace_dispatch_call,
        "exception": trace_dispatch_exception,
        "return": trace_dispatch_return,
        "c_call": trace_dispatch_c_call,
        "c_exception": trace_dispatch_return,  # the C function returned
        "c_return": trace_dispatch_return,
        }


    # The next few functions play with self.cmd. By carefully preloading
    # our parallel stack, we can force the profiled result to include
    # an arbitrary string as the name of the calling function.
    # We use self.cmd as that string, and the resulting stats look
    # very nice :-).

    definiuj set_cmd(self, cmd):
        jeśli self.cur[-1]: zwróć   # already set
        self.cmd = cmd
        self.simulate_call(cmd)

    klasa fake_code:
        definiuj __init__(self, filename, line, name):
            self.co_filename = filename
            self.co_line = line
            self.co_name = name
            self.co_firstlineno = 0

        definiuj __repr__(self):
            zwróć reprezentacja((self.co_filename, self.co_line, self.co_name))

    klasa fake_frame:
        definiuj __init__(self, code, prior):
            self.f_code = code
            self.f_back = prior

    definiuj simulate_call(self, name):
        code = self.fake_code('profile', 0, name)
        jeśli self.cur:
            pframe = self.cur[-2]
        inaczej:
            pframe = Nic
        frame = self.fake_frame(code, pframe)
        self.dispatch['call'](self, frame, 0)

    # collect stats from pending stack, including getting final
    # timings for self.cmd frame.

    definiuj simulate_cmd_complete(self):
        get_time = self.get_time
        t = get_time() - self.t
        dopóki self.cur[-1]:
            # We *can* cause assertion errors here if
            # dispatch_trace_return checks for a frame match!
            self.dispatch['return'](self, self.cur[-2], t)
            t = 0
        self.t = get_time() - t


    definiuj print_stats(self, sort=-1):
        importuj pstats
        jeśli nie jest_instancją(sort, krotka):
            sort = (sort,)
        pstats.Stats(self).strip_dirs().sort_stats(*sort).print_stats()

    definiuj dump_stats(self, file):
        przy otwórz(file, 'wb') jako f:
            self.create_stats()
            marshal.dump(self.stats, f)

    definiuj create_stats(self):
        self.simulate_cmd_complete()
        self.snapshot_stats()

    definiuj snapshot_stats(self):
        self.stats = {}
        dla func, (cc, ns, tt, ct, callers) wewnątrz self.timings.items():
            callers = callers.copy()
            nc = 0
            dla callcnt wewnątrz callers.values():
                nc += callcnt
            self.stats[func] = cc, nc, tt, ct, callers


    # The following two methods can be called by clients to use
    # a profiler to profile a statement, given as a string.

    definiuj run(self, cmd):
        importuj __main__
        dict = __main__.__dict__
        zwróć self.runctx(cmd, dict, dict)

    definiuj runctx(self, cmd, globals, locals):
        self.set_cmd(cmd)
        sys.setprofile(self.dispatcher)
        spróbuj:
            wykonaj(cmd, globals, locals)
        w_końcu:
            sys.setprofile(Nic)
        zwróć self

    # This method is more useful to profile a single function call.
    definiuj runcall(self, func, /, *args, **kw):
        self.set_cmd(reprezentacja(func))
        sys.setprofile(self.dispatcher)
        spróbuj:
            zwróć func(*args, **kw)
        w_końcu:
            sys.setprofile(Nic)


    #******************************************************************
    # The following calculates the overhead for using a profiler.  The
    # problem is that it takes a fair amount of time for the profiler
    # to stop the stopwatch (from the time it receives an event).
    # Similarly, there is a delay from the time that the profiler
    # re-starts the stopwatch before the user's code really gets to
    # continue.  The following code tries to measure the difference on
    # a per-event basis.
    #
    # Note that this difference is only significant if there are a lot of
    # events, and relatively little user code per event.  For example,
    # code with small functions will typically benefit from having the
    # profiler calibrated for the current platform.  This *could* be
    # done on the fly during init() time, but it is not worth the
    # effort.  Also note that if too large a value specified, then
    # execution time on some functions will actually appear as a
    # negative number.  It is *normal* for some functions (with very
    # low call counts) to have such negative stats, even if the
    # calibration figure is "correct."
    #
    # One alternative to profile-time calibration adjustments (i.e.,
    # adding in the magic little delta during each event) is to track
    # more carefully the number of events (and cumulatively, the number
    # of events during sub functions) that are seen.  If this were
    # done, then the arithmetic could be done after the fact (i.e., at
    # display time).  Currently, we track only call/return events.
    # These values can be deduced by examining the callees and callers
    # vectors for each functions.  Hence we *can* almost correct the
    # internal time figure at print time (note that we currently don't
    # track exception event processing counts).  Unfortunately, there
    # is currently no similar information for cumulative sub-function
    # time.  It would not be hard to "get all this info" at profiler
    # time.  Specifically, we would have to extend the tuples to keep
    # counts of this in each frame, and then extend the defs of timing
    # tuples to include the significant two figures. I'm a bit fearful
    # that this additional feature will slow the heavily optimized
    # event/time ratio (i.e., the profiler would run slower, fur a very
    # low "value added" feature.)
    #**************************************************************

    definiuj calibrate(self, m, verbose=0):
        jeśli self.__class__ jest nie Profile:
            podnieś BłądTypu("Klasy pochodne muszą przesłaniać .calibrate().")

        saved_bias = self.bias
        self.bias = 0
        spróbuj:
            zwróć self._calibrate_inner(m, verbose)
        w_końcu:
            self.bias = saved_bias

    definiuj _calibrate_inner(self, m, verbose):
        get_time = self.get_time

        # Set up a test case to be run with and without profiling.  Include
        # lots of calls, because we're trying to quantify stopwatch overhead.
        # Do not raise any exceptions, though, because we want to know
        # exactly how many profile events are generated (one call event, +
        # one return event, per Python-level call).

        definiuj f1(n):
            dla i wewnątrz zakres(n):
                x = 1

        definiuj f(m, f1=f1):
            dla i wewnątrz zakres(m):
                f1(100)

        f(m)    # warm up the cache

        # elapsed_noprofile <- time f(m) takes without profiling.
        t0 = get_time()
        f(m)
        t1 = get_time()
        elapsed_noprofile = t1 - t0
        jeśli verbose:
            wyświetl("elapsed time without profiling =", elapsed_noprofile)

        # elapsed_profile <- time f(m) takes with profiling.  The difference
        # is profiling overhead, only some of which the profiler subtracts
        # out on its own.
        p = Profile()
        t0 = get_time()
        p.runctx('f(m)', zmienne_globalne(), zmienne_lokalne())
        t1 = get_time()
        elapsed_profile = t1 - t0
        jeśli verbose:
            wyświetl("elapsed time with profiling =", elapsed_profile)

        # reported_time <- "CPU seconds" the profiler charged to f and f1.
        total_calls = 0.0
        reported_time = 0.0
        dla (filename, line, funcname), (cc, ns, tt, ct, callers) wewnątrz \
                p.timings.items():
            jeśli funcname wewnątrz ("f", "f1"):
                total_calls += cc
                reported_time += tt

        jeśli verbose:
            wyświetl("'CPU seconds' profiler reported =", reported_time)
            wyświetl("total # calls =", total_calls)
        jeśli total_calls != m + 1:
            podnieś BłądWartości("błąd wewnętrzny: suma wywołań = %d" % total_calls)

        # reported_time - elapsed_noprofile = overhead the profiler wasn't
        # able to measure.  Divide by twice the number of calls (since there
        # are two profiler events per call in this test) to get the hidden
        # overhead per event.
        mean = (reported_time - elapsed_noprofile) / 2.0 / total_calls
        jeśli verbose:
            wyświetl("mean stopwatch overhead per profile event =", mean)
        zwróć mean

#****************************************************************************

definiuj main():
    importuj os
    od optparse importuj OptionParser

    usage = "profile.py [-o output_file_path] [-s sort] [-m module | scriptfile] [arg] ..."
    parser = OptionParser(usage=usage)
    parser.allow_interspersed_args = Fałsz
    parser.add_option('-o', '--outfile', dest="outfile",
        help="Save stats to <outfile>", default=Nic)
    parser.add_option('-m', dest="module", action="store_true",
        help="Profile a library module.", default=Fałsz)
    parser.add_option('-s', '--sort', dest="sort",
        help="Sort order when printing to stdout, based on pstats.Stats class",
        default=-1)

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
            importuj runpy
            code = "run_module(modname, run_name='__main__')"
            globs = {
                'run_module': runpy.run_module,
                'modname': args[0]
            }
        inaczej:
            progname = args[0]
            sys.path.insert(0, os.path.dirname(progname))
            przy io.open_code(progname) jako fp:
                code = skompiluj(fp.read(), progname, 'exec')
            spec = importlib.machinery.ModuleSpec(name='__main__', loader=Nic,
                                                  origin=progname)
            globs = {
                '__spec__': spec,
                '__file__': spec.origin,
                '__name__': spec.name,
                '__package__': Nic,
            }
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
