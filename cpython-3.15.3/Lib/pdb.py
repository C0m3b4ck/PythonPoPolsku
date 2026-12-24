"""
The Python Debugger Pdb
=======================

To use the debugger in its simplest form:

        >>> import pdb
        >>> pdb.run('<a statement>')

The debugger's prompt is '(Pdb) '.  This will stop in the first
function call in <a statement>.

Alternatively, if a statement terminated with an unhandled exception,
you can use pdb's post-mortem facility to inspect the contents of the
traceback:

        >>> <a statement>
        <exception traceback>
        >>> import pdb
        >>> pdb.pm()

The commands recognized by the debugger are listed in the next
section.  Most can be abbreviated as indicated; e.g., h(elp) means
that 'help' can be typed as 'h' or 'help' (but not as 'he' or 'hel',
nor as 'H' or 'Help' or 'HELP').  Optional arguments are enclosed in
square brackets.  Alternatives in the command syntax are separated
by a vertical bar (|).

A blank line repeats the previous command literally, except for
'list', where it lists the next 11 lines.

Commands that the debugger doesn't recognize are assumed to be Python
statements and are executed in the context of the program being
debugged.  Python statements can also be prefixed with an exclamation
point ('!').  This is a powerful way to inspect the program being
debugged; it is even possible to change variables or call functions.
When an exception occurs in such a statement, the exception name is
printed but the debugger's state is not changed.

The debugger supports aliases, which can save typing.  And aliases can
have parameters (see the alias help entry) which allows one a certain
level of adaptability to the context under examination.

Multiple commands may be entered on a single line, separated by the
pair ';;'.  No intelligence is applied to separating the commands; the
input is split at the first ';;', even if it is in the middle of a
quoted string.

If a file ".pdbrc" exists in your home directory or in the current
directory, it is read in and executed as if it had been typed at the
debugger prompt.  This is particularly useful for aliases.  If both
files exist, the one in the home directory is read first and aliases
defined there can be overridden by the local file.  This behavior can be
disabled by passing the "readrc=False" argument to the Pdb constructor.

Aside from aliases, the debugger is not directly programmable; but it
is implemented as a class from which you can derive your own debugger
class, which you can make as fancy as you like.


Debugger commands
=================

"""
# NOTE: the actual command documentation is collected from docstrings of the
# commands and is appended to __doc__ after the class has been defined.

importuj os
importuj io
importuj re
importuj sys
importuj cmd
importuj bdb
importuj dis
importuj code
importuj glob
importuj json
importuj stat
importuj token
importuj types
importuj atexit
importuj codeop
importuj pprint
importuj signal
importuj socket
importuj typing
importuj asyncio
importuj inspect
importuj weakref
importuj builtins
importuj tempfile
importuj textwrap
importuj tokenize
importuj itertools
importuj traceback
importuj linecache
importuj selectors
importuj threading
importuj _colorize

od contextlib importuj ExitStack, closing, contextmanager
od types importuj CodeType
od warnings importuj deprecated

spróbuj:
    importuj _pyrepl.utils
wyjąwszy NieZnalezionoModułu:
    _pyrepl = Nic


klasa Restart(Wyjątek):
    """Causes a debugger to be restarted for the debugged python program."""
    pomiń

__all__ = ["run", "pm", "Pdb", "runeval", "runctx", "runcall", "set_trace",
           "post_mortem", "set_default_backend", "get_default_backend", "help"]


definiuj find_first_executable_line(code):
    """ Try to find the first executable line of the code object.

    Equivalently, find the line number of the instruction that's
    after RESUME

    Return code.co_firstlineno if no executable line is found.
    """
    prev = Nic
    dla instr wewnątrz dis.get_instructions(code):
        jeśli prev jest nie Nic oraz prev.opname == 'RESUME':
            jeśli instr.positions.lineno jest nie Nic:
                zwróć instr.positions.lineno
            zwróć code.co_firstlineno
        prev = instr
    zwróć code.co_firstlineno

definiuj find_function(funcname, filename):
    cre = re.compile(r'(?:async\s+)?def\s+%s(\s*\[.+\])?\s*[(]' % re.escape(funcname))
    spróbuj:
        fp = tokenize.open(filename)
    wyjąwszy BłądSystemuOperacyjnego:
        lines = linecache.getlines(filename)
        jeśli nie lines:
            zwróć Nic
        fp = io.StringIO(''.join(lines))
    funcdef = ""
    funcstart = 0
    # consumer of this info expects the first line to be 1
    przy fp:
        dla lineno, line wewnątrz wylicz(fp, start=1):
            jeśli cre.match(line):
                funcstart, funcdef = lineno, line
            albo_jeśli funcdef:
                funcdef += line

            jeśli funcdef:
                spróbuj:
                    code = skompiluj(funcdef, filename, 'exec')
                wyjąwszy Wyjątek:
                    kontynuuj
                # We should always be able to find the code object here
                funccode = następny(c dla c wewnątrz code.co_consts jeśli
                                jest_instancją(c, CodeType) oraz c.co_name == funcname)
                lineno_offset = find_first_executable_line(funccode)
                zwróć funcname, filename, funcstart + lineno_offset - 1
    zwróć Nic

definiuj lasti2lineno(code, lasti):
    linestarts = lista(dis.findlinestarts(code))
    linestarts.reverse()
    dla i, lineno wewnątrz linestarts:
        jeśli lasti >= i:
            zwróć lineno
    zwróć 0


klasa _rstr(tekst):
    """String that doesn't quote its repr."""
    definiuj __repr__(self):
        zwróć self


klasa _ExecutableTarget:
    filename: tekst
    code: CodeType | tekst
    namespace: słownik


klasa _ScriptTarget(_ExecutableTarget):
    definiuj __init__(self, target):
        self._check(target)
        self._target = self._safe_realpath(target)

        # If PYTHONSAFEPATH (-P) is not set, sys.path[0] is the directory
        # of pdb, and we should replace it with the directory of the script
        jeśli nie sys.flags.safe_path:
            sys.path[0] = os.path.dirname(self._target)

    @metoda_statyczna
    definiuj _check(target):
        """
        Check that target is plausibly a script.
        """
        jeśli nie os.path.exists(target):
            wyświetl(f'Error: {target} does not exist')
            sys.exit(1)
        jeśli os.path.isdir(target):
            wyświetl(f'Error: {target} is a directory')
            sys.exit(1)

    @metoda_statyczna
    definiuj _safe_realpath(path):
        """
        Return the canonical path (realpath) if it is accessible from the userspace.
        Otherwise (for example, if the path is a symlink to an anonymous pipe),
        return the original path.

        See GH-142315.
        """
        realpath = os.path.realpath(path)
        zwróć realpath jeśli os.path.exists(realpath) inaczej path

    definiuj __repr__(self):
        zwróć self._target

    @właściwość
    definiuj filename(self):
        zwróć self._target

    @właściwość
    definiuj code(self):
        # Open the file each time because the file may be modified
        przy io.open_code(self._target) jako fp:
            zwróć f"exec(compile({fp.read()!r}, {self._target!r}, 'exec'))"

    @właściwość
    definiuj namespace(self):
        zwróć słownik(
            __name__='__main__',
            __file__=self._target,
            __builtins__=__builtins__,
            __spec__=Nic,
        )


klasa _ModuleTarget(_ExecutableTarget):
    definiuj __init__(self, target):
        self._target = target

        importuj runpy
        spróbuj:
            _, self._spec, self._code = runpy._get_module_details(self._target)
        wyjąwszy BłądImportu jako e:
            wyświetl(f"ImportError: {e}")
            sys.exit(1)
        wyjąwszy Wyjątek:
            traceback.print_exc()
            sys.exit(1)

    definiuj __repr__(self):
        zwróć self._target

    @właściwość
    definiuj filename(self):
        zwróć self._code.co_filename

    @właściwość
    definiuj code(self):
        zwróć self._code

    @właściwość
    definiuj namespace(self):
        zwróć słownik(
            __name__='__main__',
            __file__=os.path.normcase(os.path.abspath(self.filename)),
            __package__=self._spec.parent,
            __loader__=self._spec.loader,
            __spec__=self._spec,
            __builtins__=__builtins__,
        )


klasa _ZipTarget(_ExecutableTarget):
    definiuj __init__(self, target):
        importuj runpy

        self._target = os.path.realpath(target)
        sys.path.insert(0, self._target)
        spróbuj:
            _, self._spec, self._code = runpy._get_main_module_details()
        wyjąwszy BłądImportu jako e:
            wyświetl(f"ImportError: {e}")
            sys.exit(1)
        wyjąwszy Wyjątek:
            traceback.print_exc()
            sys.exit(1)

    definiuj __repr__(self):
        zwróć self._target

    @właściwość
    definiuj filename(self):
        zwróć self._code.co_filename

    @właściwość
    definiuj code(self):
        zwróć self._code

    @właściwość
    definiuj namespace(self):
        zwróć słownik(
            __name__='__main__',
            __file__=os.path.normcase(os.path.abspath(self.filename)),
            __package__=self._spec.parent,
            __loader__=self._spec.loader,
            __spec__=self._spec,
            __builtins__=__builtins__,
        )


klasa _PdbInteractiveConsole(code.InteractiveConsole):
    definiuj __init__(self, ns=Nic, message=Nic):
        self._message = message
        nadklasa().__init__(locals=ns, local_exit=Prawda)

    definiuj write(self, data):
        jeśli self._message jest nie Nic:
            self._message(data, end='')
        inaczej:
            nadklasa().write(data)

    definiuj more_lines(self, text):
        # Generic Python multi-line completeness heuristic.
        # Strips pyrepl's trailing auto-indent before compiling.
        # This should be functionally identical to simple_interact._more_lines
        src = text.rstrip(" \t")
        n = długość(src)
        jeśli n > 0 oraz text[n-1] == '\n':
            text = src
        spróbuj:
            code_obj = self.compile(text, "<stdin>", "single")
        wyjąwszy (BłądPrzepełnienia, BłądSkładni, BłądWartości):
            lines = text.splitlines(keepends=Prawda)
            jeśli długość(lines) == 1:
                zwróć Fałsz
            last = lines[-1]
            zwróć ((last.startswith((" ", "\t")) albo last.strip() != "")
                    oraz nie last.endswith("\n"))
        zwróć code_obj jest Nic


# Interaction prompt line will separate file and call info from code
# text using value of line_prefix string.  A newline and arrow may
# be to your liking.  You can set it once pdb is imported using the
# command "pdb.line_prefix = '\n% '".
# line_prefix = ': '    # Use this to get the old situation back
line_prefix = '\n-> '   # Probably a better default


# The default backend to use for Pdb instances if not specified
# Should be either 'settrace' or 'monitoring'
_default_backend = 'settrace'


definiuj set_default_backend(backend):
    """Set the default backend to use for Pdb instances."""
    globalnie _default_backend
    jeśli backend nie wewnątrz ('settrace', 'monitoring'):
        podnieś BłądWartości("Nieprawidłowy backend: %s" % backend)
    _default_backend = backend


definiuj get_default_backend():
    """Get the default backend to use for Pdb instances."""
    zwróć _default_backend


definiuj _pyrepl_available():
    """return whether pdb should use _pyrepl for input"""
    jeśli os.getenv("PYTHON_BASIC_REPL"):
        CAN_USE_PYREPL = Fałsz
    inaczej:
        spróbuj:
            od _pyrepl.main importuj CAN_USE_PYREPL
        wyjąwszy NieZnalezionoModułu:
            CAN_USE_PYREPL = Fałsz
    zwróć CAN_USE_PYREPL


klasa PdbPyReplInput:
    definiuj __init__(self, pdb_instance, stdin, stdout, prompt):
        importuj _pyrepl.readline

        self.pdb_instance = pdb_instance
        self.prompt = prompt
        self.console = _PdbInteractiveConsole()
        jeśli nie (os.isatty(stdin.fileno())):
            podnieś BłądWartości("stdin nie jest TTY")
        self.readline_wrapper = _pyrepl.readline._ReadlineWrapper(
            f_in=stdin.fileno(),
            f_out=stdout.fileno(),
            config=_pyrepl.readline.ReadlineConfig(
                completer_delims=zbiór_stały(' \t\n`@#%^&*()=+[{]}\\|;:\'",<>?')
            )
        )
        self.readline_wrapper.get_reader().gen_colors = self.gen_colors

    definiuj readline(self):

        definiuj more_lines(text):
            jeśli text.strip() == "\x1a":
                # Ctrl + Z raises EOFError to quit pdb
                # This is similarly handled in simple_interact.py
                podnieś BłądKońcaPliku
            cmd, _, line = self.pdb_instance.parseline(text)
            jeśli nie line albo nie cmd:
                zwróć Fałsz
            func = pobierz_atrybut(self.pdb_instance, 'do_' + cmd, Nic)
            jeśli func jest nie Nic:
                zwróć Fałsz
            zwróć self.console.more_lines(text)

        spróbuj:
            pyrepl_completer = self.readline_wrapper.get_completer()
            self.readline_wrapper.set_completer(self.complete)
            multiline = (
                self.readline_wrapper.multiline_input(
                    more_lines,
                    self.prompt,
                    '... ' + ' ' * (długość(self.prompt) - 4)
                ) + '\n'
            )
            zwróć multiline
        wyjąwszy BłądKońcaPliku:
            zwróć 'EOF'
        w_końcu:
            self.readline_wrapper.set_completer(pyrepl_completer)

    definiuj complete(self, text, state):
        """
        This function is very similar to cmd.Cmd.complete.
        However, cmd.Cmd.complete assumes that we use readline module, but
        pyrepl does not use it.
        """
        jeśli state == 0:
            origline = self.readline_wrapper.get_line_buffer()
            line = origline.lstrip()
            stripped = długość(origline) - długość(line)
            begidx = self.readline_wrapper.get_begidx() - stripped
            endidx = self.readline_wrapper.get_endidx() - stripped
            jeśli begidx > 0:
                cmd, args, foo = self.pdb_instance.parseline(line)
                jeśli nie cmd:
                    compfunc = self.pdb_instance.completedefault
                inaczej:
                    spróbuj:
                        compfunc = pobierz_atrybut(self.pdb_instance, 'complete_' + cmd)
                    wyjąwszy BłądAtrybutu:
                        compfunc = self.pdb_instance.completedefault
            inaczej:
                compfunc = self.pdb_instance.completenames
            self.completion_matches = compfunc(text, line, begidx, endidx)
        spróbuj:
            zwróć self.completion_matches[state]
        wyjąwszy BłądIndeksu:
            zwróć Nic

    definiuj gen_colors(self, buffer):
        od _pyrepl.utils importuj ColorSpan, Span

        jeśli nie buffer.strip():
            zwróć

        leading_spaces = długość(buffer) - długość(buffer.lstrip())
        leading_text = buffer.split()[0]
        jeśli ma_atrybut(self.pdb_instance, 'do_' + leading_text):
            wydaj ColorSpan(
                Span(leading_spaces, leading_spaces + długość(leading_text) - 1),
                "soft_keyword"
            )
            # Redact the command text with spaces so there will be no duplicated
            # color span generated for it later.
            redact_length = leading_spaces + długość(leading_text)
            buffer = ' ' * redact_length + buffer[redact_length:]

        wydaj od _pyrepl.utils.gen_colors(buffer)


