"""Debugger basics"""

importuj fnmatch
importuj sys
importuj threading
importuj os
importuj weakref
od contextlib importuj contextmanager
od inspect importuj CO_GENERATOR, CO_COROUTINE, CO_ASYNC_GENERATOR

__all__ = ["BdbQuit", "Bdb", "Breakpoint"]

GENERATOR_AND_COROUTINE_FLAGS = CO_GENERATOR | CO_COROUTINE | CO_ASYNC_GENERATOR


klasa BdbQuit(Wyjątek):
    """Exception to give up completely."""


E = sys.monitoring.events

klasa _MonitoringTracer:
    EVENT_CALLBACK_MAP = {
        E.PY_START: 'call',
        E.PY_RESUME: 'call',
        E.PY_THROW: 'call',
        E.LINE: 'line',
        E.JUMP: 'jump',
        E.PY_RETURN: 'return',
        E.PY_YIELD: 'return',
        E.PY_UNWIND: 'unwind',
        E.RAISE: 'exception',
        E.STOP_ITERATION: 'exception',
        E.INSTRUCTION: 'opcode',
    }

    GLOBAL_EVENTS = E.PY_START | E.PY_RESUME | E.PY_THROW | E.PY_UNWIND | E.RAISE
    LOCAL_EVENTS = E.LINE | E.JUMP | E.PY_RETURN | E.PY_YIELD | E.STOP_ITERATION

    definiuj __init__(self):
        self._tool_id = sys.monitoring.DEBUGGER_ID
        self._name = 'bdbtracer'
        self._tracefunc = Nic
        self._disable_current_event = Fałsz
        self._tracing_thread = Nic
        self._enabled = Fałsz

    definiuj start_trace(self, tracefunc):
        self._tracefunc = tracefunc
        self._tracing_thread = threading.current_thread()
        curr_tool = sys.monitoring.get_tool(self._tool_id)
        jeśli curr_tool jest Nic:
            sys.monitoring.use_tool_id(self._tool_id, self._name)
        albo_jeśli curr_tool == self._name:
            sys.monitoring.clear_tool_id(self._tool_id)
        inaczej:
            podnieś BłądWartości('Inny debugger korzysta z narzędzia monitorowania')
        E = sys.monitoring.events
        all_events = 0
        dla event, cb_name wewnątrz self.EVENT_CALLBACK_MAP.items():
            callback = self.callback_wrapper(pobierz_atrybut(self, f'{cb_name}_callback'), event)
            sys.monitoring.register_callback(self._tool_id, event, callback)
            jeśli event != E.INSTRUCTION:
                all_events |= event
        self.update_local_events()
        sys.monitoring.set_events(self._tool_id, self.GLOBAL_EVENTS)
        self._enabled = Prawda

    definiuj stop_trace(self):
        self._enabled = Fałsz
        self._tracing_thread = Nic
        curr_tool = sys.monitoring.get_tool(self._tool_id)
        jeśli curr_tool != self._name:
            zwróć
        sys.monitoring.clear_tool_id(self._tool_id)
        sys.monitoring.free_tool_id(self._tool_id)

    definiuj disable_current_event(self):
        self._disable_current_event = Prawda

    definiuj restart_events(self):
        jeśli sys.monitoring.get_tool(self._tool_id) == self._name:
            sys.monitoring.restart_events()

    definiuj callback_wrapper(self, func, event):
        importuj functools

        @functools.wraps(func)
        definiuj wrapper(*args):
            jeśli self._tracing_thread != threading.current_thread():
                zwróć
            spróbuj:
                frame = sys._getframe().f_back
                ret = func(frame, *args)
                jeśli self._enabled oraz frame.f_trace:
                    self.update_local_events()
                jeśli (
                    self._disable_current_event
                    oraz event nie wewnątrz (E.PY_THROW, E.PY_UNWIND, E.RAISE)
                ):
                    zwróć sys.monitoring.DISABLE
                inaczej:
                    zwróć ret
            wyjąwszy BłądPodstawowy:
                self.stop_trace()
                sys._getframe().f_back.f_trace = Nic
                podnieś
            w_końcu:
                self._disable_current_event = Fałsz

        zwróć wrapper

    definiuj call_callback(self, frame, code, *args):
        local_tracefunc = self._tracefunc(frame, 'call', Nic)
        jeśli local_tracefunc jest nie Nic:
            frame.f_trace = local_tracefunc
            jeśli self._enabled:
                sys.monitoring.set_local_events(self._tool_id, code, self.LOCAL_EVENTS)

    definiuj return_callback(self, frame, code, offset, retval):
        jeśli frame.f_trace:
            frame.f_trace(frame, 'return', retval)

    definiuj unwind_callback(self, frame, code, *args):
        jeśli frame.f_trace:
            frame.f_trace(frame, 'return', Nic)

    definiuj line_callback(self, frame, code, *args):
        jeśli frame.f_trace oraz frame.f_trace_lines:
            frame.f_trace(frame, 'line', Nic)

    definiuj jump_callback(self, frame, code, inst_offset, dest_offset):
        jeśli dest_offset > inst_offset:
            zwróć sys.monitoring.DISABLE
        inst_lineno = self._get_lineno(code, inst_offset)
        dest_lineno = self._get_lineno(code, dest_offset)
        jeśli inst_lineno != dest_lineno:
            zwróć sys.monitoring.DISABLE
        jeśli frame.f_trace oraz frame.f_trace_lines:
            frame.f_trace(frame, 'line', Nic)

    definiuj exception_callback(self, frame, code, offset, exc):
        jeśli frame.f_trace:
            jeśli exc.__traceback__ oraz ma_atrybut(exc.__traceback__, 'tb_frame'):
                tb = exc.__traceback__
                dopóki tb:
                    jeśli tb.tb_frame.f_locals.get('self') jest self:
                        zwróć
                    tb = tb.tb_next
            frame.f_trace(frame, 'exception', (rodzaj(exc), exc, exc.__traceback__))

    definiuj opcode_callback(self, frame, code, offset):
        jeśli frame.f_trace oraz frame.f_trace_opcodes:
            frame.f_trace(frame, 'opcode', Nic)

    definiuj update_local_events(self, frame=Nic):
        jeśli sys.monitoring.get_tool(self._tool_id) != self._name:
            zwróć
        jeśli frame jest Nic:
            frame = sys._getframe().f_back
        dopóki frame jest nie Nic:
            jeśli frame.f_trace jest nie Nic:
                jeśli frame.f_trace_opcodes:
                    events = self.LOCAL_EVENTS | E.INSTRUCTION
                inaczej:
                    events = self.LOCAL_EVENTS
                sys.monitoring.set_local_events(self._tool_id, frame.f_code, events)
            frame = frame.f_back

    definiuj _get_lineno(self, code, offset):
        importuj dis
        last_lineno = Nic
        dla start, lineno wewnątrz dis.findlinestarts(code):
            jeśli offset < start:
                zwróć last_lineno
            last_lineno = lineno
        zwróć last_lineno