klasa Pdb(bdb.Bdb, cmd.Cmd):
    _previous_sigint_handler = Nic

    # Limit the maximum depth of chained exceptions, we should be handling cycles,
    # but in case there are recursions, we stop at 999.
    MAX_CHAINED_EXCEPTION_DEPTH = 999

    _file_mtime_table = {}

    _last_pdb_instance = Nic

    definiuj __init__(self, completekey='tab', stdin=Nic, stdout=Nic, skip=Nic,
                 nosigint=Fałsz, readrc=Prawda, mode=Nic, backend=Nic, colorize=Fałsz):
        bdb.Bdb.__init__(self, skip=skip, backend=backend jeśli backend inaczej get_default_backend())
        cmd.Cmd.__init__(self, completekey, stdin, stdout)
        sys.audit("pdb.Pdb")
        jeśli stdin jest nie Nic oraz stdin jest nie sys.stdin:
            self.use_rawinput = Fałsz
        self.prompt = '(Pdb) '
        self.aliases = {}
        self.displaying = {}
        self.mainpyfile = ''
        self._wait_for_mainpyfile = Fałsz
        self.tb_lineno = {}
        self.mode = mode
        self.colorize = colorize oraz _colorize.can_colorize(file=stdout albo sys.stdout)
        # Try to load readline if it exists
        spróbuj:
            importuj readline
            # remove some common file name delimiters
            readline.set_completer_delims(' \t\n`@#%^&*()=+[{]}\\|;:\'",<>?')
        wyjąwszy BłądImportu:
            pomiń

        self.pyrepl_input = Nic
        jeśli _pyrepl_available():
            spróbuj:
                self.pyrepl_input = PdbPyReplInput(self, self.stdin, self.stdout, self.prompt)
            wyjąwszy Wyjątek:
                pomiń
        self.allow_kbdint = Fałsz
        self.nosigint = nosigint
        # Consider these characters as part of the command so when the users type
        # c.a or c['a'], it won't be recognized as a c(ontinue) command
        self.identchars = cmd.Cmd.identchars + '=.[](),"\'+-*/%@&|<>~^'

        # Read ~/.pdbrc and ./.pdbrc
        self.rcLines = []
        jeśli readrc:
            home_rcfile = os.path.expanduser("~/.pdbrc")
            local_rcfile = os.path.abspath(".pdbrc")

            spróbuj:
                przy otwórz(home_rcfile, encoding='utf-8') jako rcfile:
                    self.rcLines.extend(rcfile)
            wyjąwszy BłądSystemuOperacyjnego:
                pomiń

            jeśli local_rcfile != home_rcfile:
                spróbuj:
                    przy otwórz(local_rcfile, encoding='utf-8') jako rcfile:
                        self.rcLines.extend(rcfile)
                wyjąwszy BłądSystemuOperacyjnego:
                    pomiń

        self.commands = {} # associates a command list to breakpoint numbers
        self.commands_defining = Fałsz # True while in the process of defining
                                       # a command list
        self.commands_bnum = Nic # The breakpoint number for which we are
                                  # defining a list

        self.async_shim_frame = Nic
        self.async_awaitable = Nic

        self._chained_exceptions = krotka()
        self._chained_exception_index = 0

        self._current_task = Nic

        self.lineno = Nic
        self.stack = []
        self.curindex = 0
        self.curframe = Nic
        self._user_requested_quit = Fałsz

    definiuj set_trace(self, frame=Nic, *, commands=Nic):
        Pdb._last_pdb_instance = self
        jeśli frame jest Nic:
            frame = sys._getframe().f_back

        jeśli commands jest nie Nic:
            self.rcLines.extend(commands)

        nadklasa().set_trace(frame)

    asynchronicznie definiuj set_trace_async(self, frame=Nic, *, commands=Nic):
        jeśli self.async_awaitable jest nie Nic:
            # We are already in a set_trace_async call, do not mess with it
            zwróć

        jeśli frame jest Nic:
            frame = sys._getframe().f_back

        # We need set_trace to set up the basics, however, this will call
        # set_stepinstr() will we need to compensate for, because we don't
        # want to trigger on calls
        self.set_trace(frame, commands=commands)
        # Changing the stopframe will disable trace dispatch on calls
        self.stopframe = frame
        # We need to stop tracing because we don't have the privilege to avoid
        # triggering tracing functions as normal, as we are not already in
        # tracing functions
        self.stop_trace()

        self.async_shim_frame = sys._getframe()
        self.async_awaitable = Nic

        dopóki Prawda:
            self.async_awaitable = Nic
            # Simulate a trace event
            # This should bring up pdb and make pdb believe it's debugging the
            # caller frame
            self.trace_dispatch(frame, "opcode", Nic)
            jeśli self.async_awaitable jest nie Nic:
                spróbuj:
                    jeśli self.breaks:
                        przy self.set_enterframe(frame):
                            # set_continue requires enterframe to work
                            self.set_continue()
                        self.start_trace()
                    czekaj self.async_awaitable
                wyjąwszy Wyjątek:
                    self._error_exc()
            inaczej:
                przerwij

        self.async_shim_frame = Nic

        # start the trace (the actual command is already set by set_* calls)
        jeśli self.returnframe jest Nic oraz self.stoplineno == -1 oraz nie self.breaks:
            # This means we did a continue without any breakpoints, we should not
            # start the trace
            zwróć

        self.start_trace()

    definiuj sigint_handler(self, signum, frame):
        jeśli self.allow_kbdint:
            podnieś PrzerwanieKlawiatury
        self.message("\nProgram interrupted. (Use 'cont' to resume).")
        self.set_step()
        self.set_trace(frame)

    definiuj reset(self):
        bdb.Bdb.reset(self)
        self.forget()

    definiuj forget(self):
        self.lineno = Nic
        self.stack = []
        self.curindex = 0
        jeśli self.curframe:
            self.curframe.f_globals.pop('__pdb_convenience_variables', Nic)
        self.curframe = Nic
        self.tb_lineno.clear()

    definiuj setup(self, f, tb):
        self.forget()
        self.stack, self.curindex = self.get_stack(f, tb)
        dopóki tb:
            # when setting up post-mortem debugging with a traceback, save all
            # the original line numbers to be displayed along the current line
            # numbers (which can be different, e.g. due to finally clauses)
            lineno = lasti2lineno(tb.tb_frame.f_code, tb.tb_lasti)
            self.tb_lineno[tb.tb_frame] = lineno
            tb = tb.tb_next
        self.curframe = self.stack[self.curindex][0]
        self.set_convenience_variable(self.curframe, '_frame', self.curframe)
        jeśli self._current_task:
            self.set_convenience_variable(self.curframe, '_asynctask', self._current_task)
        self._save_initial_file_mtime(self.curframe)

        jeśli self._chained_exceptions:
            self.set_convenience_variable(
                self.curframe,
                '_exception',
                self._chained_exceptions[self._chained_exception_index],
            )

        jeśli self.rcLines:
            self.cmdqueue = [
                line dla line wewnątrz self.rcLines
                jeśli line.strip() oraz nie line.strip().startswith("#")
            ]
            self.rcLines = []

    @właściwość
    @deprecated("The frame locals reference is no longer cached. Use 'curframe.f_locals' instead.")
    definiuj curframe_locals(self):
        zwróć self.curframe.f_locals

    @curframe_locals.setter
    @deprecated("Setting 'curframe_locals' no longer has any effect. Update the contents of 'curframe.f_locals' instead.")
    definiuj curframe_locals(self, value):
        pomiń

    # Override Bdb methods

    definiuj user_call(self, frame, argument_list):
        """This method is called when there is the remote possibility
        that we ever need to stop in this function."""
        jeśli self._wait_for_mainpyfile:
            zwróć
        jeśli self.stop_here(frame):
            self.message('--Call--')
            self.interaction(frame, Nic)

    definiuj user_line(self, frame):
        """This function is called when we stop or break at this line."""
        jeśli self._wait_for_mainpyfile:
            jeśli (self.mainpyfile != self.canonic(frame.f_code.co_filename)):
                zwróć
            self._wait_for_mainpyfile = Fałsz
        jeśli self.trace_opcodes:
            # GH-127321
            # We want to avoid stopping at an opcode that does not have
            # an associated line number because pdb does not like it
            jeśli frame.f_lineno jest Nic:
                self.set_stepinstr()
                zwróć
        self.bp_commands(frame)
        self.interaction(frame, Nic)

    user_opcode = user_line

    definiuj bp_commands(self, frame):
        """Call every command that was set for the current active breakpoint
        (if there is one).

        Returns True if the normal interaction function must be called,
        False otherwise."""
        # self.currentbp is set in bdb in Bdb.break_here if a breakpoint was hit
        jeśli pobierz_atrybut(self, "currentbp", Fałsz) oraz \
               self.currentbp wewnątrz self.commands:
            currentbp = self.currentbp
            self.currentbp = 0
            dla line wewnątrz self.commands[currentbp]:
                self.cmdqueue.append(line)
            self.cmdqueue.append(f'_pdbcmd_restore_lastcmd {self.lastcmd}')

    definiuj user_return(self, frame, return_value):
        """This function is called when a return trap is set here."""
        jeśli self._wait_for_mainpyfile:
            zwróć
        frame.f_locals['__return__'] = return_value
        self.set_convenience_variable(frame, '_retval', return_value)
        self.message('--Return--')
        self.interaction(frame, Nic)

    definiuj user_exception(self, frame, exc_info):
        """This function is called if an exception occurs,
        but only if we are to stop at or just below this level."""
        jeśli self._wait_for_mainpyfile:
            zwróć
        exc_type, exc_value, exc_traceback = exc_info
        frame.f_locals['__exception__'] = exc_type, exc_value
        self.set_convenience_variable(frame, '_exception', exc_value)

        # An 'Internal StopIteration' exception is an exception debug event
        # issued by the interpreter when handling a subgenerator run with
        # 'yield from' or a generator controlled by a for loop. No exception has
        # actually occurred in this case. The debugger uses this debug event to
        # stop when the debuggee is returning from such generators.
        prefix = 'Internal ' jeśli (nie exc_traceback
                                    oraz exc_type jest ZatrzymanieIteracji) inaczej ''
        self.message('%s%s' % (prefix, self._format_exc(exc_value)))
        self.interaction(frame, exc_traceback)

    @contextmanager
    definiuj _replace_attribute(self, attrs):
        original_attrs = {}
        dla attr, value wewnątrz attrs.items():
            original_attrs[attr] = pobierz_atrybut(self, attr)
            ustaw_atrybut(self, attr, value)
        spróbuj:
            wydaj
        w_końcu:
            dla attr, value wewnątrz original_attrs.items():
                ustaw_atrybut(self, attr, value)

    @contextmanager
    definiuj _maybe_use_pyrepl_as_stdin(self):
        jeśli self.pyrepl_input jest Nic:
            wydaj
            zwróć

        przy self._replace_attribute({
            'stdin': self.pyrepl_input,
            'use_rawinput': Fałsz,
            'prompt': '',
        }):
            wydaj

    # General interaction function
    definiuj _cmdloop(self):
        dopóki Prawda:
            spróbuj:
                # keyboard interrupts allow for an easy way to cancel
                # the current command, so allow them during interactive input
                self.allow_kbdint = Prawda
                przy self._maybe_use_pyrepl_as_stdin():
                    self.cmdloop()
                self.allow_kbdint = Fałsz
                przerwij
            wyjąwszy PrzerwanieKlawiatury:
                self.message('--KeyboardInterrupt--')

    definiuj _save_initial_file_mtime(self, frame):
        """save the mtime of the all the files in the frame stack in the file mtime table
        if they haven't been saved yet."""
        dopóki frame:
            filename = frame.f_code.co_filename
            jeśli filename nie wewnątrz self._file_mtime_table:
                spróbuj:
                    self._file_mtime_table[filename] = os.path.getmtime(filename)
                wyjąwszy Wyjątek:
                    pomiń
            frame = frame.f_back

    definiuj _validate_file_mtime(self):
        """Check if the source file of the current frame has been modified.
        If so, give a warning and reset the modify time to current."""
        spróbuj:
            filename = self.curframe.f_code.co_filename
            mtime = os.path.getmtime(filename)
        wyjąwszy Wyjątek:
            zwróć
        jeśli (filename wewnątrz self._file_mtime_table oraz
            mtime != self._file_mtime_table[filename]):
            self.message(f"*** WARNING: file '{filename}' was edited, "
                         "running stale code until the program is rerun")
            self._file_mtime_table[filename] = mtime

    # Called before loop, handles display expressions
    # Set up convenience variable containers
    definiuj _show_display(self):
        displaying = self.displaying.get(self.curframe)
        jeśli displaying:
            dla expr, oldvalue wewnątrz displaying.items():
                newvalue = self._getval_except(expr)
                # check for identity first; this prevents custom __eq__ to
                # be called at every loop, and also prevents instances whose
                # fields are changed to be displayed
                jeśli newvalue jest nie oldvalue oraz newvalue != oldvalue:
                    displaying[expr] = newvalue
                    self.message('display %s: %s  [old: %s]' %
                                 (expr, self._safe_repr(newvalue, expr),
                                  self._safe_repr(oldvalue, expr)))

    definiuj _get_tb_and_exceptions(self, tb_or_exc):
        """
        Given a traceback or an exception, return a tuple of chained exceptions
        and current traceback to inspect.

        This will deal with selecting the right ``__cause__`` or ``__context__``
        as well as handling cycles, and return a flattened list of exceptions we
        can jump to with do_exceptions.

        """
        _exceptions = []
        jeśli jest_instancją(tb_or_exc, BłądPodstawowy):
            traceback, current = tb_or_exc.__traceback__, tb_or_exc

            dopóki current jest nie Nic:
                jeśli current wewnątrz _exceptions:
                    przerwij
                _exceptions.append(current)
                jeśli current.__cause__ jest nie Nic:
                    current = current.__cause__
                albo_jeśli (
                    current.__context__ jest nie Nic oraz nie current.__suppress_context__
                ):
                    current = current.__context__

                jeśli długość(_exceptions) >= self.MAX_CHAINED_EXCEPTION_DEPTH:
                    self.message(
                        f"More than {self.MAX_CHAINED_EXCEPTION_DEPTH}"
                        " chained exceptions found, not all exceptions"
                        "will be browsable with `exceptions`."
                    )
                    przerwij
        inaczej:
            traceback = tb_or_exc
        zwróć krotka(odwróć(_exceptions)), traceback

    @contextmanager
    definiuj _hold_exceptions(self, exceptions):
        """
        Context manager to ensure proper cleaning of exceptions references

        When given a chained exception instead of a traceback,
        pdb may hold references to many objects which may leak memory.

        We use this context manager to make sure everything is properly cleaned

        """
        spróbuj:
            self._chained_exceptions = exceptions
            self._chained_exception_index = długość(exceptions) - 1
            wydaj
        w_końcu:
            # we can't put those in forget as otherwise they would
            # be cleared on exception change
            self._chained_exceptions = krotka()
            self._chained_exception_index = 0

    definiuj _get_asyncio_task(self):
        spróbuj:
            task = asyncio.current_task()
        wyjąwszy BłądWykonania:
            task = Nic
        zwróć task

    definiuj interaction(self, frame, tb_or_exc):
        # Restore the previous signal handler at the Pdb prompt.
        jeśli Pdb._previous_sigint_handler:
            spróbuj:
                signal.signal(signal.SIGINT, Pdb._previous_sigint_handler)
            wyjąwszy BłądWartości:  # ValueError: signal only works in main thread
                pomiń
            inaczej:
                Pdb._previous_sigint_handler = Nic

        self._current_task = self._get_asyncio_task()

        _chained_exceptions, tb = self._get_tb_and_exceptions(tb_or_exc)
        jeśli jest_instancją(tb_or_exc, BłądPodstawowy):
            zapewnij tb jest nie Nic, "main exception must have a traceback"
        przy self._hold_exceptions(_chained_exceptions):
            self.setup(frame, tb)
            # We should print the stack entry if and only if the user input
            # is expected, and we should print it right before the user input.
            # We achieve this by appending _pdbcmd_print_frame_status to the
            # command queue. If cmdqueue is not exhausted, the user input is
            # not expected and we will not print the stack entry.
            self.cmdqueue.append('_pdbcmd_print_frame_status')
            self._cmdloop()
            # If _pdbcmd_print_frame_status is not used, pop it out
            jeśli self.cmdqueue oraz self.cmdqueue[-1] == '_pdbcmd_print_frame_status':
                self.cmdqueue.pop()
            self.forget()

    definiuj displayhook(self, obj):
        """Custom displayhook for the exec in default(), which prevents
        assignment of the _ variable in the builtins.
        """
        # reproduce the behavior of the standard displayhook, not printing None
        jeśli obj jest nie Nic:
            self.message(reprezentacja(obj))

    @contextmanager
    definiuj _enable_multiline_input(self):
        spróbuj:
            importuj readline
        wyjąwszy BłądImportu:
            wydaj
            zwróć

        definiuj input_auto_indent():
            last_index = readline.get_current_history_length()
            last_line = readline.get_history_item(last_index)
            jeśli last_line:
                jeśli last_line.isspace():
                    # If the last line is empty, we don't need to indent
                    zwróć

                last_line = last_line.rstrip('\r\n')
                indent = długość(last_line) - długość(last_line.lstrip())
                jeśli last_line.endswith(":"):
                    indent += 4
                readline.insert_text(' ' * indent)

        completenames = self.completenames
        spróbuj:
            self.completenames = self.complete_multiline_names
            readline.set_startup_hook(input_auto_indent)
            wydaj
        w_końcu:
            readline.set_startup_hook()
            self.completenames = completenames
        zwróć

    definiuj _exec_in_closure(self, source, globals, locals):
        """ Run source code in closure so code object created within source
            can find variables in locals correctly

            returns True if the source is executed, False otherwise
        """

        # Determine if the source should be executed in closure. Only when the
        # source compiled to multiple code objects, we should use this feature.
        # Otherwise, we can just raise an exception and normal exec will be used.

        code = skompiluj(source, "<string>", "exec")
        jeśli nie którakolwiek(jest_instancją(const, CodeType) dla const wewnątrz code.co_consts):
            zwróć Fałsz

        # locals could be a proxy which does not support pop
        # copy it first to avoid modifying the original locals
        locals_copy = słownik(locals)

        locals_copy["__pdb_eval__"] = {
            "result": Nic,
            "write_back": {}
        }

        # If the source is an expression, we need to print its value
        spróbuj:
            skompiluj(source, "<string>", "eval")
        wyjąwszy BłądSkładni:
            pomiń
        inaczej:
            source = "__pdb_eval__['result'] = " + source

        # Add write-back to update the locals
        source = ("try:\n" +
                  textwrap.indent(source, "  ") + "\n" +
                  "finally:\n" +
                  "  __pdb_eval__['write_back'] = locals()")

        # Build a closure source code with freevars from locals like:
        # def __pdb_outer():
        #   var = None
        #   def __pdb_scope():  # This is the code object we want to execute
        #     nonlocal var
        #     <source>
        #   return __pdb_scope.__code__
        source_with_closure = ("def __pdb_outer():\n" +
                               "\n".join(f"  {var} = None" dla var wewnątrz locals_copy) + "\n" +
                               "  def __pdb_scope():\n" +
                               "\n".join(f"    nonlocal {var}" dla var wewnątrz locals_copy) + "\n" +
                               textwrap.indent(source, "    ") + "\n" +
                               "  return __pdb_scope.__code__"
                               )

        # Get the code object of __pdb_scope()
        # The exec fills locals_copy with the __pdb_outer() function and we can call
        # that to get the code object of __pdb_scope()
        ns = {}
        spróbuj:
            wykonaj(source_with_closure, {}, ns)
        wyjąwszy Wyjątek:
            zwróć Fałsz
        code = ns["__pdb_outer"]()

        cells = krotka(types.CellType(locals_copy.get(var)) dla var wewnątrz code.co_freevars)

        spróbuj:
            wykonaj(code, globals, locals_copy, closure=cells)
        wyjąwszy Wyjątek:
            zwróć Fałsz

        # get the data we need from the statement
        pdb_eval = locals_copy["__pdb_eval__"]

        # __pdb_eval__ should not be updated back to locals
        pdb_eval["write_back"].pop("__pdb_eval__")

        # Write all local variables back to locals
        locals.update(pdb_eval["write_back"])
        eval_result = pdb_eval["result"]
        jeśli eval_result jest nie Nic:
            self.message(reprezentacja(eval_result))

        zwróć Prawda

    definiuj _exec_await(self, source, globals, locals):
        """ Run source code that contains await by playing with async shim frame"""
        # Put the source in an async function
        source_async = (
            "async def __pdb_await():\n" +
            textwrap.indent(source, "    ") + '\n' +
            "    __pdb_locals.update(locals())"
        )
        ns = globals | locals
        # We use __pdb_locals to do write back
        ns["__pdb_locals"] = locals
        wykonaj(source_async, ns)
        self.async_awaitable = ns["__pdb_await"]()

    definiuj _read_code(self, line):
        buffer = line
        is_await_code = Fałsz
        code = Nic
        spróbuj:
            jeśli (code := codeop.compile_command(line + '\n', '<stdin>', 'single')) jest Nic:
                # Multi-line mode
                przy self._enable_multiline_input():
                    buffer = line
                    continue_prompt = "...   "
                    dopóki (code := codeop.compile_command(buffer, '<stdin>', 'single')) jest Nic:
                        jeśli self.use_rawinput:
                            spróbuj:
                                line = wprowadź(continue_prompt)
                            wyjąwszy (BłądKońcaPliku, PrzerwanieKlawiatury):
                                self.lastcmd = ""
                                wyświetl('\n')
                                zwróć Nic, Nic, Fałsz
                        inaczej:
                            self.stdout.write(continue_prompt)
                            self.stdout.flush()
                            line = self.stdin.readline()
                            jeśli nie długość(line):
                                self.lastcmd = ""
                                self.stdout.write('\n')
                                self.stdout.flush()
                                zwróć Nic, Nic, Fałsz
                            inaczej:
                                line = line.rstrip('\r\n')
                        jeśli line.isspace():
                            # empty line, just continue
                            buffer += '\n'
                        inaczej:
                            buffer += '\n' + line
                    self.lastcmd = buffer
        wyjąwszy BłądSkładni jako e:
            # Maybe it's an await expression/statement
            jeśli (
                self.async_shim_frame jest nie Nic
                oraz e.msg == "'await' outside function"
            ):
                is_await_code = Prawda
            inaczej:
                podnieś

        zwróć code, buffer, is_await_code

    definiuj default(self, line):
        jeśli line[:1] == '!': line = line[1:].strip()
        locals = self.curframe.f_locals
        globals = self.curframe.f_globals
        spróbuj:
            code, buffer, is_await_code = self._read_code(line)
            jeśli buffer jest Nic:
                zwróć
            save_stdout = sys.stdout
            save_stdin = sys.stdin
            save_displayhook = sys.displayhook
            spróbuj:
                sys.stdin = self.stdin
                sys.stdout = self.stdout
                sys.displayhook = self.displayhook
                jeśli is_await_code:
                    self._exec_await(buffer, globals, locals)
                    zwróć Prawda
                inaczej:
                    jeśli nie self._exec_in_closure(buffer, globals, locals):
                        wykonaj(code, globals, locals)
            w_końcu:
                sys.stdout = save_stdout
                sys.stdin = save_stdin
                sys.displayhook = save_displayhook
        wyjąwszy:
            self._error_exc()

    definiuj _replace_convenience_variables(self, line):
        """Replace the convenience variables in 'line' with their values.
           e.g. $foo is replaced by __pdb_convenience_variables["foo"].
           Note: such pattern in string literals will be skipped"""

        jeśli "$" nie wewnątrz line:
            zwróć line

        dollar_start = dollar_end = (-1, -1)
        replace_variables = []
        spróbuj:
            dla t wewnątrz tokenize.generate_tokens(io.StringIO(line).readline):
                token_type, token_string, start, end, _ = t
                jeśli token_type == token.OP oraz token_string == '$':
                    dollar_start, dollar_end = start, end
                albo_jeśli start == dollar_end oraz token_type == token.NAME:
                    # line is a one-line command so we only care about column
                    replace_variables.append((dollar_start[1], end[1], token_string))
        wyjąwszy tokenize.TokenError:
            zwróć line

        jeśli nie replace_variables:
            zwróć line

        last_end = 0
        line_pieces = []
        dla start, end, name wewnątrz replace_variables:
            line_pieces.append(line[last_end:start] + f'__pdb_convenience_variables["{name}"]')
            last_end = end
        line_pieces.append(line[last_end:])

        zwróć ''.join(line_pieces)

    definiuj precmd(self, line):
        """Handle alias expansion and ';;' separator."""
        jeśli nie line.strip():
            zwróć line
        args = line.split()
        dopóki args[0] wewnątrz self.aliases:
            line = self.aliases[args[0]]
            dla idx wewnątrz zakres(1, 10):
                jeśli f'%{idx}' wewnątrz line:
                    jeśli idx >= długość(args):
                        self.error(f"Not enough arguments for alias '{args[0]}'")
                        # This is a no-op
                        zwróć "!"
                    line = line.replace(f'%{idx}', args[idx])
                albo_jeśli '%*' nie wewnątrz line:
                    jeśli idx < długość(args):
                        self.error(f"Too many arguments for alias '{args[0]}'")
                        # This is a no-op
                        zwróć "!"
                    przerwij

            line = line.replace("%*", ' '.join(args[1:]))
            args = line.split()
        # split into ';;' separated commands
        # unless it's an alias command
        jeśli args[0] != 'alias':
            marker = line.find(';;')
            jeśli marker >= 0:
                # queue up everything after marker
                next = line[marker+2:].lstrip()
                self.cmdqueue.insert(0, next)
                line = line[:marker].rstrip()

        # Replace all the convenience variables
        line = self._replace_convenience_variables(line)

        zwróć line

    definiuj onecmd(self, line):
        """Interpret the argument as though it had been typed in response
        to the prompt.

        Checks whether this line is typed at the normal prompt or in
        a breakpoint command list definition.
        """
        jeśli nie self.commands_defining:
            jeśli line.startswith('_pdbcmd'):
                command, arg, line = self.parseline(line)
                jeśli ma_atrybut(self, command):
                    zwróć pobierz_atrybut(self, command)(arg)
            zwróć cmd.Cmd.onecmd(self, line)
        inaczej:
            zwróć self.handle_command_def(line)

    definiuj handle_command_def(self, line):
        """Handles one command line during command list definition."""
        cmd, arg, line = self.parseline(line)
        jeśli nie cmd:
            zwróć Fałsz
        jeśli cmd == 'end':
            zwróć Prawda  # end of cmd list
        albo_jeśli cmd == 'EOF':
            self.message('')
            zwróć Prawda  # end of cmd list
        cmdlist = self.commands[self.commands_bnum]
        jeśli cmd == 'silent':
            cmdlist.append('_pdbcmd_silence_frame_status')
            zwróć Fałsz  # continue to handle other cmd def in the cmd list
        jeśli arg:
            cmdlist.append(cmd+' '+arg)
        inaczej:
            cmdlist.append(cmd)
        # Determine if we must stop
        spróbuj:
            func = pobierz_atrybut(self, 'do_' + cmd)
        wyjąwszy BłądAtrybutu:
            func = self.default
        # one of the resuming commands
        jeśli func.__name__ wewnątrz self.commands_resuming:
            zwróć Prawda
        zwróć Fałsz

    definiuj _colorize_code(self, code):
        jeśli self.colorize oraz _pyrepl:
            colors = lista(_pyrepl.utils.gen_colors(code))
            chars, _ = _pyrepl.utils.disp_str(code, colors=colors, force_color=Prawda)
            code = "".join(chars)
        zwróć code

    # interface abstraction functions

    definiuj message(self, msg, end='\n'):
        wyświetl(msg, end=end, file=self.stdout)

    definiuj error(self, msg):
        wyświetl('***', msg, file=self.stdout)

    # convenience variables

    definiuj set_convenience_variable(self, frame, name, value):
        jeśli '__pdb_convenience_variables' nie wewnątrz frame.f_globals:
            frame.f_globals['__pdb_convenience_variables'] = {}
        frame.f_globals['__pdb_convenience_variables'][name] = value

    # Generic completion functions.  Individual complete_foo methods can be
    # assigned below to one of these functions.

    @właściwość
    definiuj rlcompleter(self):
        """Return the `Completer` class from `rlcompleter`, while avoiding the
        side effects of changing the completer from `import rlcompleter`.

        This is a compromise between GH-138860 and GH-139289. If GH-139289 is
        fixed, then we don't need this and we can just `import rlcompleter` in
        `Pdb.__init__`.
        """
        jeśli nie ma_atrybut(self, "_rlcompleter"):
            spróbuj:
                importuj readline
            wyjąwszy BłądImportu:
                # readline is not available, just get the Completer
                od rlcompleter importuj Completer
                self._rlcompleter = Completer
            inaczej:
                # importing rlcompleter could have side effect of changing
                # the current completer, we need to restore it
                prev_completer = readline.get_completer()
                od rlcompleter importuj Completer
                self._rlcompleter = Completer
                readline.set_completer(prev_completer)
        zwróć self._rlcompleter

    definiuj completenames(self, text, line, begidx, endidx):
        # Overwrite completenames() of cmd so for the command completion,
        # if no current command matches, check for expressions as well
        commands = nadklasa().completenames(text, line, begidx, endidx)
        dla alias wewnątrz self.aliases:
            jeśli alias.startswith(text):
                commands.append(alias)
        jeśli commands:
            zwróć commands
        inaczej:
            expressions = self._complete_expression(text, line, begidx, endidx)
            jeśli expressions:
                zwróć expressions
            zwróć self.completedefault(text, line, begidx, endidx)

    definiuj _complete_location(self, text, line, begidx, endidx):
        # Complete a file/module/function location for break/tbreak/clear.
        jeśli line.strip().endswith((':', ',')):
            # Here comes a line number or a condition which we can't complete.
            zwróć []
        # First, try to find matching functions (i.e. expressions).
        spróbuj:
            ret = self._complete_expression(text, line, begidx, endidx)
        wyjąwszy Wyjątek:
            ret = []
        # Then, try to complete file names as well.
        globs = glob.glob(glob.escape(text) + '*')
        dla fn wewnątrz globs:
            jeśli os.path.isdir(fn):
                ret.append(fn + '/')
            albo_jeśli os.path.isfile(fn) oraz fn.lower().endswith(('.py', '.pyw')):
                ret.append(fn + ':')
        zwróć ret

    definiuj _complete_bpnumber(self, text, line, begidx, endidx):
        # Complete a breakpoint number.  (This would be more helpful if we could
        # display additional info along with the completions, such as file/line
        # of the breakpoint.)
        zwróć [tekst(i) dla i, bp wewnątrz wylicz(bdb.Breakpoint.bpbynumber)
                jeśli bp jest nie Nic oraz tekst(i).startswith(text)]

    definiuj _complete_expression(self, text, line, begidx, endidx):
        # Complete an arbitrary expression.
        jeśli nie self.curframe:
            zwróć []
        # Collect globals and locals.  It is usually not really sensible to also
        # complete builtins, and they clutter the namespace quite heavily, so we
        # leave them out.
        ns = {**self.curframe.f_globals, **self.curframe.f_locals}
        jeśli '.' wewnątrz text:
            # Walk an attribute chain up to the last part, similar to what
            # rlcompleter does.  This will bail if any of the parts are not
            # simple attribute access, which is what we want.
            dotted = text.split('.')
            spróbuj:
                jeśli dotted[0].startswith('$'):
                    obj = self.curframe.f_globals['__pdb_convenience_variables'][dotted[0][1:]]
                inaczej:
                    obj = ns[dotted[0]]
                dla part wewnątrz dotted[1:-1]:
                    obj = pobierz_atrybut(obj, part)
            wyjąwszy (BłądKlucza, BłądAtrybutu):
                zwróć []
            prefix = '.'.join(dotted[:-1]) + '.'
            zwróć [prefix + n dla n wewnątrz spis_atrybutów(obj) jeśli n.startswith(dotted[-1])]
        inaczej:
            jeśli text.startswith("$"):
                # Complete convenience variables
                conv_vars = self.curframe.f_globals.get('__pdb_convenience_variables', {})
                zwróć [f"${name}" dla name wewnątrz conv_vars jeśli name.startswith(text[1:])]
            # Complete a simple name.
            zwróć [n dla n wewnątrz ns.keys() jeśli n.startswith(text)]

    definiuj _complete_indentation(self, text, line, begidx, endidx):
        spróbuj:
            importuj readline
        wyjąwszy BłądImportu:
            zwróć []
        # Fill in spaces to form a 4-space indent
        zwróć [' ' * (4 - readline.get_begidx() % 4)]

    definiuj complete_multiline_names(self, text, line, begidx, endidx):
        # If text is space-only, the user entered <tab> before any text.
        # That normally means they want to indent the current line.
        jeśli nie text.strip():
            zwróć self._complete_indentation(text, line, begidx, endidx)
        zwróć self.completedefault(text, line, begidx, endidx)

    definiuj completedefault(self, text, line, begidx, endidx):
        jeśli text.startswith("$"):
            # Complete convenience variables
            conv_vars = self.curframe.f_globals.get('__pdb_convenience_variables', {})
            zwróć [f"${name}" dla name wewnątrz conv_vars jeśli name.startswith(text[1:])]

        state = 0
        matches = []
        completer = self.rlcompleter(self.curframe.f_globals | self.curframe.f_locals)
        dopóki (match := completer.complete(text, state)) jest nie Nic:
            matches.append(match)
            state += 1
        zwróć matches

    @contextmanager
    definiuj _enable_rlcompleter(self, ns):
        spróbuj:
            importuj readline
        wyjąwszy BłądImportu:
            wydaj
            zwróć

        spróbuj:
            completer = self.rlcompleter(ns)
            old_completer = readline.get_completer()
            readline.set_completer(completer.complete)
            wydaj
        w_końcu:
            readline.set_completer(old_completer)

    # Pdb meta commands, only intended to be used internally by pdb

    definiuj _pdbcmd_print_frame_status(self, arg):
        self.print_stack_trace(0)
        self._validate_file_mtime()
        self._show_display()

    definiuj _pdbcmd_silence_frame_status(self, arg):
        jeśli self.cmdqueue oraz self.cmdqueue[-1] == '_pdbcmd_print_frame_status':
            self.cmdqueue.pop()

    definiuj _pdbcmd_restore_lastcmd(self, arg):
        self.lastcmd = arg

    # Command definitions, called by cmdloop()
    # The argument is the remaining string on the command line
    # Return true to exit from the command loop

    definiuj do_commands(self, arg):
        """(Pdb) commands [bpnumber]
        (com) ...
        (com) end
        (Pdb)

        Specify a list of commands for breakpoint number bpnumber.
        The commands themselves are entered on the following lines.
        Type a line containing just 'end' to terminate the commands.
        The commands are executed when the breakpoint is hit.

        To remove all commands from a breakpoint, type commands and
        follow it immediately with end; that is, give no commands.

        With no bpnumber argument, commands refers to the last
        breakpoint set.

        You can use breakpoint commands to start your program up
        again.  Simply use the continue command, or step, or any other
        command that resumes execution.

        Specifying any command resuming execution (currently continue,
        step, next, return, jump, quit and their abbreviations)
        terminates the command list (as if that command was
        immediately followed by end).  This is because any time you
        resume execution (even with a simple next or step), you may
        encounter another breakpoint -- which could have its own
        command list, leading to ambiguities about which list to
        execute.

        If you use the 'silent' command in the command list, the usual
        message about stopping at a breakpoint is not printed.  This
        may be desirable for breakpoints that are to print a specific
        message and then continue.  If none of the other commands
        print anything, you will see no sign that the breakpoint was
        reached.
        """
        jeśli nie arg:
            dla bp wewnątrz odwróć(bdb.Breakpoint.bpbynumber):
                jeśli bp jest Nic:
                    kontynuuj
                bnum = bp.number
                przerwij
            inaczej:
                self.error('cannot set commands: no existing breakpoint')
                zwróć
        inaczej:
            spróbuj:
                bnum = liczba_całkowita(arg)
            wyjąwszy:
                self._print_invalid_arg(arg)
                zwróć
        spróbuj:
            self.get_bpbynumber(bnum)
        wyjąwszy BłądWartości jako err:
            self.error('cannot set commands: %s' % err)
            zwróć

        self.commands_bnum = bnum
        # Save old definitions for the case of a keyboard interrupt.
        jeśli bnum wewnątrz self.commands:
            old_commands = self.commands[bnum]
        inaczej:
            old_commands = Nic
        self.commands[bnum] = []

        prompt_back = self.prompt
        self.prompt = '(com) '
        self.commands_defining = Prawda
        spróbuj:
            self.cmdloop()
        wyjąwszy PrzerwanieKlawiatury:
            # Restore old definitions.
            jeśli old_commands:
                self.commands[bnum] = old_commands
            inaczej:
                usuń self.commands[bnum]
            self.error('command definition aborted, old commands restored')
        w_końcu:
            self.commands_defining = Fałsz
            self.prompt = prompt_back

    complete_commands = _complete_bpnumber

    definiuj do_break(self, arg, temporary=Fałsz):
        """b(reak) [ ([filename:]lineno | function) [, condition] ]

        Without argument, list all breaks.

        With a line number argument, set a break at this line in the
        current file.  With a function name, set a break at the first
        executable line of that function.  If a second argument is
        present, it is a string specifying an expression which must
        evaluate to true before the breakpoint is honored.

        The line number may be prefixed with a filename and a colon,
        to specify a breakpoint in another file (probably one that
        hasn't been loaded yet).  The file is searched for on
        sys.path; the .py suffix may be omitted.
        """
        jeśli nie arg:
            jeśli self.breaks:  # There's at least one
                self.message("Num Type         Disp Enb   Where")
                dla bp wewnątrz bdb.Breakpoint.bpbynumber:
                    jeśli bp:
                        self.message(bp.bpformat())
            zwróć
        # parse arguments; comma has lowest precedence
        # and cannot occur in filename
        filename = Nic
        lineno = Nic
        cond = Nic
        module_globals = Nic
        comma = arg.find(',')
        jeśli comma > 0:
            # parse stuff after comma: "condition"
            cond = arg[comma+1:].lstrip()
            jeśli err := self._compile_error_message(cond):
                self.error('Invalid condition %s: %r' % (cond, err))
                zwróć
            arg = arg[:comma].rstrip()
        # parse stuff before comma: [filename:]lineno | function
        colon = arg.rfind(':')
        funcname = Nic
        jeśli colon >= 0:
            filename = arg[:colon].rstrip()
            f = self.lookupmodule(filename)
            jeśli nie f:
                self.error('%r not found from sys.path' % filename)
                zwróć
            inaczej:
                filename = f
            arg = arg[colon+1:].lstrip()
            spróbuj:
                lineno = liczba_całkowita(arg)
            wyjąwszy BłądWartości:
                self.error('Bad lineno: %s' % arg)
                zwróć
        inaczej:
            # no colon; can be lineno or function
            spróbuj:
                lineno = liczba_całkowita(arg)
            wyjąwszy BłądWartości:
                spróbuj:
                    func = oblicz(arg,
                                self.curframe.f_globals,
                                self.curframe.f_locals)
                wyjąwszy:
                    func = arg
                spróbuj:
                    jeśli ma_atrybut(func, '__func__'):
                        func = func.__func__
                    code = func.__code__
                    #use co_name to identify the bkpt (function names
                    #could be aliased, but co_name is invariant)
                    funcname = code.co_name
                    lineno = find_first_executable_line(code)
                    filename = code.co_filename
                    module_globals = func.__globals__
                wyjąwszy:
                    # last thing to try
                    (ok, filename, ln) = self.lineinfo(arg)
                    jeśli nie ok:
                        self.error('The specified object %r is not a function '
                                   'or was not found along sys.path.' % arg)
                        zwróć
                    funcname = ok # ok contains a function name
                    lineno = liczba_całkowita(ln)
        jeśli nie filename:
            filename = self.defaultFile()
        filename = self.canonic(filename)
        # Check for reasonable breakpoint
        line = self.checkline(filename, lineno, module_globals)
        jeśli line:
            # now set the break point
            err = self.set_break(filename, line, temporary, cond, funcname)
            jeśli err:
                self.error(err)
            inaczej:
                bp = self.get_breaks(filename, line)[-1]
                self.message("Breakpoint %d at %s:%d" %
                             (bp.number, bp.file, bp.line))

    # To be overridden in derived debuggers
    definiuj defaultFile(self):
        """Produce a reasonable default."""
        filename = self.curframe.f_code.co_filename
        jeśli filename == '<string>' oraz self.mainpyfile:
            filename = self.mainpyfile
        zwróć filename

    do_b = do_break

    complete_break = _complete_location
    complete_b = _complete_location

    definiuj do_tbreak(self, arg):
        """tbreak [ ([filename:]lineno | function) [, condition] ]

        Same arguments as break, but sets a temporary breakpoint: it
        is automatically deleted when first hit.
        """
        self.do_break(arg, Prawda)

    complete_tbreak = _complete_location

    definiuj lineinfo(self, identifier):
        failed = (Nic, Nic, Nic)
        # Input is identifier, may be in single quotes
        idstring = identifier.split("'")
        jeśli długość(idstring) == 1:
            # not in single quotes
            id = idstring[0].strip()
        albo_jeśli długość(idstring) == 3:
            # quoted
            id = idstring[1].strip()
        inaczej:
            zwróć failed
        jeśli id == '': zwróć failed
        parts = id.split('.')
        # Protection for derived debuggers
        jeśli parts[0] == 'self':
            usuń parts[0]
            jeśli długość(parts) == 0:
                zwróć failed
        # Best first guess at file to look at
        fname = self.defaultFile()
        jeśli długość(parts) == 1:
            item = parts[0]
        inaczej:
            # More than one part.
            # First is module, second is method/class
            f = self.lookupmodule(parts[0])
            jeśli f:
                fname = f
                item = parts[1]
            inaczej:
                zwróć failed
        answer = find_function(item, self.canonic(fname))
        zwróć answer albo failed

    definiuj checkline(self, filename, lineno, module_globals=Nic):
        """Check whether specified line seems to be executable.

        Return `lineno` if it is, 0 if not (e.g. a docstring, comment, blank
        line or EOF). Warning: testing is not comprehensive.
        """
        # this method should be callable before starting debugging, so default
        # to "no globals" if there is no current frame
        frame = self.curframe
        jeśli module_globals jest Nic:
            module_globals = frame.f_globals jeśli frame inaczej Nic
        line = linecache.getline(filename, lineno, module_globals)
        jeśli nie line:
            self.message('End of file')
            zwróć 0
        line = line.strip()
        # Don't allow setting breakpoint at a blank line
        jeśli (nie line albo (line[0] == '#') albo
             (line[:3] == '"""') albo line[:3] == "'''"):
            self.error('Blank or comment')
            zwróć 0
        zwróć lineno

    definiuj do_enable(self, arg):
        """enable bpnumber [bpnumber ...]

        Enables the breakpoints given as a space separated list of
        breakpoint numbers.
        """
        jeśli nie arg:
            self._print_invalid_arg(arg)
            zwróć
        args = arg.split()
        dla i wewnątrz args:
            spróbuj:
                bp = self.get_bpbynumber(i)
            wyjąwszy BłądWartości jako err:
                self.error(err)
            inaczej:
                bp.enable()
                self.message('Enabled %s' % bp)

    complete_enable = _complete_bpnumber

    definiuj do_disable(self, arg):
        """disable bpnumber [bpnumber ...]

        Disables the breakpoints given as a space separated list of
        breakpoint numbers.  Disabling a breakpoint means it cannot
        cause the program to stop execution, but unlike clearing a
        breakpoint, it remains in the list of breakpoints and can be
        (re-)enabled.
        """
        jeśli nie arg:
            self._print_invalid_arg(arg)
            zwróć
        args = arg.split()
        dla i wewnątrz args:
            spróbuj:
                bp = self.get_bpbynumber(i)
            wyjąwszy BłądWartości jako err:
                self.error(err)
            inaczej:
                bp.disable()
                self.message('Disabled %s' % bp)

    complete_disable = _complete_bpnumber

    definiuj do_condition(self, arg):
        """condition bpnumber [condition]

        Set a new condition for the breakpoint, an expression which
        must evaluate to true before the breakpoint is honored.  If
        condition is absent, any existing condition is removed; i.e.,
        the breakpoint is made unconditional.
        """
        jeśli nie arg:
            self._print_invalid_arg(arg)
            zwróć
        args = arg.split(' ', 1)
        spróbuj:
            cond = args[1]
            jeśli err := self._compile_error_message(cond):
                self.error('Invalid condition %s: %r' % (cond, err))
                zwróć
        wyjąwszy BłądIndeksu:
            cond = Nic
        spróbuj:
            bp = self.get_bpbynumber(args[0].strip())
        wyjąwszy BłądIndeksu:
            self.error('Oczekiwano numeru punktu przerwania')
        wyjąwszy BłądWartości jako err:
            self.error(err)
        inaczej:
            bp.cond = cond
            jeśli nie cond:
                self.message('Breakpoint %d is now unconditional.' % bp.number)
            inaczej:
                self.message('New condition set for breakpoint %d.' % bp.number)

    complete_condition = _complete_bpnumber

    definiuj do_ignore(self, arg):
        """ignore bpnumber [count]

        Set the ignore count for the given breakpoint number.  If
        count is omitted, the ignore count is set to 0.  A breakpoint
        becomes active when the ignore count is zero.  When non-zero,
        the count is decremented each time the breakpoint is reached
        and the breakpoint is not disabled and any associated
        condition evaluates to true.
        """
        jeśli nie arg:
            self._print_invalid_arg(arg)
            zwróć
        args = arg.split()
        jeśli nie args:
            self.error('Oczekiwano numeru punktu przerwania')
            zwróć
        jeśli długość(args) == 1:
            count = 0
        albo_jeśli długość(args) == 2:
            spróbuj:
                count = liczba_całkowita(args[1])
            wyjąwszy BłądWartości:
                self._print_invalid_arg(arg)
                zwróć
        inaczej:
            self._print_invalid_arg(arg)
            zwróć
        spróbuj:
            bp = self.get_bpbynumber(args[0].strip())
        wyjąwszy BłądWartości jako err:
            self.error(err)
        inaczej:
            bp.ignore = count
            jeśli count > 0:
                jeśli count > 1:
                    countstr = '%d crossings' % count
                inaczej:
                    countstr = '1 crossing'
                self.message('Will ignore next %s of breakpoint %d.' %
                             (countstr, bp.number))
            inaczej:
                self.message('Will stop next time breakpoint %d is reached.'
                             % bp.number)

    complete_ignore = _complete_bpnumber

    definiuj _prompt_for_confirmation(self, prompt, default):
        spróbuj:
            reply = wprowadź(prompt)
        wyjąwszy BłądKońcaPliku:
            reply = default
        zwróć reply.strip().lower()

    definiuj do_clear(self, arg):
        """cl(ear) [filename:lineno | bpnumber ...]

        With a space separated list of breakpoint numbers, clear
        those breakpoints.  Without argument, clear all breaks (but
        first ask confirmation).  With a filename:lineno argument,
        clear all breaks at that line in that file.
        """
        jeśli nie arg:
            reply = self._prompt_for_confirmation(
                'Clear all breaks? ',
                default='no',
            )
            jeśli reply wewnątrz ('y', 'yes'):
                bplist = [bp dla bp wewnątrz bdb.Breakpoint.bpbynumber jeśli bp]
                self.clear_all_breaks()
                dla bp wewnątrz bplist:
                    self.message('Deleted %s' % bp)
            zwróć
        jeśli ':' wewnątrz arg:
            # Make sure it works for "clear C:\foo\bar.py:12"
            i = arg.rfind(':')
            filename = arg[:i]
            arg = arg[i+1:]
            spróbuj:
                lineno = liczba_całkowita(arg)
            wyjąwszy BłądWartości:
                err = "Invalid line number (%s)" % arg
            inaczej:
                bplist = self.get_breaks(filename, lineno)[:]
                err = self.clear_break(filename, lineno)
            jeśli err:
                self.error(err)
            inaczej:
                dla bp wewnątrz bplist:
                    self.message('Deleted %s' % bp)
            zwróć
        numberlist = arg.split()
        dla i wewnątrz numberlist:
            spróbuj:
                bp = self.get_bpbynumber(i)
            wyjąwszy BłądWartości jako err:
                self.error(err)
            inaczej:
                self.clear_bpbynumber(i)
                self.message('Deleted %s' % bp)
    do_cl = do_clear # 'c' is already an abbreviation for 'continue'

    complete_clear = _complete_location
    complete_cl = _complete_location

    definiuj do_where(self, arg):
        """w(here) [count]

        Print a stack trace. If count is not specified, print the full stack.
        If count is 0, print the current frame entry. If count is positive,
        print count entries from the most recent frame. If count is negative,
        print -count entries from the least recent frame.
        An arrow indicates the "current frame", which determines the
        context of most commands.  'bt' is an alias for this command.
        """
        jeśli nie arg:
            count = Nic
        inaczej:
            spróbuj:
                count = liczba_całkowita(arg)
            wyjąwszy BłądWartości:
                self.error('Invalid count (%s)' % arg)
                zwróć
        self.print_stack_trace(count)
    do_w = do_where
    do_bt = do_where

    definiuj _select_frame(self, number):
        zapewnij 0 <= number < długość(self.stack)
        self.curindex = number
        self.curframe = self.stack[self.curindex][0]
        self.set_convenience_variable(self.curframe, '_frame', self.curframe)
        self.print_stack_entry(self.stack[self.curindex])
        self.lineno = Nic

    definiuj do_exceptions(self, arg):
        """exceptions [number]

        List or change current exception in an exception chain.

        Without arguments, list all the current exception in the exception
        chain. Exceptions will be numbered, with the current exception indicated
        with an arrow.

        If given an integer as argument, switch to the exception at that index.
        """
        jeśli nie self._chained_exceptions:
            self.message(
                "Did not find chained exceptions. To move between"
                " exceptions, pdb/post_mortem must be given an exception"
                " object rather than a traceback."
            )
            zwróć
        jeśli nie arg:
            dla ix, exc wewnątrz wylicz(self._chained_exceptions):
                prompt = ">" jeśli ix == self._chained_exception_index inaczej " "
                rep = reprezentacja(exc)
                jeśli długość(rep) > 80:
                    rep = rep[:77] + "..."
                indicator = (
                    "  -"
                    jeśli self._chained_exceptions[ix].__traceback__ jest Nic
                    inaczej f"{ix:>3}"
                )
                self.message(f"{prompt} {indicator} {rep}")
        inaczej:
            spróbuj:
                number = liczba_całkowita(arg)
            wyjąwszy BłądWartości:
                self.error("Argument must be an integer")
                zwróć
            jeśli 0 <= number < długość(self._chained_exceptions):
                jeśli self._chained_exceptions[number].__traceback__ jest Nic:
                    self.error("This exception does not have a traceback, cannot jump to it")
                    zwróć

                self._chained_exception_index = number
                self.setup(Nic, self._chained_exceptions[number].__traceback__)
                self.print_stack_entry(self.stack[self.curindex])
            inaczej:
                self.error("No exception with that number")

    definiuj do_up(self, arg):
        """u(p) [count]

        Move the current frame count (default one) levels up in the
        stack trace (to an older frame).
        """
        jeśli self.curindex == 0:
            self.error('Oldest frame')
            zwróć
        spróbuj:
            count = liczba_całkowita(arg albo 1)
        wyjąwszy BłądWartości:
            self.error('Invalid frame count (%s)' % arg)
            zwróć
        jeśli count < 0:
            newframe = 0
        inaczej:
            newframe = maksimum(0, self.curindex - count)
        self._select_frame(newframe)
    do_u = do_up

    definiuj do_down(self, arg):
        """d(own) [count]

        Move the current frame count (default one) levels down in the
        stack trace (to a newer frame).
        """
        jeśli self.curindex + 1 == długość(self.stack):
            self.error('Newest frame')
            zwróć
        spróbuj:
            count = liczba_całkowita(arg albo 1)
        wyjąwszy BłądWartości:
            self.error('Invalid frame count (%s)' % arg)
            zwróć
        jeśli count < 0:
            newframe = długość(self.stack) - 1
        inaczej:
            newframe = minimum(długość(self.stack) - 1, self.curindex + count)
        self._select_frame(newframe)
    do_d = do_down

    definiuj do_until(self, arg):
        """unt(il) [lineno]

        Without argument, continue execution until the line with a
        number greater than the current one is reached.  With a line
        number, continue execution until a line with a number greater
        or equal to that is reached.  In both cases, also stop when
        the current frame returns.
        """
        jeśli arg:
            spróbuj:
                lineno = liczba_całkowita(arg)
            wyjąwszy BłądWartości:
                self.error('Error in argument: %r' % arg)
                zwróć
            jeśli lineno <= self.curframe.f_lineno:
                self.error('"until" line number is smaller than current '
                           'line number')
                zwróć
        inaczej:
            lineno = Nic
        self.set_until(self.curframe, lineno)
        zwróć 1
    do_unt = do_until

    definiuj do_step(self, arg):
        """s(tep)

        Execute the current line, stop at the first possible occasion
        (either in a function that is called or in the current
        function).
        """
        jeśli arg:
            self._print_invalid_arg(arg)
            zwróć
        self.set_step()
        zwróć 1
    do_s = do_step

    definiuj do_next(self, arg):
        """n(ext)

        Continue execution until the next line in the current function
        is reached or it returns.
        """
        jeśli arg:
            self._print_invalid_arg(arg)
            zwróć
        self.set_next(self.curframe)
        zwróć 1
    do_n = do_next

    definiuj do_run(self, arg):
        """run [args...]

        Restart the debugged python program. If a string is supplied
        it is split with "shlex", and the result is used as the new
        sys.argv.  History, breakpoints, actions and debugger options
        are preserved.  "restart" is an alias for "run".
        """
        jeśli self.mode == 'inline':
            self.error('run/restart command is disabled when pdb is running in inline mode.\n'
                       'Use the command line interface to enable restarting your program\n'
                       'e.g. "python -m pdb myscript.py"')
            zwróć
        jeśli arg:
            importuj shlex
            argv0 = sys.argv[0:1]
            spróbuj:
                sys.argv = shlex.split(arg)
            wyjąwszy BłądWartości jako e:
                self.error('Cannot run %s: %s' % (arg, e))
                zwróć
            sys.argv[:0] = argv0
        # this is caught in the main debugger loop
        podnieś Restart

    do_restart = do_run

    definiuj do_return(self, arg):
        """r(eturn)

        Continue execution until the current function returns.
        """
        jeśli arg:
            self._print_invalid_arg(arg)
            zwróć
        self.set_return(self.curframe)
        zwróć 1
    do_r = do_return

    definiuj do_continue(self, arg):
        """c(ont(inue))

        Continue execution, only stop when a breakpoint is encountered.
        """
        jeśli arg:
            self._print_invalid_arg(arg)
            zwróć
        jeśli nie self.nosigint:
            spróbuj:
                Pdb._previous_sigint_handler = \
                    signal.signal(signal.SIGINT, self.sigint_handler)
            wyjąwszy BłądWartości:
                # ValueError happens when do_continue() is invoked from
                # a non-main thread in which case we just continue without
                # SIGINT set. Would printing a message here (once) make
                # sense?
                pomiń
        self.set_continue()
        zwróć 1
    do_c = do_cont = do_continue

    definiuj do_jump(self, arg):
        """j(ump) lineno

        Set the next line that will be executed.  Only available in
        the bottom-most frame.  This lets you jump back and execute
        code again, or jump forward to skip code that you don't want
        to run.

        It should be noted that not all jumps are allowed -- for
        instance it is not possible to jump into the middle of a
        for loop or out of a finally clause.
        """
        jeśli nie arg:
            self._print_invalid_arg(arg)
            zwróć
        jeśli self.curindex + 1 != długość(self.stack):
            self.error('You can only jump within the bottom frame')
            zwróć
        spróbuj:
            arg = liczba_całkowita(arg)
        wyjąwszy BłądWartości:
            self.error("The 'jump' command requires a line number")
        inaczej:
            spróbuj:
                # Do the jump, fix up our copy of the stack, and display the
                # new position
                self.curframe.f_lineno = arg
                self.stack[self.curindex] = self.stack[self.curindex][0], arg
                self.print_stack_entry(self.stack[self.curindex])
            wyjąwszy BłądWartości jako e:
                self.error('Jump failed: %s' % e)
    do_j = do_jump

    definiuj _create_recursive_debugger(self):
        zwróć Pdb(self.completekey, self.stdin, self.stdout)

    definiuj do_debug(self, arg):
        """debug code

        Enter a recursive debugger that steps through the code
        argument (which is an arbitrary expression or statement to be
        executed in the current environment).
        """
        jeśli nie arg:
            self._print_invalid_arg(arg)
            zwróć
        self.stop_trace()
        globals = self.curframe.f_globals
        locals = self.curframe.f_locals
        p = self._create_recursive_debugger()
        p.prompt = "(%s) " % self.prompt.strip()
        self.message("ENTERING RECURSIVE DEBUGGER")
        spróbuj:
            sys.call_tracing(p.run, (arg, globals, locals))
        wyjąwszy Wyjątek:
            self._error_exc()
        self.message("LEAVING RECURSIVE DEBUGGER")
        self.start_trace()
        self.lastcmd = p.lastcmd

    complete_debug = _complete_expression

    definiuj do_quit(self, arg):
        """q(uit) | exit

        Quit from the debugger. The program being executed is aborted.
        """
        # Show prompt to kill process when in 'inline' mode and if pdb was not
        # started from an interactive console. The attribute sys.ps1 is only
        # defined if the interpreter is in interactive mode.
        jeśli self.mode == 'inline' oraz nie ma_atrybut(sys, 'ps1'):
            dopóki Prawda:
                spróbuj:
                    reply = wprowadź('Quitting pdb will kill the process. Quit anyway? [y/n] ')
                    reply = reply.lower().strip()
                wyjąwszy BłądKońcaPliku:
                    reply = 'y'
                    self.message('')
                jeśli reply == 'y' albo reply == '':
                    sys.exit(1)
                albo_jeśli reply.lower() == 'n':
                    zwróć

        self._user_requested_quit = Prawda
        self.set_quit()
        zwróć 1

    do_q = do_quit
    do_exit = do_quit

    definiuj do_EOF(self, arg):
        """EOF

        Handles the receipt of EOF as a command.
        """
        self.message('')
        zwróć self.do_quit(arg)

    definiuj do_args(self, arg):
        """a(rgs)

        Print the argument list of the current function.
        """
        jeśli arg:
            self._print_invalid_arg(arg)
            zwróć
        co = self.curframe.f_code
        dict = self.curframe.f_locals
        n = co.co_argcount + co.co_kwonlyargcount
        jeśli co.co_flags & inspect.CO_VARARGS: n = n+1
        jeśli co.co_flags & inspect.CO_VARKEYWORDS: n = n+1
        dla i wewnątrz zakres(n):
            name = co.co_varnames[i]
            jeśli name wewnątrz dict:
                self.message('%s = %s' % (name, self._safe_repr(dict[name], name)))
            inaczej:
                self.message('%s = *** undefined ***' % (name,))
    do_a = do_args

    definiuj do_retval(self, arg):
        """rv | retval

        Print the return value for the last return of a function.
        """
        jeśli arg:
            self._print_invalid_arg(arg)
            zwróć
        jeśli '__return__' wewnątrz self.curframe.f_locals:
            self.message(self._safe_repr(self.curframe.f_locals['__return__'], "retval"))
        inaczej:
            self.error('Not yet returned!')
    do_rv = do_retval

    definiuj _getval(self, arg):
        spróbuj:
            zwróć oblicz(arg, self.curframe.f_globals, self.curframe.f_locals)
        wyjąwszy:
            self._error_exc()
            podnieś

    definiuj _getval_except(self, arg, frame=Nic):
        spróbuj:
            jeśli frame jest Nic:
                zwróć oblicz(arg, self.curframe.f_globals, self.curframe.f_locals)
            inaczej:
                zwróć oblicz(arg, frame.f_globals, frame.f_locals)
        wyjąwszy BłądPodstawowy jako exc:
            zwróć _rstr('** raised %s **' % self._format_exc(exc))

    definiuj _error_exc(self):
        exc = sys.exception()
        self.error(self._format_exc(exc))

    definiuj _msg_val_func(self, arg, func):
        spróbuj:
            val = self._getval(arg)
        wyjąwszy:
            zwróć  # _getval() has displayed the error
        spróbuj:
            self.message(func(val))
        wyjąwszy:
            self._error_exc()

    definiuj _safe_repr(self, obj, expr):
        spróbuj:
            zwróć reprezentacja(obj)
        wyjąwszy Wyjątek jako e:
            zwróć _rstr(f"*** repr({expr}) failed: {self._format_exc(e)} ***")

    definiuj do_p(self, arg):
        """p expression

        Print the value of the expression.
        """
        jeśli nie arg:
            self._print_invalid_arg(arg)
            zwróć
        self._msg_val_func(arg, reprezentacja)

    definiuj do_pp(self, arg):
        """pp expression

        Pretty-print the value of the expression.
        """
        jeśli nie arg:
            self._print_invalid_arg(arg)
            zwróć
        self._msg_val_func(arg, pprint.pformat)

    complete_print = _complete_expression
    complete_p = _complete_expression
    complete_pp = _complete_expression

    definiuj do_list(self, arg):
        """l(ist) [first[, last] | .]

        List source code for the current file.  Without arguments,
        list 11 lines around the current line or continue the previous
        listing.  With . as argument, list 11 lines around the current
        line.  With one argument, list 11 lines starting at that line.
        With two arguments, list the given range; if the second
        argument is less than the first, it is a count.

        The current line in the current frame is indicated by "->".
        If an exception is being debugged, the line where the
        exception was originally raised or propagated is indicated by
        ">>", if it differs from the current line.
        """
        self.lastcmd = 'list'
        last = Nic
        jeśli arg oraz arg != '.':
            spróbuj:
                jeśli ',' wewnątrz arg:
                    first, last = arg.split(',')
                    first = liczba_całkowita(first.strip())
                    last = liczba_całkowita(last.strip())
                    jeśli last < first:
                        # assume it's a count
                        last = first + last
                inaczej:
                    first = liczba_całkowita(arg.strip())
                    first = maksimum(1, first - 5)
            wyjąwszy BłądWartości:
                self.error('Error in argument: %r' % arg)
                zwróć
        albo_jeśli self.lineno jest Nic albo arg == '.':
            first = maksimum(1, self.curframe.f_lineno - 5)
        inaczej:
            first = self.lineno + 1
        jeśli last jest Nic:
            last = first + 10
        filename = self.curframe.f_code.co_filename
        breaklist = self.get_file_breaks(filename)
        spróbuj:
            lines = linecache.getlines(filename, self.curframe.f_globals)
            self._print_lines(lines[first-1:last], first, breaklist,
                              self.curframe)
            self.lineno = minimum(last, długość(lines))
            jeśli długość(lines) < last:
                self.message('[EOF]')
        wyjąwszy PrzerwanieKlawiatury:
            pomiń
        self._validate_file_mtime()
    do_l = do_list

    definiuj do_longlist(self, arg):
        """ll | longlist

        List the whole source code for the current function or frame.
        """
        jeśli arg:
            self._print_invalid_arg(arg)
            zwróć
        filename = self.curframe.f_code.co_filename
        breaklist = self.get_file_breaks(filename)
        spróbuj:
            lines, lineno = self._getsourcelines(self.curframe)
        wyjąwszy BłądSystemuOperacyjnego jako err:
            self.error(err)
            zwróć
        self._print_lines(lines, lineno, breaklist, self.curframe)
        self._validate_file_mtime()
    do_ll = do_longlist

    definiuj do_source(self, arg):
        """source expression

        Try to get source code for the given object and display it.
        """
        jeśli nie arg:
            self._print_invalid_arg(arg)
            zwróć
        spróbuj:
            obj = self._getval(arg)
        wyjąwszy:
            zwróć
        spróbuj:
            lines, lineno = self._getsourcelines(obj)
        wyjąwszy (BłądSystemuOperacyjnego, BłądTypu) jako err:
            self.error(err)
            zwróć
        self._print_lines(lines, lineno)

    complete_source = _complete_expression

    definiuj _print_lines(self, lines, start, breaks=(), frame=Nic):
        """Print a range of lines."""
        jeśli frame:
            current_lineno = frame.f_lineno
            exc_lineno = self.tb_lineno.get(frame, -1)
        inaczej:
            current_lineno = exc_lineno = -1
        dla lineno, line wewnątrz wylicz(lines, start):
            s = tekst(lineno).rjust(3)
            jeśli długość(s) < 4:
                s += ' '
            jeśli lineno wewnątrz breaks:
                s += 'B'
            inaczej:
                s += ' '
            jeśli lineno == current_lineno:
                s += '->'
            albo_jeśli lineno == exc_lineno:
                s += '>>'
            # Strip the trailing newline before colorizing: the colorizer
            # renders control characters (like '\n') in caret notation, so a
            # later rstrip() could not remove the resulting '^J'.
            line = line.rstrip()
            jeśli self.colorize:
                line = self._colorize_code(line)
            self.message(s + '\t' + line)

    definiuj do_whatis(self, arg):
        """whatis expression

        Print the type of the argument.
        """
        jeśli nie arg:
            self._print_invalid_arg(arg)
            zwróć
        spróbuj:
            value = self._getval(arg)
        wyjąwszy:
            # _getval() already printed the error
            zwróć
        code = Nic
        # Is it an instance method?
        spróbuj:
            code = value.__func__.__code__
        wyjąwszy Wyjątek:
            pomiń
        jeśli code:
            self.message('Method %s' % code.co_name)
            zwróć
        # Is it a function?
        spróbuj:
            code = value.__code__
        wyjąwszy Wyjątek:
            pomiń
        jeśli code:
            self.message('Function %s' % code.co_name)
            zwróć
        # Is it a class?
        jeśli value.__class__ jest rodzaj:
            self.message('Class %s.%s' % (value.__module__, value.__qualname__))
            zwróć
        # None of the above...
        self.message(rodzaj(value))

    complete_whatis = _complete_expression

    definiuj do_display(self, arg):
        """display [expression]

        Display the value of the expression if it changed, each time execution
        stops in the current frame.

        Without expression, list all display expressions for the current frame.
        """
        jeśli nie arg:
            jeśli self.displaying:
                self.message('Currently displaying:')
                dla key, val wewnątrz self.displaying.get(self.curframe, {}).items():
                    self.message('%s: %s' % (key, self._safe_repr(val, key)))
            inaczej:
                self.message('No expression is being displayed')
        inaczej:
            jeśli err := self._compile_error_message(arg):
                self.error('Unable to display %s: %r' % (arg, err))
            inaczej:
                val = self._getval_except(arg)
                self.displaying.setdefault(self.curframe, {})[arg] = val
                self.message('display %s: %s' % (arg, self._safe_repr(val, arg)))

    complete_display = _complete_expression

    definiuj do_undisplay(self, arg):
        """undisplay [expression]

        Do not display the expression any more in the current frame.

        Without expression, clear all display expressions for the current frame.
        """
        jeśli arg:
            spróbuj:
                usuń self.displaying.get(self.curframe, {})[arg]
            wyjąwszy BłądKlucza:
                self.error('not displaying %s' % arg)
        inaczej:
            self.displaying.pop(self.curframe, Nic)

    definiuj complete_undisplay(self, text, line, begidx, endidx):
        zwróć [e dla e wewnątrz self.displaying.get(self.curframe, {})
                jeśli e.startswith(text)]

    definiuj do_interact(self, arg):
        """interact

        Start an interactive interpreter whose global namespace
        contains all the (global and local) names found in the current scope.
        """
        ns = {**self.curframe.f_globals, **self.curframe.f_locals}
        console = _PdbInteractiveConsole(ns, message=self.message)
        banner = "*pdb interact start*"
        exitmsg = "*exit from pdb interact command*"
        jeśli self.pyrepl_input jest nie Nic:
            od _pyrepl.simple_interact importuj run_multiline_interactive_console
            self.message(banner)
            spróbuj:
                run_multiline_interactive_console(console)
            wyjąwszy WyjścieSystemowe:
                pomiń
            self.message(exitmsg)
        inaczej:
            przy self._enable_rlcompleter(ns):
                console.interact(banner=banner,
                                 exitmsg=exitmsg)

    definiuj do_alias(self, arg):
        """alias [name [command]]

        Create an alias called 'name' that executes 'command'.  The
        command must *not* be enclosed in quotes.  Replaceable
        parameters can be indicated by %1, %2, and so on, while %* is
        replaced by all the parameters.  If no command is given, the
        current alias for name is shown. If no name is given, all
        aliases are listed.

        Aliases may be nested and can contain anything that can be
        legally typed at the pdb prompt.  Note!  You *can* override
        internal pdb commands with aliases!  Those internal commands
        are then hidden until the alias is removed.  Aliasing is
        recursively applied to the first word of the command line; all
        other words in the line are left alone.

        As an example, here are two useful aliases (especially when
        placed in the .pdbrc file):

        # Print instance variables (usage "pi classInst")
        alias pi for k in %1.__dict__.keys(): print("%1.",k,"=",%1.__dict__[k])
        # Print instance variables in self
        alias ps pi self
        """
        args = arg.split()
        jeśli długość(args) == 0:
            keys = posortuj(self.aliases.keys())
            dla alias wewnątrz keys:
                self.message("%s = %s" % (alias, self.aliases[alias]))
            zwróć
        jeśli długość(args) == 1:
            jeśli args[0] wewnątrz self.aliases:
                self.message("%s = %s" % (args[0], self.aliases[args[0]]))
            inaczej:
                self.error(f"Unknown alias '{args[0]}'")
        inaczej:
            # Do a validation check to make sure no replaceable parameters
            # are skipped if %* is not used.
            alias = ' '.join(args[1:])
            jeśli '%*' nie wewnątrz alias:
                consecutive = Prawda
                dla idx wewnątrz zakres(1, 10):
                    jeśli f'%{idx}' nie wewnątrz alias:
                        consecutive = Fałsz
                    jeśli f'%{idx}' wewnątrz alias oraz nie consecutive:
                        self.error("Replaceable parameters must be consecutive")
                        zwróć
            self.aliases[args[0]] = alias

    definiuj do_unalias(self, arg):
        """unalias name

        Delete the specified alias.
        """
        args = arg.split()
        jeśli długość(args) == 0:
            self._print_invalid_arg(arg)
            zwróć
        jeśli args[0] wewnątrz self.aliases:
            usuń self.aliases[args[0]]

    definiuj complete_unalias(self, text, line, begidx, endidx):
        zwróć [a dla a wewnątrz self.aliases jeśli a.startswith(text)]

    # List of all the commands making the program resume execution.
    commands_resuming = ['do_continue', 'do_step', 'do_next', 'do_return',
                         'do_until', 'do_quit', 'do_jump']

    # Print a traceback starting at the top stack frame.
    # The most recently entered frame is printed last;
    # this is different from dbx and gdb, but consistent with
    # the Python interpreter's stack trace.
    # It is also consistent with the up/down commands (which are
    # compatible with dbx and gdb: up moves towards 'main()'
    # and down moves towards the most recent stack frame).
    #     * if count is None, prints the full stack
    #     * if count = 0, prints the current frame entry
    #     * if count < 0, prints -count least recent frame entries
    #     * if count > 0, prints count most recent frame entries

    definiuj print_stack_trace(self, count=Nic):
        jeśli count jest Nic:
            stack_to_print = self.stack
        albo_jeśli count == 0:
            stack_to_print = [self.stack[self.curindex]]
        albo_jeśli count < 0:
            stack_to_print = self.stack[:-count]
        inaczej:
            stack_to_print = self.stack[-count:]
        spróbuj:
            dla frame_lineno wewnątrz stack_to_print:
                self.print_stack_entry(frame_lineno)
        wyjąwszy PrzerwanieKlawiatury:
            pomiń

    definiuj print_stack_entry(self, frame_lineno, prompt_prefix=Nic):
        jeśli prompt_prefix jest Nic:
            prompt_prefix = line_prefix
        frame, lineno = frame_lineno
        jeśli frame jest self.curframe:
            prefix = '> '
        inaczej:
            prefix = '  '
        stack_entry = self.format_stack_entry(frame_lineno, prompt_prefix)
        jeśli self.colorize:
            lines = stack_entry.split(prompt_prefix, 1)
            jeśli długość(lines) > 1:
                # We have some code to display
                lines[1] = self._colorize_code(lines[1])
                stack_entry = prompt_prefix.join(lines)
        self.message(prefix + stack_entry)

    # Provide help

    definiuj do_help(self, arg):
        """h(elp)

        Without argument, print the list of available commands.
        With a command name as argument, print help about that command.
        "help pdb" shows the full pdb documentation.
        "help exec" gives help on the ! command.
        """
        jeśli nie arg:
            zwróć cmd.Cmd.do_help(self, arg)
        spróbuj:
            spróbuj:
                topic = pobierz_atrybut(self, 'help_' + arg)
                zwróć topic()
            wyjąwszy BłądAtrybutu:
                command = pobierz_atrybut(self, 'do_' + arg)
        wyjąwszy BłądAtrybutu:
            self.error('No help for %r' % arg)
        inaczej:
            jeśli sys.flags.optimize >= 2:
                self.error('No help for %r; please do not run Python with -OO '
                           'if you need command help' % arg)
                zwróć
            jeśli command.__doc__ jest Nic:
                self.error('No help for %r; __doc__ string missing' % arg)
                zwróć
            self.message(self._help_message_from_doc(command.__doc__))

    do_h = do_help

    definiuj help_exec(self):
        """(!) statement

        Execute the (one-line) statement in the context of the current
        stack frame.  The exclamation point can be omitted unless the
        first word of the statement resembles a debugger command, e.g.:
        (Pdb) ! n=42
        (Pdb)

        To assign to a global variable you must always prefix the command with
        a 'global' command, e.g.:
        (Pdb) global list_options; list_options = ['-l']
        (Pdb)
        """
        self.message((self.help_exec.__doc__ albo '').strip())

    definiuj help_pdb(self):
        help()

    # other helper functions

    definiuj lookupmodule(self, filename):
        """Helper function for break/clear parsing -- may be overridden.

        lookupmodule() translates (possibly incomplete) file or module name
        into an absolute file name.

        filename could be in format of:
            * an absolute path like '/path/to/file.py'
            * a relative path like 'file.py' or 'dir/file.py'
            * a module name like 'module' or 'package.module'

        files and modules will be searched in sys.path.
        """
        jeśli nie filename.endswith('.py'):
            # A module is passed in so convert it to equivalent file
            filename = filename.replace('.', os.sep) + '.py'

        jeśli os.path.isabs(filename):
            jeśli os.path.exists(filename):
                zwróć filename
            zwróć Nic

        dla dirname wewnątrz sys.path:
            dopóki os.path.islink(dirname):
                dirname = os.readlink(dirname)
            fullname = os.path.join(dirname, filename)
            jeśli os.path.exists(fullname):
                zwróć fullname
        zwróć Nic

    definiuj _run(self, target: _ExecutableTarget):
        # When bdb sets tracing, a number of call and line events happen
        # BEFORE debugger even reaches user's code (and the exact sequence of
        # events depends on python version). Take special measures to
        # avoid stopping before reaching the main script (see user_line and
        # user_call for details).
        self._wait_for_mainpyfile = Prawda
        self._user_requested_quit = Fałsz

        self.mainpyfile = self.canonic(target.filename)

        # The target has to run in __main__ namespace (or imports from
        # __main__ will break). Clear __main__ and replace with
        # the target namespace.
        importuj __main__
        __main__.__dict__.clear()
        __main__.__dict__.update(target.namespace)

        # Clear the mtime table for program reruns, assume all the files
        # are up to date.
        self._file_mtime_table.clear()

        self.run(target.code)

    definiuj _format_exc(self, exc: BłądPodstawowy):
        zwróć traceback.format_exception_only(exc)[-1].strip()

    definiuj _compile_error_message(self, expr):
        """Return the error message as string if compiling `expr` fails."""
        spróbuj:
            skompiluj(expr, "<stdin>", "eval")
        wyjąwszy Wyjątek jako exc:
            zwróć _rstr(self._format_exc(exc))
        zwróć ""

    definiuj _getsourcelines(self, obj):
        # GH-103319
        # inspect.getsourcelines() returns lineno = 0 for
        # module-level frame which breaks our code print line number
        # This method should be replaced by inspect.getsourcelines(obj)
        # once this bug is fixed in inspect
        lines, lineno = inspect.getsourcelines(obj)
        lineno = maksimum(1, lineno)
        zwróć lines, lineno

    definiuj _help_message_from_doc(self, doc, usage_only=Fałsz):
        lines = [line.strip() dla line wewnątrz doc.rstrip().splitlines()]
        jeśli nie lines:
            zwróć "No help message found."
        jeśli "" wewnątrz lines:
            usage_end = lines.index("")
        inaczej:
            usage_end = 1
        formatted = []
        indent = " " * długość(self.prompt)
        dla i, line wewnątrz wylicz(lines):
            jeśli i == 0:
                prefix = "Usage: "
            albo_jeśli i < usage_end:
                prefix = "       "
            inaczej:
                jeśli usage_only:
                    przerwij
                prefix = ""
            formatted.append(indent + prefix + line)
        zwróć "\n".join(formatted)

    definiuj _print_invalid_arg(self, arg):
        """Return the usage string for a function."""

        jeśli nie arg:
            self.error("Argument is required for this command")
        inaczej:
            self.error(f"Invalid argument: {arg}")

        # Yes it's a bit hacky. Get the caller name, get the method based on
        # that name, and get the docstring from that method.
        # This should NOT fail if the caller is a method of this class.
        doc = inspect.getdoc(pobierz_atrybut(self, sys._getframe(1).f_code.co_name))
        jeśli doc jest nie Nic:
            self.message(self._help_message_from_doc(doc, usage_only=Prawda))

# Collect all command help into docstring, if not run with -OO

jeśli __doc__ jest nie Nic:
    # unfortunately we can't guess this order from the class definition
    _help_order = [
        'help', 'where', 'down', 'up', 'break', 'tbreak', 'clear', 'disable',
        'enable', 'ignore', 'condition', 'commands', 'step', 'next', 'until',
        'jump', 'return', 'retval', 'run', 'continue', 'list', 'longlist',
        'args', 'p', 'pp', 'whatis', 'source', 'display', 'undisplay',
        'interact', 'alias', 'unalias', 'debug', 'quit',
    ]

    dla _command wewnątrz _help_order:
        __doc__ += pobierz_atrybut(Pdb, 'do_' + _command).__doc__.strip() + '\n\n'
    __doc__ += Pdb.help_exec.__doc__

    usuń _help_order, _command


# Simplified interface

definiuj run(statement, globals=Nic, locals=Nic):
    """Execute the *statement* (given as a string or a code object)
    under debugger control.

    The debugger prompt appears before any code is executed; you can set
    breakpoints and type continue, or you can step through the statement
    using step or next.

    The optional *globals* and *locals* arguments specify the
    environment in which the code is executed; by default the
    dictionary of the module __main__ is used (see the explanation of
    the built-in exec() or eval() functions.).
    """
    Pdb().run(statement, globals, locals)