klasa Bdb:
    """Generic Python debugger base class.

    This class takes care of details of the trace facility;
    a derived class should implement user interaction.
    The standard debugger class (pdb.Pdb) is an example.

    The optional skip argument must be an iterable of glob-style
    module name patterns.  The debugger will not step into frames
    that originate in a module that matches one of these patterns.
    Whether a frame is considered to originate in a certain module
    is determined by the __name__ in the frame globals.
    """

    definiuj __init__(self, skip=Nic, backend='settrace'):
        self.skip = zbiór(skip) jeśli skip inaczej Nic
        self.breaks = {}
        self.fncache = {}
        self.frame_trace_lines_opcodes = {}
        self.frame_returning = Nic
        self.trace_opcodes = Fałsz
        self.enterframe = Nic
        self.cmdframe = Nic
        self.cmdlineno = Nic
        self.code_linenos = weakref.WeakKeyDictionary()
        self.backend = backend
        jeśli backend == 'monitoring':
            self.monitoring_tracer = _MonitoringTracer()
        albo_jeśli backend == 'settrace':
            self.monitoring_tracer = Nic
        inaczej:
            podnieś BłądWartości(f"Nieprawidłowy backend '{backend}'")

        self._load_breaks()

    definiuj canonic(self, filename):
        """Return canonical form of filename.

        For real filenames, the canonical form is a case-normalized (on
        case insensitive filesystems) absolute path.  'Filenames' with
        angle brackets, such as "<stdin>", generated in interactive
        mode, are returned unchanged.
        """
        jeśli filename == "<" + filename[1:-1] + ">":
            zwróć filename
        canonic = self.fncache.get(filename)
        jeśli nie canonic:
            canonic = os.path.abspath(filename)
            canonic = os.path.normcase(canonic)
            self.fncache[filename] = canonic
        zwróć canonic

    definiuj start_trace(self):
        jeśli self.monitoring_tracer:
            self.monitoring_tracer.start_trace(self.trace_dispatch)
        inaczej:
            sys.settrace(self.trace_dispatch)

    definiuj stop_trace(self):
        jeśli self.monitoring_tracer:
            self.monitoring_tracer.stop_trace()
        inaczej:
            sys.settrace(Nic)

    definiuj reset(self):
        """Set values of attributes as ready to start debugging."""
        importuj linecache
        linecache.checkcache()
        self.botframe = Nic
        self._set_stopinfo(Nic, Nic)

    @contextmanager
    definiuj set_enterframe(self, frame):
        self.enterframe = frame
        wydaj
        self.enterframe = Nic

    definiuj trace_dispatch(self, frame, event, arg):
        """Dispatch a trace function for debugged frames based on the event.

        This function is installed as the trace function for debugged
        frames. Its return value is the new trace function, which is
        usually itself. The default implementation decides how to
        dispatch a frame, depending on the type of event (passed in as a
        string) that is about to be executed.

        The event can be one of the following:
            line: A new line of code is going to be executed.
            call: A function is about to be called or another code block
                  is entered.
            return: A function or other code block is about to return.
            exception: An exception has occurred.

        For all the events, specialized functions (see the dispatch_*()
        methods) are called.

        The arg parameter depends on the previous event.
        """

        przy self.set_enterframe(frame):
            jeśli self.quitting:
                zwróć # None
            jeśli event == 'line':
                zwróć self.dispatch_line(frame)
            jeśli event == 'call':
                zwróć self.dispatch_call(frame, arg)
            jeśli event == 'return':
                zwróć self.dispatch_return(frame, arg)
            jeśli event == 'exception':
                zwróć self.dispatch_exception(frame, arg)
            jeśli event == 'opcode':
                zwróć self.dispatch_opcode(frame, arg)
            wyświetl('bdb.Bdb.dispatch: unknown debugging event:', reprezentacja(event))
            zwróć self.trace_dispatch

    definiuj dispatch_line(self, frame):
        """Invoke user function and return trace function for line event.

        If the debugger stops on the current line, invoke
        self.user_line(). Raise BdbQuit if self.quitting is set.
        Return self.trace_dispatch to continue tracing in this scope.
        """
        # GH-136057
        # For line events, we don't want to stop at the same line where
        # the latest next/step command was issued.
        jeśli (self.stop_here(frame) albo self.break_here(frame)) oraz nie (
            self.cmdframe == frame oraz self.cmdlineno == frame.f_lineno
        ):
            self.user_line(frame)
            self.restart_events()
            jeśli self.quitting: podnieś BdbQuit
        albo_jeśli nie self.get_break(frame.f_code.co_filename, frame.f_lineno):
            self.disable_current_event()
        zwróć self.trace_dispatch

    definiuj dispatch_call(self, frame, arg):
        """Invoke user function and return trace function for call event.

        If the debugger stops on this function call, invoke
        self.user_call(). Raise BdbQuit if self.quitting is set.
        Return self.trace_dispatch to continue tracing in this scope.
        """
        # XXX 'arg' is no longer used
        jeśli self.botframe jest Nic:
            # First call of dispatch since reset()
            self.botframe = frame.f_back # (CT) Note that this may also be None!
            zwróć self.trace_dispatch
        jeśli nie (self.stop_here(frame) albo self.break_anywhere(frame)):
            # We already know there's no breakpoint in this function
            # If it's a next/until/return command, we don't need any CALL event
            # and we don't need to set the f_trace on any new frame.
            # If it's a step command, it must either hit stop_here, or skip the
            # whole module. Either way, we don't need the CALL event here.
            self.disable_current_event()
            zwróć # None
        # Ignore call events in generator except when stepping.
        jeśli self.stopframe oraz frame.f_code.co_flags & GENERATOR_AND_COROUTINE_FLAGS:
            zwróć self.trace_dispatch
        self.user_call(frame, arg)
        self.restart_events()
        jeśli self.quitting: podnieś BdbQuit
        zwróć self.trace_dispatch

    definiuj dispatch_return(self, frame, arg):
        """Invoke user function and return trace function for return event.

        If the debugger stops on this function return, invoke
        self.user_return(). Raise BdbQuit if self.quitting is set.
        Return self.trace_dispatch to continue tracing in this scope.
        """
        jeśli self.stop_here(frame) albo frame == self.returnframe:
            # Ignore return events in generator except when stepping.
            jeśli self.stopframe oraz frame.f_code.co_flags & GENERATOR_AND_COROUTINE_FLAGS:
                # It's possible to trigger a StopIteration exception in
                # the caller so we must set the trace function in the caller
                self._set_caller_tracefunc(frame)
                zwróć self.trace_dispatch
            spróbuj:
                self.frame_returning = frame
                self.user_return(frame, arg)
                self.restart_events()
            w_końcu:
                self.frame_returning = Nic
            jeśli self.quitting: podnieś BdbQuit
            # The user issued a 'next' or 'until' command.
            jeśli self.stopframe jest frame oraz self.stoplineno != -1:
                self._set_stopinfo(Nic, Nic)
            # The previous frame might not have f_trace set, unless we are
            # issuing a command that does not expect to stop, we should set
            # f_trace
            jeśli self.stoplineno != -1:
                self._set_caller_tracefunc(frame)
        zwróć self.trace_dispatch

    definiuj dispatch_exception(self, frame, arg):
        """Invoke user function and return trace function for exception event.

        If the debugger stops on this exception, invoke
        self.user_exception(). Raise BdbQuit if self.quitting is set.
        Return self.trace_dispatch to continue tracing in this scope.
        """
        jeśli self.stop_here(frame):
            # When stepping with next/until/return in a generator frame, skip
            # the internal StopIteration exception (with no traceback)
            # triggered by a subiterator run with the 'yield from' statement.
            jeśli nie (frame.f_code.co_flags & GENERATOR_AND_COROUTINE_FLAGS
                    oraz arg[0] jest ZatrzymanieIteracji oraz arg[2] jest Nic):
                self.user_exception(frame, arg)
                self.restart_events()
                jeśli self.quitting: podnieś BdbQuit
        # Stop at the StopIteration or GeneratorExit exception when the user
        # has set stopframe in a generator by issuing a return command, or a
        # next/until command at the last statement in the generator before the
        # exception.
        albo_jeśli (self.stopframe oraz frame jest nie self.stopframe
                oraz self.stopframe.f_code.co_flags & GENERATOR_AND_COROUTINE_FLAGS
                oraz arg[0] wewnątrz (ZatrzymanieIteracji, WyjścieGeneratora)):
            self.user_exception(frame, arg)
            self.restart_events()
            jeśli self.quitting: podnieś BdbQuit

        zwróć self.trace_dispatch

    definiuj dispatch_opcode(self, frame, arg):
        """Invoke user function and return trace function for opcode event.
        If the debugger stops on the current opcode, invoke
        self.user_opcode(). Raise BdbQuit if self.quitting is set.
        Return self.trace_dispatch to continue tracing in this scope.

        Opcode event will always trigger the user callback. For now the only
        opcode event is from an inline set_trace() and we want to stop there
        unconditionally.
        """
        self.user_opcode(frame)
        self.restart_events()
        jeśli self.quitting: podnieś BdbQuit
        zwróć self.trace_dispatch

    # Normally derived classes don't override the following
    # methods, but they may if they want to redefine the
    # definition of stopping and breakpoints.

    definiuj is_skipped_module(self, module_name):
        "Return True if module_name matches any skip pattern."
        jeśli module_name jest Nic:  # some modules do not have names
            zwróć Fałsz
        dla pattern wewnątrz self.skip:
            jeśli fnmatch.fnmatch(module_name, pattern):
                zwróć Prawda
        zwróć Fałsz

    definiuj stop_here(self, frame):
        "Return True if frame is below the starting frame in the stack."
        # (CT) stopframe may now also be None, see dispatch_call.
        # (CT) the former test for None is therefore removed from here.
        jeśli self.skip oraz \
               self.is_skipped_module(frame.f_globals.get('__name__')):
            zwróć Fałsz
        jeśli frame jest self.stopframe:
            jeśli self.stoplineno == -1:
                zwróć Fałsz
            zwróć frame.f_lineno >= self.stoplineno
        jeśli nie self.stopframe:
            zwróć Prawda
        zwróć Fałsz

    definiuj break_here(self, frame):
        """Return True if there is an effective breakpoint for this line.

        Check for line or function breakpoint and if in effect.
        Delete temporary breakpoints if effective() says to.
        """
        filename = self.canonic(frame.f_code.co_filename)
        jeśli filename nie wewnątrz self.breaks:
            zwróć Fałsz
        lineno = frame.f_lineno
        jeśli lineno nie wewnątrz self.breaks[filename]:
            # The line itself has no breakpoint, but maybe the line is the
            # first line of a function with breakpoint set by function name.
            lineno = frame.f_code.co_firstlineno
            jeśli lineno nie wewnątrz self.breaks[filename]:
                zwróć Fałsz

        # flag says ok to delete temp. bp
        (bp, flag) = effective(filename, lineno, frame)
        jeśli bp:
            self.currentbp = bp.number
            jeśli (flag oraz bp.temporary):
                self.do_clear(tekst(bp.number))
            zwróć Prawda
        inaczej:
            zwróć Fałsz

    definiuj do_clear(self, arg):
        """Remove temporary breakpoint.

        Must implement in derived classes or get NotImplementedError.
        """
        podnieś BłądNiezaimplementowania("klasa pochodna bdb musi implementować do_clear()")

    definiuj break_anywhere(self, frame):
        """Return True if there is any breakpoint in that frame
        """
        filename = self.canonic(frame.f_code.co_filename)
        jeśli filename nie wewnątrz self.breaks:
            zwróć Fałsz
        dla lineno wewnątrz self.breaks[filename]:
            jeśli self._lineno_in_frame(lineno, frame):
                zwróć Prawda
        zwróć Fałsz

    definiuj _lineno_in_frame(self, lineno, frame):
        """Return True if the line number is in the frame's code object.
        """
        code = frame.f_code
        jeśli lineno < code.co_firstlineno:
            zwróć Fałsz
        jeśli code nie wewnątrz self.code_linenos:
            self.code_linenos[code] = zbiór(lineno dla _, _, lineno wewnątrz code.co_lines())
        zwróć lineno wewnątrz self.code_linenos[code]

    # Derived classes should override the user_* methods
    # to gain control.

    definiuj user_call(self, frame, argument_list):
        """Called if we might stop in a function."""
        pomiń

    definiuj user_line(self, frame):
        """Called when we stop or break at a line."""
        pomiń

    definiuj user_return(self, frame, return_value):
        """Called when a return trap is set here."""
        pomiń

    definiuj user_exception(self, frame, exc_info):
        """Called when we stop on an exception."""
        pomiń

    definiuj user_opcode(self, frame):
        """Called when we are about to execute an opcode."""
        pomiń

    definiuj _set_trace_opcodes(self, trace_opcodes):
        jeśli trace_opcodes != self.trace_opcodes:
            self.trace_opcodes = trace_opcodes
            frame = self.enterframe
            dopóki frame jest nie Nic:
                frame.f_trace_opcodes = trace_opcodes
                jeśli frame jest self.botframe:
                    przerwij
                frame = frame.f_back
            jeśli self.monitoring_tracer:
                self.monitoring_tracer.update_local_events()

    definiuj _set_stopinfo(self, stopframe, returnframe, stoplineno=0, opcode=Fałsz,
                      cmdframe=Nic, cmdlineno=Nic):
        """Set the attributes for stopping.

        If stoplineno is greater than or equal to 0, then stop at line
        greater than or equal to the stopline.  If stoplineno is -1, then
        don't stop at all.
        """
        self.stopframe = stopframe
        self.returnframe = returnframe
        self.quitting = Fałsz
        # stoplineno >= 0 means: stop at line >= the stoplineno
        # stoplineno -1 means: don't stop at all
        self.stoplineno = stoplineno
        # cmdframe/cmdlineno is the frame/line number when the user issued
        # step/next commands.
        self.cmdframe = cmdframe
        self.cmdlineno = cmdlineno
        self._set_trace_opcodes(opcode)

    definiuj _set_caller_tracefunc(self, current_frame):
        # Issue #13183: pdb skips frames after hitting a breakpoint and running
        # step commands.
        # Restore the trace function in the caller (that may not have been set
        # for performance reasons) when returning from the current frame, unless
        # the caller is the botframe.
        caller_frame = current_frame.f_back
        jeśli caller_frame oraz nie caller_frame.f_trace oraz caller_frame jest nie self.botframe:
            caller_frame.f_trace = self.trace_dispatch

    # Derived classes and clients can call the following methods
    # to affect the stepping state.

    definiuj set_until(self, frame, lineno=Nic):
        """Stop when the line with the lineno greater than the current one is
        reached or when returning from current frame."""
        # the name "until" is borrowed from gdb
        jeśli lineno jest Nic:
            lineno = frame.f_lineno + 1
        self._set_stopinfo(frame, frame, lineno,
                           cmdframe=frame, cmdlineno=frame.f_lineno)

    definiuj set_step(self):
        """Stop after one line of code."""
        # set_step() could be called from signal handler so enterframe might be None
        self._set_stopinfo(Nic, Nic, cmdframe=self.enterframe,
                           cmdlineno=pobierz_atrybut(self.enterframe, 'f_lineno', Nic))

    definiuj set_stepinstr(self):
        """Stop before the next instruction."""
        self._set_stopinfo(Nic, Nic, opcode=Prawda)

    definiuj set_next(self, frame):
        """Stop on the next line in or below the given frame."""
        self._set_stopinfo(frame, Nic, cmdframe=frame, cmdlineno=frame.f_lineno)

    definiuj set_return(self, frame):
        """Stop when returning from the given frame."""
        jeśli frame.f_code.co_flags & GENERATOR_AND_COROUTINE_FLAGS:
            self._set_stopinfo(frame, frame, -1)
        inaczej:
            self._set_stopinfo(frame.f_back, frame)

    definiuj set_trace(self, frame=Nic):
        """Start debugging from frame.

        If frame is not specified, debugging starts from caller's frame.
        """

        jeśli self.enterframe jest nie Nic:
            # If self.enterframe is not None, it means we are already in
            # dispatched functions. Tracing is disabled when calling a
            # trace function, so we just skip this set_trace() call.
            zwróć

        self.stop_trace()
        jeśli frame jest Nic:
            frame = sys._getframe().f_back
        self.reset()
        przy self.set_enterframe(frame):
            dopóki frame:
                frame.f_trace = self.trace_dispatch
                self.botframe = frame
                self.frame_trace_lines_opcodes[frame] = (frame.f_trace_lines, frame.f_trace_opcodes)
                # We need f_trace_lines == True for the debugger to work
                frame.f_trace_lines = Prawda
                frame = frame.f_back
            self.set_stepinstr()
            self.enterframe = Nic
        self.start_trace()

    definiuj set_continue(self):
        """Stop only at breakpoints or when finished.

        If there are no breakpoints, set the system trace function to None.
        """
        # Don't stop except at breakpoints or when finished
        self._set_stopinfo(self.botframe, Nic, -1)
        jeśli nie self.breaks:
            # no breakpoints; run without debugger overhead
            self.stop_trace()
            frame = sys._getframe().f_back
            dopóki frame oraz frame jest nie self.botframe:
                usuń frame.f_trace
                frame = frame.f_back
            dla frame, (trace_lines, trace_opcodes) wewnątrz self.frame_trace_lines_opcodes.items():
                frame.f_trace_lines, frame.f_trace_opcodes = trace_lines, trace_opcodes
            jeśli self.backend == 'monitoring':
                self.monitoring_tracer.update_local_events()
            self.frame_trace_lines_opcodes = {}

    definiuj set_quit(self):
        """Set quitting attribute to True.

        Raises BdbQuit exception in the next call to a dispatch_*() method.
        """
        self.stopframe = self.botframe
        self.returnframe = Nic
        self.quitting = Prawda
        self.stop_trace()

    # Derived classes and clients can call the following methods
    # to manipulate breakpoints.  These methods return an
    # error message if something went wrong, None if all is well.
    # Set_break prints out the breakpoint line and file:lineno.
    # Call self.get_*break*() to see the breakpoints or better
    # for bp in Breakpoint.bpbynumber: if bp: bp.bpprint().

    definiuj _add_to_breaks(self, filename, lineno):
        """Add breakpoint to breaks, if not already there."""
        bp_linenos = self.breaks.setdefault(filename, [])
        jeśli lineno nie wewnątrz bp_linenos:
            bp_linenos.append(lineno)

    definiuj set_break(self, filename, lineno, temporary=Fałsz, cond=Nic,
                  funcname=Nic):
        """Set a new breakpoint for filename:lineno.

        If lineno doesn't exist for the filename, return an error message.
        The filename should be in canonical form.
        """
        filename = self.canonic(filename)
        importuj linecache # Import as late as possible
        line = linecache.getline(filename, lineno)
        jeśli nie line:
            zwróć 'Line %s:%d does not exist' % (filename, lineno)
        self._add_to_breaks(filename, lineno)
        bp = Breakpoint(filename, lineno, temporary, cond, funcname)
        # After we set a new breakpoint, we need to search through all frames
        # and set f_trace to trace_dispatch if there could be a breakpoint in
        # that frame.
        frame = self.enterframe
        dopóki frame:
            jeśli self.break_anywhere(frame):
                frame.f_trace = self.trace_dispatch
            frame = frame.f_back
        zwróć Nic

    definiuj _load_breaks(self):
        """Apply all breakpoints (set in other instances) to this one.

        Populates this instance's breaks list from the Breakpoint class's
        list, which can have breakpoints set by another Bdb instance. This
        is necessary for interactive sessions to keep the breakpoints
        active across multiple calls to run().
        """
        dla (filename, lineno) wewnątrz Breakpoint.bplist.keys():
            self._add_to_breaks(filename, lineno)

    definiuj _prune_breaks(self, filename, lineno):
        """Prune breakpoints for filename:lineno.

        A list of breakpoints is maintained in the Bdb instance and in
        the Breakpoint class.  If a breakpoint in the Bdb instance no
        longer exists in the Breakpoint class, then it's removed from the
        Bdb instance.
        """
        jeśli (filename, lineno) nie wewnątrz Breakpoint.bplist:
            self.breaks[filename].remove(lineno)
        jeśli nie self.breaks[filename]:
            usuń self.breaks[filename]

    definiuj clear_break(self, filename, lineno):
        """Delete breakpoints for filename:lineno.

        If no breakpoints were set, return an error message.
        """
        filename = self.canonic(filename)
        jeśli filename nie wewnątrz self.breaks:
            zwróć 'There are no breakpoints in %s' % filename
        jeśli lineno nie wewnątrz self.breaks[filename]:
            zwróć 'There is no breakpoint at %s:%d' % (filename, lineno)
        # If there's only one bp in the list for that file,line
        # pair, then remove the breaks entry
        dla bp wewnątrz Breakpoint.bplist[filename, lineno][:]:
            bp.deleteMe()
        self._prune_breaks(filename, lineno)
        zwróć Nic

    definiuj clear_bpbynumber(self, arg):
        """Delete a breakpoint by its index in Breakpoint.bpbynumber.

        If arg is invalid, return an error message.
        """
        spróbuj:
            bp = self.get_bpbynumber(arg)
        wyjąwszy BłądWartości jako err:
            zwróć tekst(err)
        bp.deleteMe()
        self._prune_breaks(bp.file, bp.line)
        zwróć Nic

    definiuj clear_all_file_breaks(self, filename):
        """Delete all breakpoints in filename.

        If none were set, return an error message.
        """
        filename = self.canonic(filename)
        jeśli filename nie wewnątrz self.breaks:
            zwróć 'There are no breakpoints in %s' % filename
        dla line wewnątrz self.breaks[filename]:
            blist = Breakpoint.bplist[filename, line]
            dla bp wewnątrz blist[:]:
                bp.deleteMe()
        usuń self.breaks[filename]
        zwróć Nic

    definiuj clear_all_breaks(self):
        """Delete all existing breakpoints.

        If none were set, return an error message.
        """
        jeśli nie self.breaks:
            zwróć 'There are no breakpoints'
        dla bp wewnątrz Breakpoint.bpbynumber:
            jeśli bp:
                bp.deleteMe()
        self.breaks = {}
        zwróć Nic

    definiuj get_bpbynumber(self, arg):
        """Return a breakpoint by its index in Breakpoint.bybpnumber.

        For invalid arg values or if the breakpoint doesn't exist,
        raise a ValueError.
        """
        jeśli nie arg:
            podnieś BłądWartości('Oczekiwano numeru punktu przerwania')
        spróbuj:
            number = liczba_całkowita(arg)
        wyjąwszy BłądWartości:
            podnieś BłądWartości('Numer breakpointu %s nie jest liczbą' % arg) od Nic
        spróbuj:
            bp = Breakpoint.bpbynumber[number]
        wyjąwszy BłądIndeksu:
            podnieś BłądWartości('Numer breakpointu %d poza zakresem' % number) od Nic
        jeśli bp jest Nic:
            podnieś BłądWartości('Breakpoint %d jest już usunięty' % number)
        zwróć bp

    definiuj get_break(self, filename, lineno):
        """Return True if there is a breakpoint for filename:lineno."""
        filename = self.canonic(filename)
        zwróć filename wewnątrz self.breaks oraz \
            lineno wewnątrz self.breaks[filename]

    definiuj get_breaks(self, filename, lineno):
        """Return all breakpoints for filename:lineno.

        If no breakpoints are set, return an empty list.
        """
        filename = self.canonic(filename)
        zwróć filename wewnątrz self.breaks oraz \
            lineno wewnątrz self.breaks[filename] oraz \
            Breakpoint.bplist[filename, lineno] albo []

    definiuj get_file_breaks(self, filename):
        """Return all lines with breakpoints for filename.

        If no breakpoints are set, return an empty list.
        """
        filename = self.canonic(filename)
        jeśli filename wewnątrz self.breaks:
            zwróć self.breaks[filename]
        inaczej:
            zwróć []

    definiuj get_all_breaks(self):
        """Return all breakpoints that are set."""
        zwróć self.breaks

    # Derived classes and clients can call the following method
    # to get a data structure representing a stack trace.

    definiuj get_stack(self, f, t):
        """Return a list of (frame, lineno) in a stack trace and a size.

        List starts with original calling frame, if there is one.
        Size may be number of frames above or below f.
        """
        stack = []
        jeśli t oraz t.tb_frame jest f:
            t = t.tb_next
        dopóki f jest nie Nic:
            stack.append((f, f.f_lineno))
            jeśli f jest self.botframe:
                przerwij
            f = f.f_back
        stack.reverse()
        i = maksimum(0, długość(stack) - 1)
        dopóki t jest nie Nic:
            stack.append((t.tb_frame, t.tb_lineno))
            t = t.tb_next
        jeśli f jest Nic:
            i = maksimum(0, długość(stack) - 1)
        zwróć stack, i

    definiuj format_stack_entry(self, frame_lineno, lprefix=': '):
        """Return a string with information about a stack entry.

        The stack entry frame_lineno is a (frame, lineno) tuple.  The
        return string contains the canonical filename, the function name
        or '<lambda>', the input arguments, the return value, and the
        line of code (if it exists).

        """
        importuj linecache, reprlib
        frame, lineno = frame_lineno
        filename = self.canonic(frame.f_code.co_filename)
        s = '%s(%r)' % (filename, lineno)
        jeśli frame.f_code.co_name:
            s += frame.f_code.co_name
        inaczej:
            s += "<lambda>"
        s += '()'
        jeśli '__return__' wewnątrz frame.f_locals:
            rv = frame.f_locals['__return__']
            s += '->'
            s += reprlib.repr(rv)
        jeśli lineno jest nie Nic:
            line = linecache.getline(filename, lineno, frame.f_globals)
            jeśli line:
                s += lprefix + line.strip()
        inaczej:
            s += f'{lprefix}Warning: lineno is None'
        zwróć s

    definiuj disable_current_event(self):
        """Disable the current event."""
        jeśli self.backend == 'monitoring':
            self.monitoring_tracer.disable_current_event()

    definiuj restart_events(self):
        """Restart all events."""
        jeśli self.backend == 'monitoring':
            self.monitoring_tracer.restart_events()

    # The following methods can be called by clients to use
    # a debugger to debug a statement or an expression.
    # Both can be given as a string, or a code object.

    definiuj run(self, cmd, globals=Nic, locals=Nic):
        """Debug a statement executed via the exec() function.

        globals defaults to __main__.dict; locals defaults to globals.
        """
        jeśli globals jest Nic:
            importuj __main__
            globals = __main__.__dict__
        jeśli locals jest Nic:
            locals = globals
        self.reset()
        jeśli jest_instancją(cmd, tekst):
            cmd = skompiluj(cmd, "<string>", "exec")
        self.start_trace()
        spróbuj:
            wykonaj(cmd, globals, locals)
        wyjąwszy BdbQuit:
            pomiń
        w_końcu:
            self.quitting = Prawda
            self.stop_trace()

    definiuj runeval(self, expr, globals=Nic, locals=Nic):
        """Debug an expression executed via the eval() function.

        globals defaults to __main__.dict; locals defaults to globals.
        """
        jeśli globals jest Nic:
            importuj __main__
            globals = __main__.__dict__
        jeśli locals jest Nic:
            locals = globals
        self.reset()
        self.start_trace()
        spróbuj:
            zwróć oblicz(expr, globals, locals)
        wyjąwszy BdbQuit:
            pomiń
        w_końcu:
            self.quitting = Prawda
            self.stop_trace()

    definiuj runctx(self, cmd, globals, locals):
        """For backwards-compatibility.  Defers to run()."""
        # B/W compatibility
        self.run(cmd, globals, locals)

    # This method is more useful to debug a single function call.

    definiuj runcall(self, func, /, *args, **kwds):
        """Debug a single function call.

        Return the result of the function call.
        """
        self.reset()
        self.start_trace()
        res = Nic
        spróbuj:
            res = func(*args, **kwds)
        wyjąwszy BdbQuit:
            pomiń
        w_końcu:
            self.quitting = Prawda
            self.stop_trace()
        zwróć res