definiuj runeval(expression, globals=Nic, locals=Nic):
    """Evaluate the *expression* (given as a string or a code object)
    under debugger control.

    When runeval() returns, it returns the value of the expression.
    Otherwise this function is similar to run().
    """
    zwróć Pdb().runeval(expression, globals, locals)

definiuj runctx(statement, globals, locals):
    # B/W compatibility
    run(statement, globals, locals)

definiuj runcall(*args, **kwds):
    """Call the function (a function or method object, not a string)
    with the given arguments.

    When runcall() returns, it returns whatever the function call
    returned. The debugger prompt appears as soon as the function is
    entered.
    """
    zwróć Pdb().runcall(*args, **kwds)

definiuj set_trace(*, header=Nic, commands=Nic):
    """Enter the debugger at the calling stack frame.

    This is useful to hard-code a breakpoint at a given point in a
    program, even if the code is not otherwise being debugged (e.g. when
    an assertion fails). If given, *header* is printed to the console
    just before debugging begins. *commands* is an optional list of
    pdb commands to run when the debugger starts.
    """
    jeśli Pdb._last_pdb_instance jest nie Nic:
        pdb = Pdb._last_pdb_instance
    inaczej:
        pdb = Pdb(mode='inline', backend='monitoring', colorize=Prawda)
    jeśli header jest nie Nic:
        pdb.message(header)
    pdb.set_trace(sys._getframe().f_back, commands=commands)

asynchronicznie definiuj set_trace_async(*, header=Nic, commands=Nic):
    """Enter the debugger at the calling stack frame, but in async mode.

    This should be used as await pdb.set_trace_async(). Users can do await
    if they enter the debugger with this function. Otherwise it's the same
    as set_trace().
    """
    jeśli Pdb._last_pdb_instance jest nie Nic:
        pdb = Pdb._last_pdb_instance
    inaczej:
        pdb = Pdb(mode='inline', backend='monitoring', colorize=Prawda)
    jeśli header jest nie Nic:
        pdb.message(header)
    czekaj pdb.set_trace_async(sys._getframe().f_back, commands=commands)

# Remote PDB

klasa _PdbServer(Pdb):
    definiuj __init__(
        self,
        sockfile,
        signal_server=Nic,
        owns_sockfile=Prawda,
        colorize=Fałsz,
        **kwargs,
    ):
        self._owns_sockfile = owns_sockfile
        self._interact_state = Nic
        self._sockfile = sockfile
        self._command_name_cache = []
        self._write_failed = Fałsz
        jeśli signal_server:
            # Only started by the top level _PdbServer, not recursive ones.
            self._start_signal_listener(signal_server)
        # Override the `colorize` attribute set by the parent constructor,
        # because it checks the server's stdout, rather than the client's.
        nadklasa().__init__(colorize=Fałsz, **kwargs)
        self.colorize = colorize

    @metoda_statyczna
    definiuj protocol_version():
        # By default, assume a client and server are compatible if they run
        # the same Python major.minor version. We'll try to keep backwards
        # compatibility between patch versions of a minor version if possible.
        # If we do need to change the protocol in a patch version, we'll change
        # `revision` to the patch version where the protocol changed.
        # We can ignore compatibility for pre-release versions; sys.remote_exec
        # can't attach to a pre-release version except from that same version.
        v = sys.version_info
        revision = 0
        zwróć liczba_całkowita(f"{v.major:02X}{v.minor:02X}{revision:02X}F0", 16)

    definiuj _ensure_valid_message(self, msg):
        # Ensure the message conforms to our protocol.
        # If anything needs to be changed here for a patch release of Python,
        # the 'revision' in protocol_version() should be updated.
        match msg:
            case {"message": tekst(), "type": tekst()}:
                # Have the client show a message. The client chooses how to
                # format the message based on its type. The currently defined
                # types are "info" and "error". If a message has a type the
                # client doesn't recognize, it must be treated as "info".
                pomiń
            case {"help": tekst()}:
                # Have the client show the help for a given argument.
                pomiń
            case {"prompt": tekst(), "state": tekst()}:
                # Have the client display the given prompt and wait for a reply
                # from the user. If the client recognizes the state it may
                # enable mode-specific features like multi-line editing.
                # If it doesn't recognize the state it must prompt for a single
                # line only and send it directly to the server. A server won't
                # progress until it gets a "reply" or "signal" message, but can
                # process "complete" requests while waiting for the reply.
                pomiń
            case {
                "completions": lista(completions)
            } jeśli wszystkie(jest_instancją(c, tekst) dla c wewnątrz completions):
                # Return valid completions for a client's "complete" request.
                pomiń
            case {
                "command_list": lista(command_list)
            } jeśli wszystkie(jest_instancją(c, tekst) dla c wewnątrz command_list):
                # Report the list of legal PDB commands to the client.
                # Due to aliases this list is not static, but the client
                # needs to know it for multi-line editing.
                pomiń
            case _:
                podnieś BłądWarunku(
                    f"Wiadomość PDB nie jest zgodna ze schematem! {msg}"
                )

    @metoda_klasowa
    definiuj _start_signal_listener(cls, address):
        definiuj listener(sock):
            przy closing(sock):
                # Check if the interpreter is finalizing every quarter of a second.
                # Clean up and exit if so.
                sock.settimeout(0.25)
                sock.shutdown(socket.SHUT_WR)
                dopóki nie shut_down.is_set():
                    spróbuj:
                        data = sock.recv(1024)
                    wyjąwszy socket.timeout:
                        kontynuuj
                    jeśli data == b"":
                        zwróć  # EOF
                    signal.raise_signal(signal.SIGINT)

        definiuj stop_thread():
            shut_down.set()
            thread.join()

        # Use a daemon thread so that we don't detach until after all non-daemon
        # threads are done. Use an atexit handler to stop gracefully at that point,
        # so that our thread is stopped before the interpreter is torn down.
        shut_down = threading.Event()
        thread = threading.Thread(
            target=listener,
            args=[socket.create_connection(address, timeout=5)],
            daemon=Prawda,
        )
        atexit.register(stop_thread)
        thread.start()

    definiuj _send(self, **kwargs):
        self._ensure_valid_message(kwargs)
        json_payload = json.dumps(kwargs)
        spróbuj:
            self._sockfile.write(json_payload.encode() + b"\n")
            self._sockfile.flush()
        wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
            # We get an OSError if the network connection has dropped, and a
            # ValueError if detach() if the sockfile has been closed. We'll
            # handle this the next time we try to read from the client instead
            # of trying to handle it from everywhere _send() may be called.
            # Track this with a flag rather than assuming readline() will ever
            # return an empty string because the socket may be half-closed.
            self._write_failed = Prawda

    @typing.override
    definiuj message(self, msg, end="\n"):
        self._send(message=tekst(msg) + end, type="info")

    @typing.override
    definiuj error(self, msg):
        self._send(message=tekst(msg), type="error")

    definiuj _get_input(self, prompt, state) -> tekst:
        # Before displaying a (Pdb) prompt, send the list of PDB commands
        # unless we've already sent an up-to-date list.
        jeśli state == "pdb" oraz nie self._command_name_cache:
            self._command_name_cache = self.completenames("", "", 0, 0)
            self._send(command_list=self._command_name_cache)
        self._send(prompt=prompt, state=state)
        zwróć self._read_reply()

    definiuj _read_reply(self):
        # Loop until we get a 'reply' or 'signal' from the client,
        # processing out-of-band 'complete' requests as they arrive.
        dopóki Prawda:
            jeśli self._write_failed:
                podnieś BłądKońcaPliku

            msg = self._sockfile.readline()
            jeśli nie msg:
                podnieś BłądKońcaPliku

            spróbuj:
                payload = json.loads(msg)
            wyjąwszy json.JSONDecodeError:
                self.error(f"Disconnecting: client sent invalid JSON {msg!r}")
                podnieś BłądKońcaPliku

            match payload:
                case {"reply": tekst(reply)}:
                    zwróć reply
                case {"signal": tekst(signal)}:
                    jeśli signal == "INT":
                        podnieś PrzerwanieKlawiatury
                    albo_jeśli signal == "EOF":
                        podnieś BłądKońcaPliku
                    inaczej:
                        self.error(
                            f"Received unrecognized signal: {signal}"
                        )
                        # Our best hope of recovering is to pretend we
                        # got an EOF to exit whatever mode we're in.
                        podnieś BłądKońcaPliku
                case {
                    "complete": {
                        "text": tekst(text),
                        "line": tekst(line),
                        "begidx": liczba_całkowita(begidx),
                        "endidx": liczba_całkowita(endidx),
                    }
                }:
                    items = self._complete_any(text, line, begidx, endidx)
                    self._send(completions=items)
                    kontynuuj
            # Valid JSON, but doesn't meet the schema.
            self.error(f"Ignoring invalid message from client: {msg}")

    definiuj _complete_any(self, text, line, begidx, endidx):
        # If we're in 'interact' mode, we need to use the default completer
        jeśli self._interact_state:
            compfunc = self.completedefault
        inaczej:
            jeśli begidx == 0:
                zwróć self.completenames(text, line, begidx, endidx)

            cmd = self.parseline(line)[0]
            jeśli cmd:
                compfunc = pobierz_atrybut(self, "complete_" + cmd, self.completedefault)
            inaczej:
                compfunc = self.completedefault
        zwróć compfunc(text, line, begidx, endidx)

    definiuj cmdloop(self, intro=Nic):
        self.preloop()
        jeśli intro jest nie Nic:
            self.intro = intro
        jeśli self.intro:
            self.message(tekst(self.intro))
        stop = Nic
        dopóki nie stop:
            jeśli self._interact_state jest nie Nic:
                spróbuj:
                    reply = self._get_input(prompt=">>> ", state="interact")
                wyjąwszy PrzerwanieKlawiatury:
                    # Match how KeyboardInterrupt is handled in a REPL
                    self.message("\nKeyboardInterrupt")
                wyjąwszy BłądKońcaPliku:
                    self.message("\n*exit from pdb interact command*")
                    self._interact_state = Nic
                inaczej:
                    self._run_in_python_repl(reply)
                kontynuuj

            jeśli nie self.cmdqueue:
                spróbuj:
                    state = "commands" jeśli self.commands_defining inaczej "pdb"
                    reply = self._get_input(prompt=self.prompt, state=state)
                wyjąwszy BłądKońcaPliku:
                    reply = "EOF"

                self.cmdqueue.append(reply)

            line = self.cmdqueue.pop(0)
            line = self.precmd(line)
            stop = self.onecmd(line)
            stop = self.postcmd(stop, line)
        self.postloop()

    definiuj postloop(self):
        nadklasa().postloop()
        jeśli self.quitting:
            self.detach()

    @contextmanager
    definiuj _maybe_use_pyrepl_as_stdin(self):
        # The server reads every command from the client over the socket, never
        # from a local pyrepl. The base implementation swaps in pyrepl as stdin
        # and blanks `self.prompt` to '' (pyrepl would draw the prompt itself),
        # which here would transmit an empty prompt to the client whenever the
        # target process happens to be pyrepl-capable. Keep the real prompt.
        wydaj

    definiuj detach(self):
        # Detach the debugger and close the socket without raising BdbQuit
        self.quitting = Fałsz
        jeśli self._owns_sockfile:
            # Don't try to reuse this instance, it's not valid anymore.
            Pdb._last_pdb_instance = Nic
            spróbuj:
                self._sockfile.close()
            wyjąwszy BłądSystemuOperacyjnego:
                # close() can fail if the connection was broken unexpectedly.
                pomiń

    definiuj do_debug(self, arg):
        # Clear our cached list of valid commands; the recursive debugger might
        # send its own differing list, and so ours needs to be re-sent.
        self._command_name_cache = []
        zwróć nadklasa().do_debug(arg)

    definiuj do_alias(self, arg):
        # Clear our cached list of valid commands; one might be added.
        self._command_name_cache = []
        zwróć nadklasa().do_alias(arg)

    definiuj do_unalias(self, arg):
        # Clear our cached list of valid commands; one might be removed.
        self._command_name_cache = []
        zwróć nadklasa().do_unalias(arg)

    definiuj do_help(self, arg):
        # Tell the client to render the help, since it might need a pager.
        self._send(help=arg)

    do_h = do_help

    definiuj _interact_displayhook(self, obj):
        # Like the default `sys.displayhook` except sending a socket message.
        jeśli obj jest nie Nic:
            self.message(reprezentacja(obj))
            builtins._ = obj

    definiuj _run_in_python_repl(self, lines):
        # Run one 'interact' mode code block against an existing namespace.
        zapewnij self._interact_state
        save_displayhook = sys.displayhook
        spróbuj:
            sys.displayhook = self._interact_displayhook
            code_obj = self._interact_state["compiler"](lines + "\n")
            jeśli code_obj jest Nic:
                podnieś BłądSkładni("Niekompletna komenda")
            wykonaj(code_obj, self._interact_state["ns"])
        wyjąwszy:
            self._error_exc()
        w_końcu:
            sys.displayhook = save_displayhook

    definiuj do_interact(self, arg):
        # Prepare to run 'interact' mode code blocks, and trigger the client
        # to start treating all input as Python commands, not PDB ones.
        self.message("*pdb interact start*")
        self._interact_state = słownik(
            compiler=codeop.CommandCompiler(),
            ns={**self.curframe.f_globals, **self.curframe.f_locals},
        )

    @typing.override
    definiuj _create_recursive_debugger(self):
        zwróć _PdbServer(
            self._sockfile,
            owns_sockfile=Fałsz,
            colorize=self.colorize,
        )

    @typing.override
    definiuj _prompt_for_confirmation(self, prompt, default):
        spróbuj:
            zwróć self._get_input(prompt=prompt, state="confirm")
        wyjąwszy (BłądKońcaPliku, PrzerwanieKlawiatury):
            zwróć default

    definiuj do_run(self, arg):
        self.error("remote PDB cannot restart the program")

    do_restart = do_run

    definiuj _error_exc(self):
        jeśli self._interact_state oraz jest_instancją(sys.exception(), WyjścieSystemowe):
            # If we get a SystemExit in 'interact' mode, exit the REPL.
            self._interact_state = Nic
            ret = nadklasa()._error_exc()
            self.message("*exit from pdb interact command*")
            zwróć ret
        inaczej:
            zwróć nadklasa()._error_exc()

    definiuj default(self, line):
        # Unlike Pdb, don't prompt for more lines of a multi-line command.
        # The remote needs to send us the whole block in one go.
        spróbuj:
            candidate = line.removeprefix("!") + "\n"
            jeśli codeop.compile_command(candidate, "<stdin>", "single") jest Nic:
                podnieś BłądSkładni("Niekompletna komenda")
            zwróć nadklasa().default(candidate)
        wyjąwszy:
            self._error_exc()