definiuj set_trace():
    """Start debugging with a Bdb instance from the caller's frame."""
    Bdb().set_trace()


klasa Breakpoint:
    """Breakpoint class.

    Implements temporary breakpoints, ignore counts, disabling and
    (re)-enabling, and conditionals.

    Breakpoints are indexed by number through bpbynumber and by
    the (file, line) tuple using bplist.  The former points to a
    single instance of class Breakpoint.  The latter points to a
    list of such instances since there may be more than one
    breakpoint per line.

    When creating a breakpoint, its associated filename should be
    in canonical form.  If funcname is defined, a breakpoint hit will be
    counted when the first line of that function is executed.  A
    conditional breakpoint always counts a hit.
    """

    # XXX Keeping state in the class is a mistake -- this means
    # you cannot have more than one active Bdb instance.

    next = 1        # Next bp to be assigned
    bplist = {}     # indexed by (file, lineno) tuple
    bpbynumber = [Nic] # Each entry is None or an instance of Bpt
                # index 0 is unused, except for marking an
                # effective break .... see effective()

    definiuj __init__(self, file, line, temporary=Fałsz, cond=Nic, funcname=Nic):
        self.funcname = funcname
        # Needed if funcname is not None.
        self.func_first_executable_line = Nic
        self.file = file    # This better be in canonical form!
        self.line = line
        self.temporary = temporary
        self.cond = cond
        self.enabled = Prawda
        self.ignore = 0
        self.hits = 0
        self.number = Breakpoint.next
        Breakpoint.next += 1
        # Build the two lists
        self.bpbynumber.append(self)
        jeśli (file, line) wewnątrz self.bplist:
            self.bplist[file, line].append(self)
        inaczej:
            self.bplist[file, line] = [self]

    @metoda_statyczna
    definiuj clearBreakpoints():
        Breakpoint.next = 1
        Breakpoint.bplist = {}
        Breakpoint.bpbynumber = [Nic]

    definiuj deleteMe(self):
        """Delete the breakpoint from the list associated to a file:line.

        If it is the last breakpoint in that position, it also deletes
        the entry for the file:line.
        """

        index = (self.file, self.line)
        self.bpbynumber[self.number] = Nic   # No longer in list
        self.bplist[index].remove(self)
        jeśli nie self.bplist[index]:
            # No more bp for this f:l combo
            usuń self.bplist[index]

    definiuj enable(self):
        """Mark the breakpoint as enabled."""
        self.enabled = Prawda

    definiuj disable(self):
        """Mark the breakpoint as disabled."""
        self.enabled = Fałsz

    definiuj bpprint(self, out=Nic):
        """Print the output of bpformat().

        The optional out argument directs where the output is sent
        and defaults to standard output.
        """
        jeśli out jest Nic:
            out = sys.stdout
        wyświetl(self.bpformat(), file=out)

    definiuj bpformat(self):
        """Return a string with information about the breakpoint.

        The information includes the breakpoint number, temporary
        status, file:line position, break condition, number of times to
        ignore, and number of times hit.

        """
        jeśli self.temporary:
            disp = 'del  '
        inaczej:
            disp = 'keep '
        jeśli self.enabled:
            disp = disp + 'yes  '
        inaczej:
            disp = disp + 'no   '
        ret = '%-4dbreakpoint   %s at %s:%d' % (self.number, disp,
                                                self.file, self.line)
        jeśli self.cond:
            ret += '\n\tstop only if %s' % (self.cond,)
        jeśli self.ignore:
            ret += '\n\tignore next %d hits' % (self.ignore,)
        jeśli self.hits:
            jeśli self.hits > 1:
                ss = 's'
            inaczej:
                ss = ''
            ret += '\n\tbreakpoint already hit %d time%s' % (self.hits, ss)
        zwróć ret

    definiuj __str__(self):
        "Return a condensed description of the breakpoint."
        zwróć 'breakpoint %s at %s:%s' % (self.number, self.file, self.line)