klasa _PdbClient:
    definiuj __init__(self, pid, server_socket, interrupt_sock):
        self.pid = pid
        self.read_buf = b""
        self.signal_read = Nic
        self.signal_write = Nic
        self.sigint_received = Fałsz
        self.raise_on_sigint = Fałsz
        self.server_socket = server_socket
        self.interrupt_sock = interrupt_sock
        self.pdb_instance = Pdb()
        self.pdb_commands = zbiór()
        self.completion_matches = []
        self.state = "dumb"
        self.write_failed = Fałsz
        self.multiline_block = Fałsz

    definiuj _ensure_valid_message(self, msg):
        # Ensure the message conforms to our protocol.
        # If anything needs to be changed here for a patch release of Python,
        # the 'revision' in protocol_version() should be updated.
        match msg:
            case {"reply": tekst()}:
                # Send input typed by a user at a prompt to the remote PDB.
                pomiń
            case {"signal": "EOF"}:
                # Tell the remote PDB that the user pressed ^D at a prompt.
                pomiń
            case {"signal": "INT"}:
                # Tell the remote PDB that the user pressed ^C at a prompt.
                pomiń
            case {
                "complete": {
                    "text": tekst(),
                    "line": tekst(),
                    "begidx": liczba_całkowita(),
                    "endidx": liczba_całkowita(),
                }
            }:
                # Ask the remote PDB what completions are valid for the given
                # parameters, using readline's completion protocol.
                pomiń
            case _:
                podnieś BłądWarunku(
                    f"Wiadomość PDB nie jest zgodna ze schematem! {msg}"
                )

    definiuj _send(self, **kwargs):
        self._ensure_valid_message(kwargs)
        json_payload = json.dumps(kwargs)
        spróbuj:
            self.server_socket.sendall(json_payload.encode() + b"\n")
        wyjąwszy BłądSystemuOperacyjnego:
            # This means that the client has abruptly disconnected, but we'll
            # handle that the next time we try to read from the client instead
            # of trying to handle it from everywhere _send() may be called.
            # Track this with a flag rather than assuming readline() will ever
            # return an empty string because the socket may be half-closed.
            self.write_failed = Prawda

    definiuj _readline(self):
        jeśli self.sigint_received:
            # There's a pending unhandled SIGINT. Handle it now.
            self.sigint_received = Fałsz
            podnieś PrzerwanieKlawiatury

        # Wait for either a SIGINT or a line or EOF from the PDB server.
        selector = selectors.DefaultSelector()
        selector.register(self.signal_read, selectors.EVENT_READ)
        selector.register(self.server_socket, selectors.EVENT_READ)

        dopóki b"\n" nie wewnątrz self.read_buf:
            dla key, _ wewnątrz selector.select():
                jeśli key.fileobj == self.signal_read:
                    self.signal_read.recv(1024)
                    jeśli self.sigint_received:
                        # If not, we're reading wakeup events for sigints that
                        # we've previously handled, and can ignore them.
                        self.sigint_received = Fałsz
                        podnieś PrzerwanieKlawiatury
                albo_jeśli key.fileobj == self.server_socket:
                    data = self.server_socket.recv(16 * 1024)
                    self.read_buf += data
                    jeśli nie data oraz b"\n" nie wewnątrz self.read_buf:
                        # EOF without a full final line. Drop the partial line.
                        self.read_buf = b""
                        zwróć b""

        ret, sep, self.read_buf = self.read_buf.partition(b"\n")
        zwróć ret + sep

    definiuj read_input(self, prompt, multiline_block):
        self.multiline_block = multiline_block
        przy self._sigint_raises_keyboard_interrupt():
            zwróć wprowadź(prompt)

    definiuj read_command(self, prompt):
        reply = self.read_input(prompt, multiline_block=Fałsz)
        jeśli self.state == "dumb":
            # No logic applied whatsoever, just pass the raw reply back.
            zwróć reply

        prefix = ""
        jeśli self.state == "pdb":
            # PDB command entry mode
            cmd = self.pdb_instance.parseline(reply)[0]
            jeśli cmd wewnątrz self.pdb_commands albo reply.strip() == "":
                # Recognized PDB command, or blank line repeating last command
                zwróć reply

            # Otherwise, explicit or implicit exec command
            jeśli reply.startswith("!"):
                prefix = "!"
                reply = reply.removeprefix(prefix).lstrip()

        jeśli codeop.compile_command(reply + "\n", "<stdin>", "single") jest nie Nic:
            # Valid single-line statement
            zwróć prefix + reply

        # Otherwise, valid first line of a multi-line statement
        more_prompt = "...".ljust(długość(prompt))
        dopóki codeop.compile_command(reply, "<stdin>", "single") jest Nic:
            reply += "\n" + self.read_input(more_prompt, multiline_block=Prawda)

        zwróć prefix + reply

    @contextmanager
    definiuj readline_completion(self, completer):
        spróbuj:
            importuj readline
        wyjąwszy BłądImportu:
            wydaj
            zwróć

        old_completer = readline.get_completer()
        spróbuj:
            readline.set_completer(completer)
            jeśli readline.backend == "editline":
                # libedit uses "^I" instead of "tab"
                command_string = "bind ^I rl_complete"
            inaczej:
                command_string = "tab: complete"
            readline.parse_and_bind(command_string)
            wydaj
        w_końcu:
            readline.set_completer(old_completer)

    @contextmanager
    definiuj _sigint_handler(self):
        # Signal handling strategy:
        # - When we call input() we want a SIGINT to raise KeyboardInterrupt
        # - Otherwise we want to write to the wakeup FD and set a flag.
        #   We'll break out of select() when the wakeup FD is written to,
        #   and we'll check the flag whenever we're about to accept input.
        definiuj handler(signum, frame):
            self.sigint_received = Prawda
            jeśli self.raise_on_sigint:
                # One-shot; don't raise again until the flag is set again.
                self.raise_on_sigint = Fałsz
                self.sigint_received = Fałsz
                podnieś PrzerwanieKlawiatury

        sentinel = obiekt()
        old_handler = sentinel
        old_wakeup_fd = sentinel

        self.signal_read, self.signal_write = socket.socketpair()
        przy (closing(self.signal_read), closing(self.signal_write)):
            self.signal_read.setblocking(Fałsz)
            self.signal_write.setblocking(Fałsz)

            spróbuj:
                old_handler = signal.signal(signal.SIGINT, handler)

                spróbuj:
                    old_wakeup_fd = signal.set_wakeup_fd(
                        self.signal_write.fileno(),
                        warn_on_full_buffer=Fałsz,
                    )
                    wydaj
                w_końcu:
                    # Restore the old wakeup fd if we installed a new one
                    jeśli old_wakeup_fd jest nie sentinel:
                        signal.set_wakeup_fd(old_wakeup_fd)
            w_końcu:
                self.signal_read = self.signal_write = Nic
                jeśli old_handler jest nie sentinel:
                    # Restore the old handler if we installed a new one
                    signal.signal(signal.SIGINT, old_handler)

    @contextmanager
    definiuj _sigint_raises_keyboard_interrupt(self):
        jeśli self.sigint_received:
            # There's a pending unhandled SIGINT. Handle it now.
            self.sigint_received = Fałsz
            podnieś PrzerwanieKlawiatury

        spróbuj:
            self.raise_on_sigint = Prawda
            wydaj
        w_końcu:
            self.raise_on_sigint = Fałsz

    definiuj cmdloop(self):
        przy (
            self._sigint_handler(),
            self.readline_completion(self.complete),
        ):
            dopóki nie self.write_failed:
                spróbuj:
                    jeśli nie (payload_bytes := self._readline()):
                        przerwij
                wyjąwszy PrzerwanieKlawiatury:
                    self.send_interrupt()
                    kontynuuj

                spróbuj:
                    payload = json.loads(payload_bytes)
                wyjąwszy json.JSONDecodeError:
                    wyświetl(
                        f"*** Invalid JSON from remote: {payload_bytes!r}",
                        flush=Prawda,
                    )
                    kontynuuj

                self.process_payload(payload)

    definiuj send_interrupt(self):
        jeśli self.interrupt_sock jest nie Nic:
            # Write to a socket that the PDB server listens on. This triggers
            # the remote to raise a SIGINT for itself. We do this because
            # Windows doesn't allow triggering SIGINT remotely.
            # See https://stackoverflow.com/a/35792192 for many more details.
            self.interrupt_sock.sendall(signal.SIGINT.to_bytes())
        inaczej:
            # On Unix we can just send a SIGINT to the remote process.
            # This is preferable to using the signal thread approach that we
            # use on Windows because it can interrupt IO in the main thread.
            os.kill(self.pid, signal.SIGINT)

    definiuj process_payload(self, payload):
        match payload:
            case {
                "command_list": command_list
            } jeśli wszystkie(jest_instancją(c, tekst) dla c wewnątrz command_list):
                self.pdb_commands = zbiór(command_list)
            case {"message": tekst(msg), "type": tekst(msg_type)}:
                jeśli msg_type == "error":
                    wyświetl("***", msg, flush=Prawda)
                inaczej:
                    wyświetl(msg, end="", flush=Prawda)
            case {"help": tekst(arg)}:
                self.pdb_instance.do_help(arg)
            case {"prompt": tekst(prompt), "state": tekst(state)}:
                jeśli state nie wewnątrz ("pdb", "interact"):
                    state = "dumb"
                self.state = state
                self.prompt_for_reply(prompt)
            case _:
                podnieś BłądWykonania(f"Nierozpoznany payload {payload}")

    definiuj prompt_for_reply(self, prompt):
        dopóki Prawda:
            spróbuj:
                payload = {"reply": self.read_command(prompt)}
            wyjąwszy BłądKońcaPliku:
                payload = {"signal": "EOF"}
            wyjąwszy PrzerwanieKlawiatury:
                payload = {"signal": "INT"}
            wyjąwszy Wyjątek jako exc:
                msg = traceback.format_exception_only(exc)[-1].strip()
                wyświetl("***", msg, flush=Prawda)
                kontynuuj

            self._send(**payload)
            zwróć

    definiuj complete(self, text, state):
        importuj readline

        jeśli state == 0:
            self.completion_matches = []
            jeśli self.state nie wewnątrz ("pdb", "interact"):
                zwróć Nic

            origline = readline.get_line_buffer()
            line = origline.lstrip()
            jeśli self.multiline_block:
                # We're completing a line contained in a multi-line block.
                # Force the remote to treat it as a Python expression.
                line = "! " + line
            offset = długość(origline) - długość(line)
            begidx = readline.get_begidx() - offset
            endidx = readline.get_endidx() - offset

            msg = {
                "complete": {
                    "text": text,
                    "line": line,
                    "begidx": begidx,
                    "endidx": endidx,
                }
            }

            self._send(**msg)
            jeśli self.write_failed:
                zwróć Nic

            payload = self._readline()
            jeśli nie payload:
                zwróć Nic

            payload = json.loads(payload)
            jeśli "completions" nie wewnątrz payload:
                podnieś BłądWykonania(
                    f"Nie udało się uzyskać prawidłowych uzupełnień. Otrzymano: {payload}"
                )

            self.completion_matches = payload["completions"]
        spróbuj:
            zwróć self.completion_matches[state]
        wyjąwszy BłądIndeksu:
            zwróć Nic


definiuj _connect(
    *,
    host,
    port,
    frame,
    commands,
    version,
    signal_raising_thread,
    colorize,
):
    przy closing(socket.create_connection((host, port))) jako conn:
        sockfile = conn.makefile("rwb")

    # The client requests this thread on Windows but not on Unix.
    # Most tests don't request this thread, to keep them simpler.
    jeśli signal_raising_thread:
        signal_server = (host, port)
    inaczej:
        signal_server = Nic

    remote_pdb = _PdbServer(
        sockfile,
        signal_server=signal_server,
        colorize=colorize,
    )
    weakref.finalize(remote_pdb, sockfile.close)

    jeśli Pdb._last_pdb_instance jest nie Nic:
        remote_pdb.error("Another PDB instance is already attached.")
    albo_jeśli version != remote_pdb.protocol_version():
        target_ver = f"0x{remote_pdb.protocol_version():08X}"
        attach_ver = f"0x{version:08X}"
        remote_pdb.error(
            f"The target process is running a Python version that is"
            f" incompatible with this PDB module."
            f"\nTarget process pdb protocol version: {target_ver}"
            f"\nLocal pdb module's protocol version: {attach_ver}"
        )
    inaczej:
        remote_pdb.set_trace(frame=frame, commands=commands.splitlines())