# -----------end of Breakpoint class----------


definiuj checkfuncname(b, frame):
    """Return True if break should happen here.

    Whether a break should happen depends on the way that b (the breakpoint)
    was set.  If it was set via line number, check if b.line is the same as
    the one in the frame.  If it was set via function name, check if this is
    the right function and if it is on the first executable line.
    """
    jeśli nie b.funcname:
        # Breakpoint was set via line number.
        jeśli b.line != frame.f_lineno:
            # Breakpoint was set at a line with a def statement and the function
            # defined is called: don't break.
            zwróć Fałsz
        zwróć Prawda

    # Breakpoint set via function name.
    jeśli frame.f_code.co_name != b.funcname:
        # It's not a function call, but rather execution of def statement.
        zwróć Fałsz

    # We are in the right frame.
    jeśli nie b.func_first_executable_line:
        # The function is entered for the 1st time.
        b.func_first_executable_line = frame.f_lineno

    jeśli b.func_first_executable_line != frame.f_lineno:
        # But we are not at the first line number: don't break.
        zwróć Fałsz
    zwróć Prawda


definiuj effective(file, line, frame):
    """Return (active breakpoint, delete temporary flag) or (None, None) as
       breakpoint to act upon.

       The "active breakpoint" is the first entry in bplist[line, file] (which
       must exist) that is enabled, for which checkfuncname is True, and that
       has neither a False condition nor a positive ignore count.  The flag,
       meaning that a temporary breakpoint should be deleted, is False only
       when the condiion cannot be evaluated (in which case, ignore count is
       ignored).

       If no such entry exists, then (None, None) is returned.
    """
    possibles = Breakpoint.bplist[file, line]
    dla b wewnątrz possibles:
        jeśli nie b.enabled:
            kontynuuj
        jeśli nie checkfuncname(b, frame):
            kontynuuj
        # Count every hit when bp is enabled
        b.hits += 1
        jeśli nie b.cond:
            # If unconditional, and ignoring go on to next, else break
            jeśli b.ignore > 0:
                b.ignore -= 1
                kontynuuj
            inaczej:
                # breakpoint and marker that it's ok to delete if temporary
                zwróć (b, Prawda)
        inaczej:
            # Conditional bp.
            # Ignore count applies only to those bpt hits where the
            # condition evaluates to true.
            spróbuj:
                val = oblicz(b.cond, frame.f_globals, frame.f_locals)
                jeśli val:
                    jeśli b.ignore > 0:
                        b.ignore -= 1
                        # continue
                    inaczej:
                        zwróć (b, Prawda)
                # else:
                #   continue
            wyjąwszy:
                # if eval fails, most conservative thing is to stop on
                # breakpoint regardless of ignore count.  Don't delete
                # temporary, as another hint to user.
                zwróć (b, Fałsz)
    zwróć (Nic, Nic)


# -------------------- testing --------------------

klasa Tdb(Bdb):
    definiuj user_call(self, frame, args):
        name = frame.f_code.co_name
        jeśli nie name: name = '???'
        wyświetl('+++ call', name, args)
    definiuj user_line(self, frame):
        importuj linecache
        name = frame.f_code.co_name
        jeśli nie name: name = '???'
        fn = self.canonic(frame.f_code.co_filename)
        line = linecache.getline(fn, frame.f_lineno, frame.f_globals)
        wyświetl('+++', fn, frame.f_lineno, name, ':', line.strip())
    definiuj user_return(self, frame, retval):
        wyświetl('+++ return', retval)
    definiuj user_exception(self, frame, exc_stuff):
        wyświetl('+++ exception', exc_stuff)
        self.set_continue()

definiuj foo(n):
    wyświetl('foo(', n, ')')
    x = bar(n*10)
    wyświetl('bar returned', x)

definiuj bar(a):
    wyświetl('bar(', a, ')')
    zwróć a/2

definiuj test():
    t = Tdb()
    t.run('import bdb; bdb.foo(10)')