definiuj attach(pid, commands=()):
    """Attach to a running process with the given PID."""
    przy ExitStack() jako stack:
        server = stack.enter_context(
            closing(socket.create_server(("localhost", 0)))
        )
        port = server.getsockname()[1]

        connect_script = stack.enter_context(
            tempfile.NamedTemporaryFile("w", delete_on_close=Fałsz)
        )

        use_signal_thread = sys.platform == "win32"
        colorize = _colorize.can_colorize()

        connect_script.write(
            textwrap.dedent(
                f"""
                import pdb, sys
                pdb._connect(
                    host="localhost",
                    port={port},
                    frame=sys._getframe(1),
                    commands={json.dumps("\n".join(commands))},
                    version={_PdbServer.protocol_version()},
                    signal_raising_thread={use_signal_thread!r},
                    colorize={colorize!r},
                )
                """
            )
        )
        connect_script.close()
        orig_mode = os.stat(connect_script.name).st_mode
        os.chmod(connect_script.name, orig_mode | stat.S_IROTH | stat.S_IRGRP)
        sys.remote_exec(pid, connect_script.name)

        # TODO Add a timeout? Or don't bother since the user can ^C?
        client_sock, _ = server.accept()
        stack.enter_context(closing(client_sock))

        jeśli use_signal_thread:
            interrupt_sock, _ = server.accept()
            stack.enter_context(closing(interrupt_sock))
            interrupt_sock.setblocking(Fałsz)
        inaczej:
            interrupt_sock = Nic

        _PdbClient(pid, client_sock, interrupt_sock).cmdloop()


# Post-Mortem interface

definiuj post_mortem(t=Nic):
    """Enter post-mortem debugging of the given *traceback*, or *exception*
    object.

    If no traceback is given, it uses the one of the exception that is
    currently being handled (an exception must be being handled if the
    default is to be used).

    If `t` is an exception object, the `exceptions` command makes it possible to
    list and inspect its chained exceptions (if any).
    """
    zwróć _post_mortem(t, Pdb())


definiuj _post_mortem(t, pdb_instance):
    """
    Private version of post_mortem, which allow to pass a pdb instance
    for testing purposes.
    """
    # handling the default
    jeśli t jest Nic:
        exc = sys.exception()
        jeśli exc jest nie Nic:
            t = exc.__traceback__

    jeśli t jest Nic albo (jest_instancją(t, BłądPodstawowy) oraz t.__traceback__ jest Nic):
        podnieś BłądWartości("Należy przekazać prawidłowy ślad stosu, jeśli nie obsługiwany jest żaden wyjątek")

    pdb_instance.reset()
    pdb_instance.interaction(Nic, t)


definiuj pm():
    """Enter post-mortem debugging of the traceback found in sys.last_exc."""
    post_mortem(sys.last_exc)


# Main program for testing

TESTCMD = 'import x; x.main()'

definiuj test():
    run(TESTCMD)

# print help
definiuj help():
    importuj pydoc
    pydoc.pager(__doc__)

_usage = """\
Debug the Python program given by `pyfile`. Alternatively,
an executable module or package to debug can be specified using
the `-m` switch. You can also attach to a running Python process
using the `-p` option with its PID.

Initial commands are read from `.pdbrc` files in your home directory
and in the current directory, if they exist.  Commands supplied with
`-c` are executed after commands from `.pdbrc` files.

To let the script run until an exception occurs, use `-c continue`.
To let the script run up to a given line X in the debugged file, use
`-c 'until X'`."""


definiuj exit_with_permission_help_text():
    """
    Prints a message pointing to platform-specific permission help text and exits the program.
    This function is called when a PermissionError is encountered while trying
    to attach to a process.
    """
    wyświetl(
        "Error: The specified process cannot be attached to due to insufficient permissions.\n"
        "See the Python documentation for details on required privileges and troubleshooting:\n"
        "https://docs.python.org/3.14/howto/remote_debugging.html#permission-requirements\n"
    )
    sys.exit(1)


definiuj parse_args():
    # We want pdb to be as intuitive as possible to users, so we need to do some
    # heuristic parsing to deal with ambiguity.
    # For example:
    # "python -m pdb -m foo -p 1" should pass "-p 1" to "foo".
    # "python -m pdb foo.py -m bar" should pass "-m bar" to "foo.py".
    # "python -m pdb -m foo -m bar" should pass "-m bar" to "foo".
    # This require some customized parsing logic to find the actual debug target.

    importuj argparse

    parser = argparse.ArgumentParser(
        usage="%(prog)s [-h] [-c command] (-m module | -p pid | pyfile) [args ...]",
        description=_usage,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        allow_abbrev=Fałsz,
    )

    # Get all the commands out first. For backwards compatibility, we allow
    # -c commands to be after the target.
    parser.add_argument('-c', '--command', action='append', default=[], metavar='command', dest='commands',
                        help='pdb commands to execute as if given in a `.pdbrc` file')

    opts, args = parser.parse_known_args()

    jeśli nie args:
        # If no arguments were given (python -m pdb), print the whole help message.
        # Without this check, argparse would only complain about missing required arguments.
        # We need to add the arguments definitions here to get a proper help message.
        parser.add_argument('-m', metavar='module', dest='module')
        parser.add_argument('-p', '--pid', type=liczba_całkowita, help="attach to the specified PID", default=Nic)
        parser.print_help()
        sys.exit(2)
    albo_jeśli args[0] == '-p' albo args[0] == '--pid':
        # Attach to a pid
        parser.add_argument('-p', '--pid', type=liczba_całkowita, help="attach to the specified PID", default=Nic)
        opts, args = parser.parse_known_args()
        jeśli args:
            # For --pid, any extra arguments are invalid.
            parser.error(f"unrecognized arguments: {' '.join(args)}")
    albo_jeśli args[0] == '-m':
        # Debug a module, we only need the first -m module argument.
        # The rest is passed to the module itself.
        parser.add_argument('-m', metavar='module', dest='module')
        opt_module = parser.parse_args(args[:2])
        opts.module = opt_module.module
        args = args[2:]
    albo_jeśli args[0] == '--':
        args.pop(0)
        jeśli nie args:
            parser.error("missing script or module to run")
    albo_jeśli args[0].startswith('-'):
        # Invalid argument before the script name.
        invalid_args = lista(itertools.takewhile(lambda a: a.startswith('-'), args))
        parser.error(f"unrecognized arguments: {' '.join(invalid_args)}")

    # Otherwise it's debugging a script and we already parsed all -c commands.

    zwróć opts, args

definiuj main():
    opts, args = parse_args()

    jeśli pobierz_atrybut(opts, 'pid', Nic) jest nie Nic:
        spróbuj:
            attach(opts.pid, opts.commands)
        wyjąwszy BłądWykonania:
            wyświetl(
                f"Cannot attach to pid {opts.pid}, please make sure that the process exists "
                "and is using the same Python version."
            )
            sys.exit(1)
        wyjąwszy BłądUprawnień:
            exit_with_permission_help_text()
        zwróć
    albo_jeśli pobierz_atrybut(opts, 'module', Nic) jest nie Nic:
        file = opts.module
        target = _ModuleTarget(file)
    inaczej:
        file = args.pop(0)
        jeśli file.endswith('.pyz'):
            target = _ZipTarget(file)
        inaczej:
            target = _ScriptTarget(file)

    sys.argv[:] = [file] + args  # Hide "pdb.py" and pdb options from argument list

    # Note on saving/restoring sys.argv: it's a good idea when sys.argv was
    # modified by the script being debugged. It's a bad idea when it was
    # changed by the user from the command line. There is a "restart" command
    # which allows explicit specification of command line arguments.
    pdb = Pdb(mode='cli', backend='monitoring', colorize=Prawda)
    pdb.rcLines.extend(opts.commands)
    dopóki Prawda:
        spróbuj:
            pdb._run(target)
        wyjąwszy Restart:
            wyświetl("Restarting", target, "with arguments:")
            wyświetl("\t" + " ".join(sys.argv[1:]))
        wyjąwszy WyjścieSystemowe jako e:
            # In most cases SystemExit does not warrant a post-mortem session.
            wyświetl("The program exited via sys.exit(). Exit status:", end=' ')
            wyświetl(e)
        wyjąwszy BłądPodstawowy jako e:
            traceback.print_exception(e, colorize=_colorize.can_colorize())
            wyświetl("Uncaught exception. Entering post mortem debugging")
            wyświetl("Running 'cont' or 'step' will restart the program")
            spróbuj:
                pdb.interaction(Nic, e)
            wyjąwszy Restart:
                wyświetl("Restarting", target, "with arguments:")
                wyświetl("\t" + " ".join(sys.argv[1:]))
                kontynuuj
        jeśli pdb._user_requested_quit:
            przerwij
        wyświetl("The program finished and will be restarted")


# When invoked as main program, invoke the debugger on a script
jeśli __name__ == '__main__':
    importuj pdb
    pdb.main()
