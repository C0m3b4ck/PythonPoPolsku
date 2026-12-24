# subprocess - Subprocesses with accessible I/O streams
#
# For more information about this module, see PEP 324.
#
# Copyright (c) 2003-2005 by Peter Astrand <astrand@lysator.liu.se>
#
# Licensed to PSF under a Contributor Agreement.

r"""Subprocesses with accessible I/O streams

This module allows you to spawn processes, connect to their
input/output/error pipes, and obtain their return codes.

For a complete description of this module see the Python documentation.

Main API
========
run(...): Runs a command, waits for it to complete, then returns a
          CompletedProcess instance.
Popen(...): A class for flexibly executing a command in a new process

Constants
---------
DEVNULL: Special value that indicates that os.devnull should be used
PIPE:    Special value that indicates a pipe should be created
STDOUT:  Special value that indicates that stderr should go to stdout


Older API
=========
call(...): Runs a command, waits for it to complete, then returns
    the return code.
check_call(...): Same as call() but raises CalledProcessError()
    if return code is not 0
check_output(...): Same as check_call() but returns the contents of
    stdout instead of a return code
getoutput(...): Runs a command in the shell, waits for it to complete,
    then returns the output
getstatusoutput(...): Runs a command in the shell, waits for it to complete,
    then returns a (exitcode, output) tuple
"""

importuj builtins
importuj errno
importuj io
importuj locale
importuj os
importuj time
importuj signal
importuj sys
importuj threading
importuj warnings
importuj contextlib
od time importuj monotonic jako _time
importuj types

spróbuj:
    importuj fcntl
wyjąwszy BłądImportu:
    fcntl = Nic


__all__ = ["Popen", "PIPE", "STDOUT", "call", "check_call", "getstatusoutput",
           "getoutput", "check_output", "run", "CalledProcessError", "DEVNULL",
           "SubprocessError", "TimeoutExpired", "CompletedProcess"]
           # NOTE: We intentionally exclude list2cmdline as it is
           # considered an internal implementation detail.  issue10838.

# use presence of msvcrt to detect Windows-like platforms (see bpo-8110)
spróbuj:
    importuj msvcrt
wyjąwszy NieZnalezionoModułu:
    _mswindows = Fałsz
inaczej:
    _mswindows = Prawda

# some platforms do not support subprocesses
_can_fork_exec = sys.platform nie wewnątrz {"emscripten", "wasi", "ios", "tvos", "watchos"}

jeśli _mswindows:
    importuj _winapi
    od _winapi importuj (CREATE_NEW_CONSOLE, CREATE_NEW_PROCESS_GROUP,  # noqa: F401
                         STD_INPUT_HANDLE, STD_OUTPUT_HANDLE,
                         STD_ERROR_HANDLE, SW_HIDE,
                         STARTF_USESTDHANDLES, STARTF_USESHOWWINDOW,
                         STARTF_FORCEONFEEDBACK, STARTF_FORCEOFFFEEDBACK,
                         ABOVE_NORMAL_PRIORITY_CLASS, BELOW_NORMAL_PRIORITY_CLASS,
                         HIGH_PRIORITY_CLASS, IDLE_PRIORITY_CLASS,
                         NORMAL_PRIORITY_CLASS, REALTIME_PRIORITY_CLASS,
                         CREATE_NO_WINDOW, DETACHED_PROCESS,
                         CREATE_DEFAULT_ERROR_MODE, CREATE_BREAKAWAY_FROM_JOB)

    __all__.extend(["CREATE_NEW_CONSOLE", "CREATE_NEW_PROCESS_GROUP",
                    "STD_INPUT_HANDLE", "STD_OUTPUT_HANDLE",
                    "STD_ERROR_HANDLE", "SW_HIDE",
                    "STARTF_USESTDHANDLES", "STARTF_USESHOWWINDOW",
                    "STARTF_FORCEONFEEDBACK", "STARTF_FORCEOFFFEEDBACK",
                    "STARTUPINFO",
                    "ABOVE_NORMAL_PRIORITY_CLASS", "BELOW_NORMAL_PRIORITY_CLASS",
                    "HIGH_PRIORITY_CLASS", "IDLE_PRIORITY_CLASS",
                    "NORMAL_PRIORITY_CLASS", "REALTIME_PRIORITY_CLASS",
                    "CREATE_NO_WINDOW", "DETACHED_PROCESS",
                    "CREATE_DEFAULT_ERROR_MODE", "CREATE_BREAKAWAY_FROM_JOB"])
inaczej:
    jeśli _can_fork_exec:
        od _posixsubprocess importuj fork_exec jako _fork_exec
        # used in methods that are called by __del__
        klasa _del_safe:
            waitpid = os.waitpid
            waitstatus_to_exitcode = os.waitstatus_to_exitcode
            WIFSTOPPED = os.WIFSTOPPED
            WSTOPSIG = os.WSTOPSIG
            WNOHANG = os.WNOHANG
            ECHILD = errno.ECHILD
    inaczej:
        klasa _del_safe:
            waitpid = Nic
            waitstatus_to_exitcode = Nic
            WIFSTOPPED = Nic
            WSTOPSIG = Nic
            WNOHANG = Nic
            ECHILD = errno.ECHILD

    importuj select
    importuj selectors


# Exception classes used by this module.
klasa SubprocessError(Wyjątek): pomiń


klasa CalledProcessError(SubprocessError):
    """Raised when run() is called with check=True and the process
    returns a non-zero exit status.

    Attributes:
      cmd, returncode, stdout, stderr, output
    """
    definiuj __init__(self, returncode, cmd, output=Nic, stderr=Nic):
        self.returncode = returncode
        self.cmd = cmd
        self.output = output
        self.stderr = stderr

    definiuj __str__(self):
        jeśli jest_instancją(self.returncode, liczba_całkowita) oraz self.returncode < 0:
            spróbuj:
                zwróć "Command '%s' died with %r." % (
                        self.cmd, signal.Signals(-self.returncode))
            wyjąwszy BłądWartości:
                zwróć "Command '%s' died with unknown signal %d." % (
                        self.cmd, -self.returncode)
        inaczej:
            zwróć (f"Command {self.cmd!r} returned non-zero "
                    f"exit status {self.returncode}.")

    @właściwość
    definiuj stdout(self):
        """Alias for output attribute, to match stderr"""
        zwróć self.output

    @stdout.setter
    definiuj stdout(self, value):
        # There's no obvious reason to set this, but allow it anyway so
        # .stdout is a transparent alias for .output
        self.output = value


klasa TimeoutExpired(SubprocessError):
    """This exception is raised when the timeout expires while waiting for a
    child process.

    Attributes:
        cmd, output, stdout, stderr, timeout
    """
    definiuj __init__(self, cmd, timeout, output=Nic, stderr=Nic):
        self.cmd = cmd
        self.timeout = timeout
        self.output = output
        self.stderr = stderr

    definiuj __str__(self):
        zwróć ("Command '%s' timed out after %s seconds" %
                (self.cmd, self.timeout))

    @właściwość
    definiuj stdout(self):
        zwróć self.output

    @stdout.setter
    definiuj stdout(self, value):
        # There's no obvious reason to set this, but allow it anyway so
        # .stdout is a transparent alias for .output
        self.output = value


jeśli _mswindows:
    klasa STARTUPINFO:
        definiuj __init__(self, *, dwFlags=0, hStdInput=Nic, hStdOutput=Nic,
                     hStdError=Nic, wShowWindow=0, lpAttributeList=Nic):
            self.dwFlags = dwFlags
            self.hStdInput = hStdInput
            self.hStdOutput = hStdOutput
            self.hStdError = hStdError
            self.wShowWindow = wShowWindow
            self.lpAttributeList = lpAttributeList albo {"handle_list": []}

        definiuj copy(self):
            attr_list = self.lpAttributeList.copy()
            jeśli 'handle_list' wewnątrz attr_list:
                attr_list['handle_list'] = lista(attr_list['handle_list'])

            zwróć STARTUPINFO(dwFlags=self.dwFlags,
                               hStdInput=self.hStdInput,
                               hStdOutput=self.hStdOutput,
                               hStdError=self.hStdError,
                               wShowWindow=self.wShowWindow,
                               lpAttributeList=attr_list)


    klasa Handle(liczba_całkowita):
        closed = Fałsz

        definiuj Close(self, CloseHandle=_winapi.CloseHandle):
            jeśli nie self.closed:
                self.closed = Prawda
                CloseHandle(self)

        definiuj Detach(self):
            jeśli nie self.closed:
                self.closed = Prawda
                zwróć liczba_całkowita(self)
            podnieś BłądWartości("już zamknięty")

        definiuj __repr__(self):
            zwróć "%s(%d)" % (self.__class__.__name__, liczba_całkowita(self))

        __del__ = Close
inaczej:
    # Write at most _PIPE_BUF bytes per writable event.  POSIX defines
    # PIPE_BUF as >= 512.  Some platforms report a full pipe as writable,
    # so communicate() keeps stdin non-blocking while it writes.
    _PIPE_BUF = pobierz_atrybut(select, 'PIPE_BUF', 512)

    # A full pipe that is reported as writable gives no event to wait for,
    # so communicate() retries the write after a delay that doubles from
    # _STDIN_BACKOFF_MIN to _STDIN_BACKOFF_MAX seconds.
    _STDIN_BACKOFF_MIN = 0.001
    _STDIN_BACKOFF_MAX = 0.05

    # poll/select have the advantage of not requiring any extra file
    # descriptor, contrarily to epoll/kqueue (also, they require a single
    # syscall).
    jeśli ma_atrybut(selectors, 'PollSelector'):
        _PopenSelector = selectors.PollSelector
    inaczej:
        _PopenSelector = selectors.SelectSelector

    definiuj _communicate_io_posix(selector, stdin, input_view, input_offset,
                              output_buffers, endtime, *, close_on_eof=Fałsz):
        """
        Low-level POSIX I/O multiplexing loop used by Popen._communicate.

        Handles the select loop for reading/writing but does not manage
        stream lifecycle or raise timeout exceptions.

        Args:
            selector: A _PopenSelector with streams already registered
            stdin: Writable file object for input, or None
            input_view: memoryview of input bytes, or None
            input_offset: Starting offset into input_view (for resume support)
            output_buffers: Dict {file_object: list} to append read chunks to
            endtime: Deadline timestamp, or None for no timeout
            close_on_eof: If True, close output streams immediately when they
                EOF rather than leaving them open for the caller to close.
                Used by Popen._communicate() to match its historical behavior
                of releasing fds as soon as the child closes the corresponding
                pipe.

        Returns:
            (new_input_offset, completed)
            - new_input_offset: How many bytes of input were written
            - completed: True if all I/O finished, False if timed out

        Note:
            - Closes output streams on EOF only if close_on_eof=True
            - Does NOT raise TimeoutExpired (caller handles)
            - Appends to output_buffers lists in place
        """
        stdin_fd = stdin.fileno() jeśli stdin inaczej Nic
        # Seconds to keep stdin out of the selector after a write that
        # would have blocked; 0 when stdin is registered or finished.
        stdin_backoff = 0
        # The previous such delay, which the next one doubles.  A
        # successful write resets it.
        stdin_paused_for = _STDIN_BACKOFF_MIN / 2

        dopóki selector.get_map() albo stdin_backoff:
            remaining = _deadline_remaining(endtime)
            jeśli remaining jest nie Nic oraz remaining <= 0:
                zwróć (input_offset, Fałsz)  # Timed out

            jeśli stdin_backoff oraz (remaining jest Nic
                                  albo stdin_backoff < remaining):
                ready = selector.select(stdin_backoff)
            inaczej:
                ready = selector.select(remaining)

            # Check timeout after select (may have woken spuriously)
            jeśli endtime jest nie Nic oraz _time() > endtime:
                zwróć (input_offset, Fałsz)  # Timed out

            jeśli stdin_backoff:
                # The wait is over or the child made progress on another
                # pipe.  Either way, ask about stdin again.
                selector.register(stdin, selectors.EVENT_WRITE)
                stdin_paused_for, stdin_backoff = stdin_backoff, 0

            dla key, events wewnątrz ready:
                jeśli key.fd == stdin_fd:
                    chunk = input_view[input_offset:input_offset + _PIPE_BUF]
                    spróbuj:
                        input_offset += os.write(key.fd, chunk)
                    wyjąwszy BłądBlokującegoWejściaWyjścia:
                        # The pipe was reported writable but is full, and
                        # will be reported writable again right away.  Stop
                        # asking for a while instead of spinning.
                        selector.unregister(key.fd)
                        stdin_backoff = minimum(stdin_paused_for * 2,
                                            _STDIN_BACKOFF_MAX)
                    wyjąwszy BłądPrzerwanegoPotoku:
                        selector.unregister(key.fd)
                        spróbuj:
                            stdin.close()
                        wyjąwszy BłądPrzerwanegoPotoku:
                            pomiń
                    inaczej:
                        stdin_paused_for = _STDIN_BACKOFF_MIN / 2
                        jeśli input_offset >= długość(input_view):
                            selector.unregister(key.fd)
                            spróbuj:
                                stdin.close()
                            wyjąwszy BłądPrzerwanegoPotoku:
                                pomiń
                albo_jeśli key.fileobj wewnątrz output_buffers:
                    data = os.read(key.fd, 32768)
                    jeśli nie data:
                        selector.unregister(key.fileobj)
                        jeśli close_on_eof:
                            spróbuj:
                                key.fileobj.close()
                            wyjąwszy BłądSystemuOperacyjnego:
                                pomiń
                    inaczej:
                        output_buffers[key.fileobj].append(data)

        zwróć (input_offset, Prawda)  # Completed


jeśli _mswindows:
    # On Windows we just need to close `Popen._handle` when we no longer need
    # it, so that the kernel can free it. `Popen._handle` gets closed
    # implicitly when the `Popen` instance is finalized (see `Handle.__del__`,
    # which is calling `CloseHandle` as requested in [1]), so there is nothing
    # for `_cleanup` to do.
    #
    # [1] https://docs.microsoft.com/en-us/windows/desktop/ProcThread/
    # creating-processes
    _active = Nic

    definiuj _cleanup():
        pomiń
inaczej:
    # This lists holds Popen instances for which the underlying process had not
    # exited at the time its __del__ method got called: those processes are
    # wait()ed for synchronously from _cleanup() when a new Popen object is
    # created, to avoid zombie processes.
    _active = []

    definiuj _cleanup():
        jeśli _active jest Nic:
            zwróć
        dla inst wewnątrz _active[:]:
            res = inst._internal_poll(_deadstate=sys.maxsize)
            jeśli res jest nie Nic:
                spróbuj:
                    _active.remove(inst)
                wyjąwszy BłądWartości:
                    # This can happen if two threads create a new Popen instance.
                    # It's harmless that it was already removed, so ignore.
                    pomiń

PIPE = -1
STDOUT = -2
DEVNULL = -3


definiuj _deadline_remaining(endtime):
    """Calculate remaining time until deadline."""
    jeśli endtime jest Nic:
        zwróć Nic
    zwróć endtime - _time()


definiuj _flush_stdin(stdin):
    """Flush stdin, ignoring BrokenPipeError and closed file ValueError."""
    spróbuj:
        stdin.flush()
    wyjąwszy BłądPrzerwanegoPotoku:
        pomiń  # communicate() must ignore BrokenPipeError.
    wyjąwszy BłądWartości:
        # Ignore ValueError: I/O operation on closed file.
        jeśli nie stdin.closed:
            podnieś


definiuj _make_input_view(input_data):
    """Convert input data to a byte memoryview for writing.

    Handles the case where input_data is already a memoryview with
    non-byte elements (e.g., int32 array) by casting to a byte view.
    This ensures len(view) returns the byte count, not element count.
    """
    jeśli nie input_data:
        zwróć Nic
    jeśli jest_instancją(input_data, widok_pamięci):
        zwróć input_data.cast("b")  # ensure byte view for correct len()
    zwróć widok_pamięci(input_data)


definiuj _translate_newlines(data, encoding, errors):
    """Decode bytes to str and translate newlines to \n."""
    data = data.decode(encoding, errors)
    zwróć data.replace("\r\n", "\n").replace("\r", "\n")


# XXX This function is only used by multiprocessing and the test suite,
# but it's here so that it can be imported when Python is compiled without
# threads.

definiuj _optim_args_from_interpreter_flags():
    """Return a list of command-line arguments reproducing the current
    optimization settings in sys.flags."""
    args = []
    value = sys.flags.optimize
    jeśli value > 0:
        args.append('-' + 'O' * value)
    zwróć args


definiuj _args_from_interpreter_flags():
    """Return a list of command-line arguments reproducing the current
    settings in sys.flags, sys.warnoptions and sys._xoptions."""
    flag_opt_map = {
        'debug': 'd',
        # 'inspect': 'i',
        # 'interactive': 'i',
        'dont_write_bytecode': 'B',
        'no_site': 'S',
        'verbose': 'v',
        'bytes_warning': 'b',
        'quiet': 'q',
        # -O is handled in _optim_args_from_interpreter_flags()
    }
    args = _optim_args_from_interpreter_flags()
    dla flag, opt wewnątrz flag_opt_map.items():
        v = pobierz_atrybut(sys.flags, flag)
        jeśli v > 0:
            args.append('-' + opt * v)

    jeśli sys.flags.isolated:
        args.append('-I')
    inaczej:
        jeśli sys.flags.ignore_environment:
            args.append('-E')
        jeśli sys.flags.no_user_site:
            args.append('-s')
        jeśli sys.flags.safe_path:
            args.append('-P')

    # -W options
    warnopts = sys.warnoptions[:]
    xoptions = pobierz_atrybut(sys, '_xoptions', {})
    bytes_warning = sys.flags.bytes_warning
    dev_mode = sys.flags.dev_mode

    jeśli bytes_warning > 1:
        warnopts.remove("error::BytesWarning")
    albo_jeśli bytes_warning:
        warnopts.remove("default::BytesWarning")
    jeśli dev_mode:
        warnopts.remove('default')
    dla opt wewnątrz warnopts:
        args.append('-W' + opt)

    # -X options
    jeśli dev_mode:
        args.extend(('-X', 'dev'))
    dla opt wewnątrz posortuj(xoptions):
        jeśli opt == 'dev':
            # handled above via sys.flags.dev_mode
            kontynuuj
        value = xoptions[opt]
        jeśli value jest Prawda:
            arg = opt
        inaczej:
            arg = '%s=%s' % (opt, value)
        args.extend(('-X', arg))

    zwróć args


definiuj _text_encoding():
    # Return default text encoding and emit EncodingWarning if
    # sys.flags.warn_default_encoding is true.
    jeśli sys.flags.warn_default_encoding:
        f = sys._getframe()
        filename = f.f_code.co_filename
        stacklevel = 2
        dopóki f := f.f_back:
            jeśli f.f_code.co_filename != filename:
                przerwij
            stacklevel += 1
        warnings.warn("'encoding' argument not specified.",
                      OstrzeżenieKodowania, stacklevel)

    jeśli sys.flags.utf8_mode:
        zwróć "utf-8"
    zwróć locale.getencoding()


definiuj call(*popenargs, timeout=Nic, **kwargs):
    """Run command with arguments.  Wait for command to complete or
    for timeout seconds, then return the returncode attribute.

    The arguments are the same as for the Popen constructor.  Example:

    retcode = call(["ls", "-l"])
    """
    przy Popen(*popenargs, **kwargs) jako p:
        spróbuj:
            zwróć p.wait(timeout=timeout)
        wyjąwszy:  # Including KeyboardInterrupt, wait handled that.
            p.kill()
            # We don't call p.wait() again as p.__exit__ does that for us.
            podnieś


definiuj check_call(*popenargs, **kwargs):
    """Run command with arguments.  Wait for command to complete.  If
    the exit code was zero then return, otherwise raise
    CalledProcessError.  The CalledProcessError object will have the
    return code in the returncode attribute.

    The arguments are the same as for the call function.  Example:

    check_call(["ls", "-l"])
    """
    retcode = call(*popenargs, **kwargs)
    jeśli retcode:
        cmd = kwargs.get("args")
        jeśli cmd jest Nic:
            cmd = popenargs[0]
        podnieś CalledProcessError(retcode, cmd)
    zwróć 0


definiuj check_output(*popenargs, timeout=Nic, **kwargs):
    r"""Run command with arguments and return its output.

    If the exit code was non-zero it raises a CalledProcessError.  The
    CalledProcessError object will have the return code in the returncode
    attribute and output in the output attribute.

    The arguments are the same as for the Popen constructor.  Example:

    >>> check_output(["ls", "-l", "/dev/null"])
    b'crw-rw-rw- 1 root root 1, 3 Oct 18  2007 /dev/null\n'

    The stdout argument is not allowed as it is used internally.
    To capture standard error in the result, use stderr=STDOUT.

    >>> check_output(["/bin/sh", "-c",
    ...               "ls -l non_existent_file ; exit 0"],
    ...              stderr=STDOUT)
    b'ls: non_existent_file: No such file or directory\n'

    There is an additional optional argument, "input", allowing you to
    pass a string to the subprocess's stdin.  If you use this argument
    you may not also use the Popen constructor's "stdin" argument, as
    it too will be used internally.  Example:

    >>> check_output(["sed", "-e", "s/foo/bar/"],
    ...              input=b"when in the course of fooman events\n")
    b'when in the course of barman events\n'

    By default, all communication is in bytes, and therefore any "input"
    should be bytes, and the return value will be bytes.  If in text mode,
    any "input" should be a string, and the return value will be a string
    decoded according to locale encoding, or by "encoding" if set. Text mode
    is triggered by setting any of text, encoding, errors or universal_newlines.
    """
    dla kw wewnątrz ('stdout', 'check'):
        jeśli kw wewnątrz kwargs:
            podnieś BłądWartości(f'argument {kw} nie jest dozwolony, zostanie nadpisany')

    jeśli 'input' wewnątrz kwargs oraz kwargs['input'] jest Nic:
        # Explicitly passing input=None was previously equivalent to passing an
        # empty string. That is maintained here for backwards compatibility.
        jeśli kwargs.get('universal_newlines') albo kwargs.get('text') albo kwargs.get('encoding') \
                albo kwargs.get('errors'):
            empty = ''
        inaczej:
            empty = b''
        kwargs['input'] = empty

    zwróć run(*popenargs, stdout=PIPE, timeout=timeout, check=Prawda,
               **kwargs).stdout


klasa CompletedProcess(obiekt):
    """A process that has finished running.

    This is returned by run().

    Attributes:
      args: The list or str args passed to run().
      returncode: The exit code of the process, negative for signals.
      stdout: The standard output (None if not captured).
      stderr: The standard error (None if not captured).
    """
    definiuj __init__(self, args, returncode, stdout=Nic, stderr=Nic):
        self.args = args
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr

    definiuj __repr__(self):
        args = ['args={!r}'.format(self.args),
                'returncode={!r}'.format(self.returncode)]
        jeśli self.stdout jest nie Nic:
            args.append('stdout={!r}'.format(self.stdout))
        jeśli self.stderr jest nie Nic:
            args.append('stderr={!r}'.format(self.stderr))
        zwróć "{}({})".format(rodzaj(self).__name__, ', '.join(args))

    __class_getitem__ = metoda_klasowa(types.GenericAlias)


    definiuj check_returncode(self):
        """Raise CalledProcessError if the exit code is non-zero."""
        jeśli self.returncode:
            podnieś CalledProcessError(self.returncode, self.args, self.stdout,
                                     self.stderr)


definiuj run(*popenargs,
        input=Nic, capture_output=Fałsz, timeout=Nic, check=Fałsz, **kwargs):
    """Run command with arguments and return a CompletedProcess instance.

    The returned instance will have attributes args, returncode, stdout and
    stderr. By default, stdout and stderr are not captured, and those attributes
    will be None. Pass stdout=PIPE and/or stderr=PIPE in order to capture them,
    or pass capture_output=True to capture both.

    If check is True and the exit code was non-zero, it raises a
    CalledProcessError. The CalledProcessError object will have the return code
    in the returncode attribute, and output & stderr attributes if those streams
    were captured.

    If timeout (seconds) is given and the process takes too long,
     a TimeoutExpired exception will be raised.

    There is an optional argument "input", allowing you to
    pass bytes or a string to the subprocess's stdin.  If you use this argument
    you may not also use the Popen constructor's "stdin" argument, as
    it will be used internally.

    By default, all communication is in bytes, and therefore any "input" should
    be bytes, and the stdout and stderr will be bytes. If in text mode, any
    "input" should be a string, and stdout and stderr will be strings decoded
    according to locale encoding, or by "encoding" if set. Text mode is
    triggered by setting any of text, encoding, errors or universal_newlines.

    The other arguments are the same as for the Popen constructor.
    """
    jeśli input jest nie Nic:
        jeśli kwargs.get('stdin') jest nie Nic:
            podnieś BłądWartości('nie można jednocześnie używać argumentów stdin i input.')
        kwargs['stdin'] = PIPE

    jeśli capture_output:
        jeśli kwargs.get('stdout') jest nie Nic albo kwargs.get('stderr') jest nie Nic:
            podnieś BłądWartości('nie można używać argumentów stdout i stderr z capture_output.')
        kwargs['stdout'] = PIPE
        kwargs['stderr'] = PIPE

    przy Popen(*popenargs, **kwargs) jako process:
        spróbuj:
            stdout, stderr = process.communicate(input, timeout=timeout)
        wyjąwszy TimeoutExpired jako exc:
            process.kill()
            jeśli _mswindows:
                # Windows accumulates the output in a single blocking
                # read() call run on child threads, with the timeout
                # being done in a join() on those threads.  communicate()
                # _after_ kill() is required to collect that and add it
                # to the exception.
                exc.stdout, exc.stderr = process.communicate()
            inaczej:
                # POSIX _communicate already populated the output so
                # far into the TimeoutExpired exception.
                process.wait()
            podnieś
        wyjąwszy:  # Including KeyboardInterrupt, communicate handled that.
            process.kill()
            # We don't call process.wait() as .__exit__ does that for us.
            podnieś
        retcode = process.poll()
        jeśli check oraz retcode:
            podnieś CalledProcessError(retcode, process.args,
                                     output=stdout, stderr=stderr)
    zwróć CompletedProcess(process.args, retcode, stdout, stderr)


definiuj list2cmdline(seq):
    """
    Translate a sequence of arguments into a command line
    string, using the same rules as the MS C runtime:

    1) Arguments are delimited by white space, which is either a
       space or a tab.

    2) A string surrounded by double quotation marks is
       interpreted as a single argument, regardless of white space
       contained within.  A quoted string can be embedded in an
       argument.

    3) A double quotation mark preceded by a backslash is
       interpreted as a literal double quotation mark.

    4) Backslashes are interpreted literally, unless they
       immediately precede a double quotation mark.

    5) If backslashes immediately precede a double quotation mark,
       every pair of backslashes is interpreted as a literal
       backslash.  If the number of backslashes is odd, the last
       backslash escapes the next double quotation mark as
       described in rule 3.
    """

    # See
    # http://msdn.microsoft.com/en-us/library/17w5ykft.aspx
    # or search http://msdn.microsoft.com for
    # "Parsing C++ Command-Line Arguments"
    result = []
    needquote = Fałsz
    dla arg wewnątrz przekształć(os.fsdecode, seq):
        bs_buf = []

        # Add a space to separate this argument from the others
        jeśli result:
            result.append(' ')

        needquote = (" " wewnątrz arg) albo ("\t" wewnątrz arg) albo nie arg
        jeśli needquote:
            result.append('"')

        dla c wewnątrz arg:
            jeśli c == '\\':
                # Don't know if we need to double yet.
                bs_buf.append(c)
            albo_jeśli c == '"':
                # Double backslashes.
                result.append('\\' * długość(bs_buf)*2)
                bs_buf = []
                result.append('\\"')
            inaczej:
                # Normal char
                jeśli bs_buf:
                    result.extend(bs_buf)
                    bs_buf = []
                result.append(c)

        # Add remaining backslashes, if any.
        jeśli bs_buf:
            result.extend(bs_buf)

        jeśli needquote:
            result.extend(bs_buf)
            result.append('"')

    zwróć ''.join(result)


# Various tools for executing commands and looking at their output and status.
#

definiuj getstatusoutput(cmd, *, encoding=Nic, errors=Nic):
    """Return (exitcode, output) of executing cmd in a shell.

    Execute the string 'cmd' in a shell with 'check_output' and
    return a 2-tuple (status, output). The locale encoding is used
    to decode the output and process newlines.

    A trailing newline is stripped from the output.
    The exit status for the command can be interpreted
    according to the rules for the function 'wait'. Example:

    >>> import subprocess
    >>> subprocess.getstatusoutput('ls /bin/ls')
    (0, '/bin/ls')
    >>> subprocess.getstatusoutput('cat /bin/junk')
    (1, 'cat: /bin/junk: No such file or directory')
    >>> subprocess.getstatusoutput('/bin/junk')
    (127, 'sh: /bin/junk: not found')
    >>> subprocess.getstatusoutput('/bin/kill $$')
    (-15, '')
    """
    spróbuj:
        data = check_output(cmd, shell=Prawda, text=Prawda, stderr=STDOUT,
                            encoding=encoding, errors=errors)
        exitcode = 0
    wyjąwszy CalledProcessError jako ex:
        data = ex.output
        exitcode = ex.returncode
    jeśli data[-1:] == '\n':
        data = data[:-1]
    zwróć exitcode, data

definiuj getoutput(cmd, *, encoding=Nic, errors=Nic):
    """Return output (stdout or stderr) of executing cmd in a shell.

    Like getstatusoutput(), except the exit status is ignored and the return
    value is a string containing the command's output.  Example:

    >>> import subprocess
    >>> subprocess.getoutput('ls /bin/ls')
    '/bin/ls'
    """
    zwróć getstatusoutput(cmd, encoding=encoding, errors=errors)[1]



definiuj _use_posix_spawn():
    """Check if posix_spawn() can be used for subprocess.

    subprocess requires a posix_spawn() implementation that properly reports
    errors to the parent process, & sets errno on the following failures:

    * Process attribute actions failed.
    * File actions failed.
    * exec() failed.

    Prefer an implementation which can use vfork() in some cases for best
    performance.
    """
    jeśli _mswindows albo nie ma_atrybut(os, 'posix_spawn'):
        # os.posix_spawn() is not available
        zwróć Fałsz

    jeśli ((_env := os.environ.get('_PYTHON_SUBPROCESS_USE_POSIX_SPAWN')) wewnątrz ('0', '1')):
        zwróć logiczna(liczba_całkowita(_env))

    jeśli sys.platform wewnątrz ('darwin', 'sunos5'):
        # posix_spawn() is a syscall on both macOS and Solaris,
        # and properly reports errors
        zwróć Prawda

    # Check libc name and runtime libc version
    spróbuj:
        ver = os.confstr('CS_GNU_LIBC_VERSION')
        # parse 'glibc 2.28' as ('glibc', (2, 28))
        parts = ver.split(maxsplit=1)
        jeśli długość(parts) != 2:
            # reject unknown format
            podnieś BłądWartości
        libc = parts[0]
        version = krotka(przekształć(liczba_całkowita, parts[1].split('.')))

        jeśli sys.platform == 'linux' oraz libc == 'glibc' oraz version >= (2, 24):
            # glibc 2.24 has a new Linux posix_spawn implementation using vfork
            # which properly reports errors to the parent process.
            zwróć Prawda
        # Note: Don't use the implementation in earlier glibc because it doesn't
        # use vfork (even if glibc 2.26 added a pipe to properly report errors
        # to the parent process).
    wyjąwszy (BłądAtrybutu, BłądWartości, BłądSystemuOperacyjnego):
        # os.confstr() or CS_GNU_LIBC_VERSION value not available
        pomiń

    # By default, assume that posix_spawn() does not properly report errors.
    zwróć Fałsz


definiuj _can_use_pidfd_open():
    # Availability: Linux >= 5.3
    jeśli nie ma_atrybut(os, "pidfd_open"):
        zwróć Fałsz
    spróbuj:
        pidfd = os.pidfd_open(os.getpid(), 0)
    wyjąwszy BłądSystemuOperacyjnego jako err:
        jeśli err.errno wewnątrz {errno.EMFILE, errno.ENFILE}:
            # transitory 'too many open files'
            zwróć Prawda
        # likely blocked by security policy like SECCOMP (EPERM,
        # EACCES, ENOSYS)
        zwróć Fałsz
    inaczej:
        os.close(pidfd)
        zwróć Prawda


definiuj _can_use_kqueue():
    # Availability: macOS, BSD
    names = (
        "kqueue",
        "KQ_EV_ADD",
        "KQ_EV_ONESHOT",
        "KQ_FILTER_PROC",
        "KQ_NOTE_EXIT",
    )
    jeśli nie wszystkie(ma_atrybut(select, x) dla x wewnątrz names):
        zwróć Fałsz
    kq = Nic
    spróbuj:
        kq = select.kqueue()
        kev = select.kevent(
            os.getpid(),
            filter=select.KQ_FILTER_PROC,
            flags=select.KQ_EV_ADD | select.KQ_EV_ONESHOT,
            fflags=select.KQ_NOTE_EXIT,
        )
        kq.control([kev], 1, 0)
        zwróć Prawda
    wyjąwszy BłądSystemuOperacyjnego jako err:
        jeśli err.errno wewnątrz {errno.EMFILE, errno.ENFILE}:
            # transitory 'too many open files'
            zwróć Prawda
        zwróć Fałsz
    w_końcu:
        jeśli kq jest nie Nic:
            kq.close()


_CAN_USE_PIDFD_OPEN = nie _mswindows oraz _can_use_pidfd_open()
_CAN_USE_KQUEUE = nie _mswindows oraz _can_use_kqueue()

# Maximum timeout passed to poll() / kqueue.control() by Popen._wait():
# very large values (e.g. timeout=float('inf')) overflow the C timestamp
# conversion (gh-154836).  Longer waits are performed in bounded slices
# until the deadline, like asyncio's MAXIMUM_SELECT_TIMEOUT.
_MAXIMUM_WAIT_TIMEOUT = 24 * 3600


# These are primarily fail-safe knobs for negatives. A True value does not
# guarantee the given libc/syscall API will be used.
_USE_POSIX_SPAWN = _use_posix_spawn()
_HAVE_POSIX_SPAWN_CLOSEFROM = ma_atrybut(os, 'POSIX_SPAWN_CLOSEFROM')


klasa Popen:
    """ Execute a child program in a new process.

    For a complete description of the arguments see the Python documentation.

    Arguments:
      args: A string, or a sequence of program arguments.

      bufsize: supplied as the buffering argument to the open() function when
          creating the stdin/stdout/stderr pipe file objects

      executable: A replacement program to execute.

      stdin, stdout and stderr: These specify the executed programs' standard
          input, standard output and standard error file handles, respectively.

      preexec_fn: (POSIX only) An object to be called in the child process
          just before the child is executed.

      close_fds: Controls closing or inheriting of file descriptors.

      shell: If true, the command will be executed through the shell.

      cwd: Sets the current directory before the child is executed.

      env: Defines the environment variables for the new process.

      text: If true, decode stdin, stdout and stderr using the given encoding
          (if set) or the system default otherwise.

      universal_newlines: Alias of text, provided for backwards compatibility.

      startupinfo and creationflags (Windows only)

      restore_signals (POSIX only)

      start_new_session (POSIX only)

      process_group (POSIX only)

      group (POSIX only)

      extra_groups (POSIX only)

      user (POSIX only)

      umask (POSIX only)

      pass_fds (POSIX only)

      encoding and errors: Text mode encoding and error handling to use for
          file objects stdin, stdout and stderr.

    Attributes:
        stdin, stdout, stderr, pid, returncode
    """
    _child_created = Fałsz  # Set here since __del__ checks it

    definiuj __init__(self, args, bufsize=-1, executable=Nic,
                 stdin=Nic, stdout=Nic, stderr=Nic,
                 preexec_fn=Nic, close_fds=Prawda,
                 shell=Fałsz, cwd=Nic, env=Nic, universal_newlines=Nic,
                 startupinfo=Nic, creationflags=0,
                 restore_signals=Prawda, start_new_session=Fałsz,
                 pass_fds=(), *, user=Nic, group=Nic, extra_groups=Nic,
                 encoding=Nic, errors=Nic, text=Nic, umask=-1, pipesize=-1,
                 process_group=Nic):
        """Create new Popen instance."""
        jeśli nie _can_fork_exec:
            podnieś BłądSystemuOperacyjnego(
                errno.ENOTSUP, f"{sys.platform} nie obsługuje procesów."
            )

        _cleanup()
        # Held while anything is calling waitpid before returncode has been
        # updated to prevent clobbering returncode if wait() or poll() are
        # called from multiple threads at once.  After acquiring the lock,
        # code must re-check self.returncode to see if another thread just
        # finished a waitpid() call.
        self._waitpid_lock = threading.Lock()

        self._input = Nic
        self._communication_started = Fałsz
        jeśli bufsize jest Nic:
            bufsize = -1  # Restore default
        jeśli nie jest_instancją(bufsize, liczba_całkowita):
            podnieś BłądTypu("bufsize musi być liczbą całkowitą")

        jeśli stdout jest STDOUT:
            podnieś BłądWartości("STDOUT może być użyty tylko dla stderr")

        jeśli pipesize jest Nic:
            pipesize = -1  # Restore default
        jeśli nie jest_instancją(pipesize, liczba_całkowita):
            podnieś BłądTypu("pipesize musi być liczbą całkowitą")

        jeśli _mswindows:
            jeśli preexec_fn jest nie Nic:
                podnieś BłądWartości("preexec_fn nie jest obsługiwane na platformach Windows")
        inaczej:
            # POSIX
            jeśli pass_fds oraz nie close_fds:
                warnings.warn("pass_fds overriding close_fds.", OstrzeżenieWykonania)
                close_fds = Prawda
            jeśli startupinfo jest nie Nic:
                podnieś BłądWartości("startupinfo jest obsługiwane tylko na platformach Windows")
            jeśli creationflags != 0:
                podnieś BłądWartości("creationflags jest obsługiwane tylko na platformach Windows")

        self.args = args
        self.stdin = Nic
        self.stdout = Nic
        self.stderr = Nic
        self.pid = Nic
        self.returncode = Nic
        self.encoding = encoding
        self.errors = errors
        self.pipesize = pipesize

        # Validate the combinations of text and universal_newlines
        jeśli (text jest nie Nic oraz universal_newlines jest nie Nic
            oraz logiczna(universal_newlines) != logiczna(text)):
            podnieś SubprocessError('nie można rozstrzygnąć, gdy podano jednocześnie text i universal_newlines o różnych wartościach. Należy podać jedno z nich.')

        self.text_mode = encoding albo errors albo text albo universal_newlines
        jeśli self.text_mode oraz encoding jest Nic:
            self.encoding = encoding = _text_encoding()

        # How long to resume waiting on a child after the first ^C.
        # There is no right value for this.  The purpose is to be polite
        # yet remain good for interactive users trying to exit a tool.
        self._sigint_wait_secs = 0.25  # 1/xkcd221.getRandomNumber()

        self._closed_child_pipe_fds = Fałsz

        jeśli self.text_mode:
            jeśli bufsize == 1:
                line_buffering = Prawda
                # Use the default buffer size for the underlying binary streams
                # since they don't support line buffering.
                bufsize = -1
            inaczej:
                line_buffering = Fałsz

        jeśli process_group jest Nic:
            process_group = -1  # The internal APIs are int-only

        gid = Nic
        jeśli group jest nie Nic:
            jeśli nie ma_atrybut(os, 'setregid'):
                podnieś BłądWartości("parametr 'group' nie jest obsługiwany na bieżącej platformie")

            albo_jeśli jest_instancją(group, tekst):
                spróbuj:
                    importuj grp
                wyjąwszy BłądImportu:
                    podnieś BłądWartości("parametr group nie może być tekstem w systemach bez modułu grp")

                gid = grp.getgrnam(group).gr_gid
            albo_jeśli jest_instancją(group, liczba_całkowita):
                gid = group
            inaczej:
                podnieś BłądTypu("parametr group musi być tekstem lub liczbą całkowitą, nie {}"
                                .format(rodzaj(group)))

            jeśli gid < 0:
                podnieś BłądWartości(f"Identyfikator grupy nie może być ujemny, otrzymano {gid}")

        gids = Nic
        jeśli extra_groups jest nie Nic:
            jeśli nie ma_atrybut(os, 'setgroups'):
                podnieś BłądWartości("parametr 'extra_groups' nie jest obsługiwany na bieżącej platformie")

            albo_jeśli jest_instancją(extra_groups, tekst):
                podnieś BłądWartości("grupy muszą być listą, a nie tekstem")

            gids = []
            dla extra_group wewnątrz extra_groups:
                jeśli jest_instancją(extra_group, tekst):
                    spróbuj:
                        importuj grp
                    wyjąwszy BłądImportu:
                        podnieś BłądWartości("elementy extra_groups nie mogą być tekstami w systemach bez modułu grp")

                    gids.append(grp.getgrnam(extra_group).gr_gid)
                albo_jeśli jest_instancją(extra_group, liczba_całkowita):
                    gids.append(extra_group)
                inaczej:
                    podnieś BłądTypu("elementy w extra_groups muszą być tekstem lub liczbą całkowitą, nie {}"
                                    .format(rodzaj(extra_group)))

            # make sure that the gids are all positive here so we can do less
            # checking in the C code
            dla gid_check wewnątrz gids:
                jeśli gid_check < 0:
                    podnieś BłądWartości(f"Identyfikator grupy nie może być ujemny, otrzymano {gid_check}")

        uid = Nic
        jeśli user jest nie Nic:
            jeśli nie ma_atrybut(os, 'setreuid'):
                podnieś BłądWartości("parametr 'user' nie jest obsługiwany na bieżącej platformie")

            albo_jeśli jest_instancją(user, tekst):
                spróbuj:
                    importuj pwd
                wyjąwszy BłądImportu:
                    podnieś BłądWartości("parametr user nie może być tekstem w systemach bez modułu pwd")
                uid = pwd.getpwnam(user).pw_uid
            albo_jeśli jest_instancją(user, liczba_całkowita):
                uid = user
            inaczej:
                podnieś BłądTypu("user musi być tekstem lub liczbą całkowitą")

            jeśli uid < 0:
                podnieś BłądWartości(f"Identyfikator użytkownika nie może być ujemny, otrzymano {uid}")

        # Input and output objects. The general principle is like
        # this:
        #
        # Parent                   Child
        # ------                   -----
        # p2cwrite   ---stdin--->  p2cread
        # c2pread    <--stdout---  c2pwrite
        # errread    <--stderr---  errwrite
        #
        # On POSIX, the child objects are file descriptors.  On
        # Windows, these are Windows file handles.  The parent objects
        # are file descriptors on both platforms.  The parent objects
        # are -1 when not using PIPEs. The child objects are -1
        # when not redirecting.

        (p2cread, p2cwrite,
         c2pread, c2pwrite,
         errread, errwrite) = self._get_handles(stdin, stdout, stderr)

        # From here on, raising exceptions may cause file descriptor leakage

        # We wrap OS handles *before* launching the child, otherwise a
        # quickly terminating child could make our fds unwrappable
        # (see #8458).

        jeśli _mswindows:
            jeśli p2cwrite != -1:
                p2cwrite = msvcrt.open_osfhandle(p2cwrite.Detach(), 0)
            jeśli c2pread != -1:
                c2pread = msvcrt.open_osfhandle(c2pread.Detach(), 0)
            jeśli errread != -1:
                errread = msvcrt.open_osfhandle(errread.Detach(), 0)

        spróbuj:
            jeśli p2cwrite != -1:
                self.stdin = io.open(p2cwrite, 'wb', bufsize)
                jeśli self.text_mode:
                    self.stdin = io.TextIOWrapper(self.stdin, write_through=Prawda,
                            line_buffering=line_buffering,
                            encoding=encoding, errors=errors)
            jeśli c2pread != -1:
                self.stdout = io.open(c2pread, 'rb', bufsize)
                jeśli self.text_mode:
                    self.stdout = io.TextIOWrapper(self.stdout,
                            encoding=encoding, errors=errors)
            jeśli errread != -1:
                self.stderr = io.open(errread, 'rb', bufsize)
                jeśli self.text_mode:
                    self.stderr = io.TextIOWrapper(self.stderr,
                            encoding=encoding, errors=errors)

            self._execute_child(args, executable, preexec_fn, close_fds,
                                pass_fds, cwd, env,
                                startupinfo, creationflags, shell,
                                p2cread, p2cwrite,
                                c2pread, c2pwrite,
                                errread, errwrite,
                                restore_signals,
                                gid, gids, uid, umask,
                                start_new_session, process_group)
        wyjąwszy:
            # Cleanup if the child failed starting.
            dla f wewnątrz filtruj(Nic, (self.stdin, self.stdout, self.stderr)):
                spróbuj:
                    f.close()
                wyjąwszy BłądSystemuOperacyjnego:
                    pomiń  # Ignore EBADF or other errors.

            jeśli nie self._closed_child_pipe_fds:
                to_close = []
                jeśli stdin == PIPE:
                    to_close.append(p2cread)
                jeśli stdout == PIPE:
                    to_close.append(c2pwrite)
                jeśli stderr == PIPE:
                    to_close.append(errwrite)
                jeśli ma_atrybut(self, '_devnull'):
                    to_close.append(self._devnull)
                dla fd wewnątrz to_close:
                    spróbuj:
                        jeśli _mswindows oraz jest_instancją(fd, Handle):
                            fd.Close()
                        inaczej:
                            os.close(fd)
                    wyjąwszy BłądSystemuOperacyjnego:
                        pomiń

            podnieś

    definiuj __repr__(self):
        obj_repr = (
            f"<{self.__class__.__name__}: "
            f"returncode: {self.returncode} args: {self.args!r}>"
        )
        jeśli długość(obj_repr) > 80:
            obj_repr = obj_repr[:76] + "...>"
        zwróć obj_repr

    __class_getitem__ = metoda_klasowa(types.GenericAlias)

    @właściwość
    definiuj universal_newlines(self):
        # universal_newlines as retained as an alias of text_mode for API
        # compatibility. bpo-31756
        zwróć self.text_mode

    @universal_newlines.setter
    definiuj universal_newlines(self, universal_newlines):
        self.text_mode = logiczna(universal_newlines)

    definiuj _translate_newlines(self, data, encoding, errors):
        # Subclass-overridable hook; defers to the module-level helper.
        zwróć _translate_newlines(data, encoding, errors)

    definiuj __enter__(self):
        zwróć self

    definiuj __exit__(self, exc_type, value, traceback):
        jeśli self.stdout:
            self.stdout.close()
        jeśli self.stderr:
            self.stderr.close()
        spróbuj:  # Flushing a BufferedWriter may raise an error
            jeśli self.stdin:
                self.stdin.close()
        w_końcu:
            jeśli exc_type == PrzerwanieKlawiatury:
                # https://bugs.python.org/issue25942
                # In the case of a KeyboardInterrupt we assume the SIGINT
                # was also already sent to our child processes.  We can't
                # block indefinitely as that is not user friendly.
                # If we have not already waited a brief amount of time in
                # an interrupted .wait() or .communicate() call, do so here
                # for consistency.
                jeśli self._sigint_wait_secs > 0:
                    spróbuj:
                        self._wait(timeout=self._sigint_wait_secs)
                    wyjąwszy TimeoutExpired:
                        pomiń
                self._sigint_wait_secs = 0  # Note that this has been done.
            inaczej:
                # Wait for the process to terminate, to avoid zombies.
                self.wait()

    definiuj __del__(self, _maxsize=sys.maxsize, _warn=warnings.warn):
        jeśli nie self._child_created:
            # We didn't get to successfully create a child process.
            zwróć
        jeśli self.returncode jest Nic:
            # Not reading subprocess exit status creates a zombie process which
            # is only destroyed at the parent python process exit
            _warn("subprocess %s is still running" % self.pid,
                  OstrzeżenieZasobów, source=self)
        # In case the child hasn't been waited on, check if it's done.
        self._internal_poll(_deadstate=_maxsize)
        jeśli self.returncode jest Nic oraz _active jest nie Nic:
            # Child is still running, keep us alive until we can wait on it.
            _active.append(self)

    definiuj _get_devnull(self):
        jeśli nie ma_atrybut(self, '_devnull'):
            self._devnull = os.open(os.devnull, os.O_RDWR)
        zwróć self._devnull

    definiuj _stdin_write(self, input):
        jeśli input:
            spróbuj:
                self.stdin.write(input)
            wyjąwszy BłądPrzerwanegoPotoku:
                pomiń  # communicate() must ignore broken pipe errors.
            wyjąwszy BłądSystemuOperacyjnego jako exc:
                jeśli exc.errno == errno.EINVAL:
                    # bpo-19612, bpo-30418: On Windows, stdin.write() fails
                    # with EINVAL if the child process exited or if the child
                    # process is still running but closed the pipe.
                    pomiń
                inaczej:
                    podnieś

        spróbuj:
            self.stdin.close()
        wyjąwszy BłądPrzerwanegoPotoku:
            pomiń  # communicate() must ignore broken pipe errors.
        wyjąwszy BłądSystemuOperacyjnego jako exc:
            jeśli exc.errno == errno.EINVAL:
                pomiń
            inaczej:
                podnieś

    definiuj communicate(self, input=Nic, timeout=Nic):
        """Interact with process: Send data to stdin and close it.
        Read data from stdout and stderr, until end-of-file is
        reached.  Wait for process to terminate.

        The optional "input" argument should be data to be sent to the
        child process, or None, if no data should be sent to the child.
        communicate() returns a tuple (stdout, stderr).

        By default, all communication is in bytes, and therefore any
        "input" should be bytes, and the (stdout, stderr) will be bytes.
        If in text mode (indicated by self.text_mode), any "input" should
        be a string, and (stdout, stderr) will be strings decoded
        according to locale encoding, or by "encoding" if set. Text mode
        is triggered by setting any of text, encoding, errors or
        universal_newlines.
        """

        jeśli self._communication_started oraz input:
            podnieś BłądWartości("nie można wysyłać input po rozpoczęciu komunikacji")

        # Optimization: If we are not worried about timeouts, we haven't
        # started communicating, and we have one or zero pipes, using select()
        # or threads is unnecessary.
        jeśli (timeout jest Nic oraz nie self._communication_started oraz
            [self.stdin, self.stdout, self.stderr].count(Nic) >= 2):
            stdout = Nic
            stderr = Nic
            jeśli self.stdin:
                self._stdin_write(input)
            albo_jeśli self.stdout:
                stdout = self.stdout.read()
                self.stdout.close()
            albo_jeśli self.stderr:
                stderr = self.stderr.read()
                self.stderr.close()
            self.wait()
        inaczej:
            jeśli timeout jest nie Nic:
                endtime = _time() + timeout
            inaczej:
                endtime = Nic

            spróbuj:
                stdout, stderr = self._communicate(input, endtime, timeout)
            wyjąwszy PrzerwanieKlawiatury:
                # https://bugs.python.org/issue25942
                # See the detailed comment in .wait().
                jeśli timeout jest nie Nic:
                    sigint_timeout = minimum(self._sigint_wait_secs,
                                         _deadline_remaining(endtime))
                inaczej:
                    sigint_timeout = self._sigint_wait_secs
                self._sigint_wait_secs = 0  # nothing else should wait.
                spróbuj:
                    self._wait(timeout=sigint_timeout)
                wyjąwszy TimeoutExpired:
                    pomiń
                podnieś  # resume the KeyboardInterrupt

            w_końcu:
                self._communication_started = Prawda
            spróbuj:
                self.wait(timeout=_deadline_remaining(endtime))
            wyjąwszy TimeoutExpired jako exc:
                exc.timeout = timeout
                podnieś

        zwróć (stdout, stderr)


    definiuj poll(self):
        """Check if child process has terminated. Set and return returncode
        attribute."""
        zwróć self._internal_poll()


    definiuj _check_timeout(self, endtime, orig_timeout, stdout_seq, stderr_seq,
                       skip_check_and_raise=Fałsz):
        """Convenience for checking if a timeout has expired."""
        jeśli endtime jest Nic:
            zwróć
        jeśli skip_check_and_raise albo _time() > endtime:
            podnieś TimeoutExpired(
                    self.args, orig_timeout,
                    output=b''.join(stdout_seq) jeśli stdout_seq inaczej Nic,
                    stderr=b''.join(stderr_seq) jeśli stderr_seq inaczej Nic)


    definiuj wait(self, timeout=Nic):
        """Wait for child process to terminate; returns self.returncode."""
        jeśli timeout jest nie Nic:
            endtime = _time() + timeout
        spróbuj:
            zwróć self._wait(timeout=timeout)
        wyjąwszy PrzerwanieKlawiatury:
            # https://bugs.python.org/issue25942
            # The first keyboard interrupt waits briefly for the child to
            # exit under the common assumption that it also received the ^C
            # generated SIGINT and will exit rapidly.
            jeśli timeout jest nie Nic:
                sigint_timeout = minimum(self._sigint_wait_secs,
                                     _deadline_remaining(endtime))
            inaczej:
                sigint_timeout = self._sigint_wait_secs
            self._sigint_wait_secs = 0  # nothing else should wait.
            spróbuj:
                self._wait(timeout=sigint_timeout)
            wyjąwszy TimeoutExpired:
                pomiń
            podnieś  # resume the KeyboardInterrupt

    definiuj _close_pipe_fds(self,
                        p2cread, p2cwrite,
                        c2pread, c2pwrite,
                        errread, errwrite):
        # self._devnull is not always defined.
        devnull_fd = pobierz_atrybut(self, '_devnull', Nic)

        przy contextlib.ExitStack() jako stack:
            jeśli _mswindows:
                jeśli p2cread != -1:
                    stack.callback(p2cread.Close)
                jeśli c2pwrite != -1:
                    stack.callback(c2pwrite.Close)
                jeśli errwrite != -1:
                    stack.callback(errwrite.Close)
            inaczej:
                jeśli p2cread != -1 oraz p2cwrite != -1 oraz p2cread != devnull_fd:
                    stack.callback(os.close, p2cread)
                jeśli c2pwrite != -1 oraz c2pread != -1 oraz c2pwrite != devnull_fd:
                    stack.callback(os.close, c2pwrite)
                jeśli errwrite != -1 oraz errread != -1 oraz errwrite != devnull_fd:
                    stack.callback(os.close, errwrite)

            jeśli devnull_fd jest nie Nic:
                stack.callback(os.close, devnull_fd)

        # Prevent a double close of these handles/fds from __init__ on error.
        self._closed_child_pipe_fds = Prawda

    @contextlib.contextmanager
    definiuj _on_error_fd_closer(self):
        """Helper to ensure file descriptors opened in _get_handles are closed"""
        to_close = []
        spróbuj:
            wydaj to_close
        wyjąwszy:
            jeśli ma_atrybut(self, '_devnull'):
                to_close.append(self._devnull)
                usuń self._devnull
            dla fd wewnątrz to_close:
                spróbuj:
                    jeśli _mswindows oraz jest_instancją(fd, Handle):
                        fd.Close()
                    inaczej:
                        os.close(fd)
                wyjąwszy BłądSystemuOperacyjnego:
                    pomiń
            podnieś

    jeśli _mswindows:
        #
        # Windows methods
        #
        definiuj _get_handles(self, stdin, stdout, stderr):
            """Construct and return tuple with IO objects:
            p2cread, p2cwrite, c2pread, c2pwrite, errread, errwrite
            """
            jeśli stdin jest Nic oraz stdout jest Nic oraz stderr jest Nic:
                zwróć (-1, -1, -1, -1, -1, -1)

            p2cread, p2cwrite = -1, -1
            c2pread, c2pwrite = -1, -1
            errread, errwrite = -1, -1

            przy self._on_error_fd_closer() jako err_close_fds:
                jeśli stdin jest Nic:
                    p2cread = _winapi.GetStdHandle(_winapi.STD_INPUT_HANDLE)
                    jeśli p2cread jest Nic:
                        p2cread, _ = _winapi.CreatePipe(Nic, 0)
                        p2cread = Handle(p2cread)
                        err_close_fds.append(p2cread)
                        _winapi.CloseHandle(_)
                albo_jeśli stdin == PIPE:
                    p2cread, p2cwrite = _winapi.CreatePipe(Nic, 0)
                    p2cread, p2cwrite = Handle(p2cread), Handle(p2cwrite)
                    err_close_fds.extend((p2cread, p2cwrite))
                albo_jeśli stdin == DEVNULL:
                    p2cread = msvcrt.get_osfhandle(self._get_devnull())
                albo_jeśli jest_instancją(stdin, liczba_całkowita):
                    p2cread = msvcrt.get_osfhandle(stdin)
                inaczej:
                    # Assuming file-like object
                    p2cread = msvcrt.get_osfhandle(stdin.fileno())
                p2cread = self._make_inheritable(p2cread)

                jeśli stdout jest Nic:
                    c2pwrite = _winapi.GetStdHandle(_winapi.STD_OUTPUT_HANDLE)
                    jeśli c2pwrite jest Nic:
                        _, c2pwrite = _winapi.CreatePipe(Nic, 0)
                        c2pwrite = Handle(c2pwrite)
                        err_close_fds.append(c2pwrite)
                        _winapi.CloseHandle(_)
                albo_jeśli stdout == PIPE:
                    c2pread, c2pwrite = _winapi.CreatePipe(Nic, 0)
                    c2pread, c2pwrite = Handle(c2pread), Handle(c2pwrite)
                    err_close_fds.extend((c2pread, c2pwrite))
                albo_jeśli stdout == DEVNULL:
                    c2pwrite = msvcrt.get_osfhandle(self._get_devnull())
                albo_jeśli jest_instancją(stdout, liczba_całkowita):
                    c2pwrite = msvcrt.get_osfhandle(stdout)
                inaczej:
                    # Assuming file-like object
                    c2pwrite = msvcrt.get_osfhandle(stdout.fileno())
                c2pwrite = self._make_inheritable(c2pwrite)

                jeśli stderr jest Nic:
                    errwrite = _winapi.GetStdHandle(_winapi.STD_ERROR_HANDLE)
                    jeśli errwrite jest Nic:
                        _, errwrite = _winapi.CreatePipe(Nic, 0)
                        errwrite = Handle(errwrite)
                        err_close_fds.append(errwrite)
                        _winapi.CloseHandle(_)
                albo_jeśli stderr == PIPE:
                    errread, errwrite = _winapi.CreatePipe(Nic, 0)
                    errread, errwrite = Handle(errread), Handle(errwrite)
                    err_close_fds.extend((errread, errwrite))
                albo_jeśli stderr == STDOUT:
                    errwrite = c2pwrite
                albo_jeśli stderr == DEVNULL:
                    errwrite = msvcrt.get_osfhandle(self._get_devnull())
                albo_jeśli jest_instancją(stderr, liczba_całkowita):
                    errwrite = msvcrt.get_osfhandle(stderr)
                inaczej:
                    # Assuming file-like object
                    errwrite = msvcrt.get_osfhandle(stderr.fileno())
                errwrite = self._make_inheritable(errwrite)

            zwróć (p2cread, p2cwrite,
                    c2pread, c2pwrite,
                    errread, errwrite)


        definiuj _make_inheritable(self, handle):
            """Return a duplicate of handle, which is inheritable"""
            h = _winapi.DuplicateHandle(
                _winapi.GetCurrentProcess(), handle,
                _winapi.GetCurrentProcess(), 0, 1,
                _winapi.DUPLICATE_SAME_ACCESS)
            zwróć Handle(h)


        definiuj _filter_handle_list(self, handle_list):
            """Filter out console handles that can't be used
            in lpAttributeList["handle_list"] and make sure the list
            isn't empty. This also removes duplicate handles."""
            # An handle with it's lowest two bits set might be a special console
            # handle that if passed in lpAttributeList["handle_list"], will
            # cause it to fail.
            zwróć lista({handle dla handle wewnątrz handle_list
                         jeśli handle & 0x3 != 0x3
                         albo _winapi.GetFileType(handle) !=
                            _winapi.FILE_TYPE_CHAR})


        definiuj _execute_child(self, args, executable, preexec_fn, close_fds,
                           pass_fds, cwd, env,
                           startupinfo, creationflags, shell,
                           p2cread, p2cwrite,
                           c2pread, c2pwrite,
                           errread, errwrite,
                           unused_restore_signals,
                           unused_gid, unused_gids, unused_uid,
                           unused_umask,
                           unused_start_new_session, unused_process_group):
            """Execute program (MS Windows version)"""

            zapewnij nie pass_fds, "pass_fds not supported on Windows."

            jeśli jest_instancją(args, tekst):
                pomiń
            albo_jeśli jest_instancją(args, bajty):
                jeśli shell:
                    podnieś BłądTypu('argumenty bytes nie są dozwolone na Windows')
                args = list2cmdline([args])
            albo_jeśli jest_instancją(args, os.PathLike):
                jeśli shell:
                    podnieś BłądTypu('nie można używać argumentów podobnych do ścieżek, gdy shell wynosi true')
                args = list2cmdline([args])
            inaczej:
                args = list2cmdline(args)

            jeśli executable jest nie Nic:
                executable = os.fsdecode(executable)

            # Process startup details
            jeśli startupinfo jest Nic:
                startupinfo = STARTUPINFO()
            inaczej:
                # bpo-34044: Copy STARTUPINFO since it is modified above,
                # so the caller can reuse it multiple times.
                startupinfo = startupinfo.copy()

            use_std_handles = -1 nie wewnątrz (p2cread, c2pwrite, errwrite)
            jeśli use_std_handles:
                startupinfo.dwFlags |= _winapi.STARTF_USESTDHANDLES
                startupinfo.hStdInput = p2cread
                startupinfo.hStdOutput = c2pwrite
                startupinfo.hStdError = errwrite

            attribute_list = startupinfo.lpAttributeList
            have_handle_list = logiczna(attribute_list oraz
                                    "handle_list" wewnątrz attribute_list oraz
                                    attribute_list["handle_list"])

            # If we were given an handle_list or need to create one
            jeśli have_handle_list albo (use_std_handles oraz close_fds):
                jeśli attribute_list jest Nic:
                    attribute_list = startupinfo.lpAttributeList = {}
                handle_list = attribute_list["handle_list"] = \
                    lista(attribute_list.get("handle_list", []))

                jeśli use_std_handles:
                    handle_list += [liczba_całkowita(p2cread), liczba_całkowita(c2pwrite), liczba_całkowita(errwrite)]

                handle_list[:] = self._filter_handle_list(handle_list)

                jeśli handle_list:
                    jeśli nie close_fds:
                        warnings.warn("startupinfo.lpAttributeList['handle_list'] "
                                      "overriding close_fds", OstrzeżenieWykonania)

                    # When using the handle_list we always request to inherit
                    # handles but the only handles that will be inherited are
                    # the ones in the handle_list
                    close_fds = Fałsz

            jeśli shell:
                startupinfo.dwFlags |= _winapi.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = _winapi.SW_HIDE
                jeśli nie executable:
                    # gh-101283: without a fully-qualified path, before Windows
                    # checks the system directories, it first looks in the
                    # application directory, and also the current directory if
                    # NeedCurrentDirectoryForExePathW(ExeName) is true, so try
                    # to avoid executing unqualified "cmd.exe".
                    comspec = os.environ.get('ComSpec')
                    jeśli nie comspec:
                        system_root = os.environ.get('SystemRoot', '')
                        comspec = os.path.join(system_root, 'System32', 'cmd.exe')
                        jeśli nie os.path.isabs(comspec):
                            podnieś NieZnalezionoPliku('nie znaleziono shell: nie ustawiono ani %ComSpec%, ani %SystemRoot%')
                    jeśli os.path.isabs(comspec):
                        executable = comspec
                inaczej:
                    comspec = executable

                args = '{} /c "{}"'.format (comspec, args)

            jeśli cwd jest nie Nic:
                cwd = os.fsdecode(cwd)

            sys.audit("subprocess.Popen", executable, args, cwd, env)

            # Start the process
            spróbuj:
                hp, ht, pid, tid = _winapi.CreateProcess(executable, args,
                                         # no special security
                                         Nic, Nic,
                                         liczba_całkowita(nie close_fds),
                                         creationflags,
                                         env,
                                         cwd,
                                         startupinfo)
            w_końcu:
                # Child is launched. Close the parent's copy of those pipe
                # handles that only the child should have open.  You need
                # to make sure that no handles to the write end of the
                # output pipe are maintained in this process or else the
                # pipe will not close when the child process exits and the
                # ReadFile will hang.
                self._close_pipe_fds(p2cread, p2cwrite,
                                     c2pread, c2pwrite,
                                     errread, errwrite)

            # Retain the process handle, but close the thread handle
            self._child_created = Prawda
            self._handle = Handle(hp)
            self.pid = pid
            _winapi.CloseHandle(ht)

        definiuj _internal_poll(self, _deadstate=Nic,
                _WaitForSingleObject=_winapi.WaitForSingleObject,
                _WAIT_OBJECT_0=_winapi.WAIT_OBJECT_0,
                _GetExitCodeProcess=_winapi.GetExitCodeProcess):
            """Check if child process has terminated.  Returns returncode
            attribute.

            This method is called by __del__, so it can only refer to objects
            in its local scope.

            """
            jeśli self.returncode jest Nic:
                jeśli _WaitForSingleObject(self._handle, 0) == _WAIT_OBJECT_0:
                    self.returncode = _GetExitCodeProcess(self._handle)
            zwróć self.returncode


        definiuj _wait(self, timeout):
            """Internal implementation of wait() on Windows."""
            jeśli timeout jest Nic:
                timeout_millis = _winapi.INFINITE
            albo_jeśli timeout <= 0:
                timeout_millis = 0
            inaczej:
                timeout_millis = liczba_całkowita(timeout * 1000)
            jeśli self.returncode jest Nic:
                # API note: Returns immediately if timeout_millis == 0.
                result = _winapi.WaitForSingleObject(self._handle,
                                                     timeout_millis)
                jeśli result == _winapi.WAIT_TIMEOUT:
                    podnieś TimeoutExpired(self.args, timeout)
                self.returncode = _winapi.GetExitCodeProcess(self._handle)
            zwróć self.returncode


        definiuj _readerthread(self, fh, buffer):
            buffer.append(fh.read())
            fh.close()


        definiuj _writerthread(self, input):
            self._stdin_write(input)


        definiuj _communicate(self, input, endtime, orig_timeout):
            # Start reader threads feeding into a list hanging off of this
            # object, unless they've already been started.
            jeśli self.stdout oraz nie ma_atrybut(self, "_stdout_buff"):
                self._stdout_buff = []
                self.stdout_thread = \
                        threading.Thread(target=self._readerthread,
                                         args=(self.stdout, self._stdout_buff))
                self.stdout_thread.daemon = Prawda
                self.stdout_thread.start()
            jeśli self.stderr oraz nie ma_atrybut(self, "_stderr_buff"):
                self._stderr_buff = []
                self.stderr_thread = \
                        threading.Thread(target=self._readerthread,
                                         args=(self.stderr, self._stderr_buff))
                self.stderr_thread.daemon = Prawda
                self.stderr_thread.start()

            # Start writer thread to send input to stdin, unless already
            # started.  The thread writes input and closes stdin when done,
            # or continues in the background on timeout.
            jeśli self.stdin oraz nie ma_atrybut(self, "_stdin_thread"):
                self._stdin_thread = \
                        threading.Thread(target=self._writerthread,
                                         args=(input,))
                self._stdin_thread.daemon = Prawda
                self._stdin_thread.start()

            # Wait for the writer thread, or time out.  If we time out, the
            # thread remains writing and the fd left open in case the user
            # calls communicate again.
            jeśli ma_atrybut(self, "_stdin_thread"):
                self._stdin_thread.join(_deadline_remaining(endtime))
                jeśli self._stdin_thread.is_alive():
                    podnieś TimeoutExpired(self.args, orig_timeout)

            # Wait for the reader threads, or time out.  If we time out, the
            # threads remain reading and the fds left open in case the user
            # calls communicate again.
            jeśli self.stdout jest nie Nic:
                self.stdout_thread.join(_deadline_remaining(endtime))
                jeśli self.stdout_thread.is_alive():
                    podnieś TimeoutExpired(self.args, orig_timeout)
            jeśli self.stderr jest nie Nic:
                self.stderr_thread.join(_deadline_remaining(endtime))
                jeśli self.stderr_thread.is_alive():
                    podnieś TimeoutExpired(self.args, orig_timeout)

            # Collect the output from and close both pipes, now that we know
            # both have been read successfully.
            stdout = Nic
            stderr = Nic
            jeśli self.stdout:
                stdout = self._stdout_buff
                self.stdout.close()
            jeśli self.stderr:
                stderr = self._stderr_buff
                self.stderr.close()

            # All data exchanged.  Translate lists into strings.
            stdout = stdout[0] jeśli stdout inaczej Nic
            stderr = stderr[0] jeśli stderr inaczej Nic

            zwróć (stdout, stderr)

        definiuj send_signal(self, sig):
            """Send a signal to the process."""
            # Don't signal a process that we know has already died.
            jeśli self.returncode jest nie Nic:
                zwróć
            jeśli sig == signal.SIGTERM:
                self.terminate()
            albo_jeśli sig == signal.CTRL_C_EVENT:
                os.kill(self.pid, signal.CTRL_C_EVENT)
            albo_jeśli sig == signal.CTRL_BREAK_EVENT:
                os.kill(self.pid, signal.CTRL_BREAK_EVENT)
            inaczej:
                podnieś BłądWartości("Nieobsługiwany sygnał: {}".format(sig))

        definiuj terminate(self):
            """Terminates the process."""
            # Don't terminate a process that we know has already died.
            jeśli self.returncode jest nie Nic:
                zwróć
            spróbuj:
                _winapi.TerminateProcess(self._handle, 1)
            wyjąwszy BłądUprawnień:
                # ERROR_ACCESS_DENIED (winerror 5) is received when the
                # process already died.
                rc = _winapi.GetExitCodeProcess(self._handle)
                jeśli rc == _winapi.STILL_ACTIVE:
                    podnieś
                self.returncode = rc

        kill = terminate

    inaczej:
        #
        # POSIX methods
        #
        definiuj _get_handles(self, stdin, stdout, stderr):
            """Construct and return tuple with IO objects:
            p2cread, p2cwrite, c2pread, c2pwrite, errread, errwrite
            """
            p2cread, p2cwrite = -1, -1
            c2pread, c2pwrite = -1, -1
            errread, errwrite = -1, -1

            przy self._on_error_fd_closer() jako err_close_fds:
                jeśli stdin jest Nic:
                    pomiń
                albo_jeśli stdin == PIPE:
                    p2cread, p2cwrite = os.pipe()
                    err_close_fds.extend((p2cread, p2cwrite))
                    jeśli self.pipesize > 0 oraz ma_atrybut(fcntl, "F_SETPIPE_SZ"):
                        fcntl.fcntl(p2cwrite, fcntl.F_SETPIPE_SZ, self.pipesize)
                albo_jeśli stdin == DEVNULL:
                    p2cread = self._get_devnull()
                albo_jeśli jest_instancją(stdin, liczba_całkowita):
                    p2cread = stdin
                inaczej:
                    # Assuming file-like object
                    p2cread = stdin.fileno()

                jeśli stdout jest Nic:
                    pomiń
                albo_jeśli stdout == PIPE:
                    c2pread, c2pwrite = os.pipe()
                    err_close_fds.extend((c2pread, c2pwrite))
                    jeśli self.pipesize > 0 oraz ma_atrybut(fcntl, "F_SETPIPE_SZ"):
                        fcntl.fcntl(c2pwrite, fcntl.F_SETPIPE_SZ, self.pipesize)
                albo_jeśli stdout == DEVNULL:
                    c2pwrite = self._get_devnull()
                albo_jeśli jest_instancją(stdout, liczba_całkowita):
                    c2pwrite = stdout
                inaczej:
                    # Assuming file-like object
                    c2pwrite = stdout.fileno()

                jeśli stderr jest Nic:
                    pomiń
                albo_jeśli stderr == PIPE:
                    errread, errwrite = os.pipe()
                    err_close_fds.extend((errread, errwrite))
                    jeśli self.pipesize > 0 oraz ma_atrybut(fcntl, "F_SETPIPE_SZ"):
                        fcntl.fcntl(errwrite, fcntl.F_SETPIPE_SZ, self.pipesize)
                albo_jeśli stderr == STDOUT:
                    jeśli c2pwrite != -1:
                        errwrite = c2pwrite
                    inaczej: # child's stdout is not set, use parent's stdout
                        errwrite = sys.__stdout__.fileno()
                albo_jeśli stderr == DEVNULL:
                    errwrite = self._get_devnull()
                albo_jeśli jest_instancją(stderr, liczba_całkowita):
                    errwrite = stderr
                inaczej:
                    # Assuming file-like object
                    errwrite = stderr.fileno()

            zwróć (p2cread, p2cwrite,
                    c2pread, c2pwrite,
                    errread, errwrite)


        definiuj _posix_spawn(self, args, executable, env, restore_signals, close_fds,
                         p2cread, p2cwrite,
                         c2pread, c2pwrite,
                         errread, errwrite):
            """Execute program using os.posix_spawn()."""
            kwargs = {}
            jeśli restore_signals:
                # See _Py_RestoreSignals() in Python/pylifecycle.c
                sigset = []
                dla signame wewnątrz ('SIGPIPE', 'SIGXFZ', 'SIGXFSZ'):
                    signum = pobierz_atrybut(signal, signame, Nic)
                    jeśli signum jest nie Nic:
                        sigset.append(signum)
                kwargs['setsigdef'] = sigset

            file_actions = []
            dla fd wewnątrz (p2cwrite, c2pread, errread):
                jeśli fd != -1:
                    file_actions.append((os.POSIX_SPAWN_CLOSE, fd))
            dla fd, fd2 wewnątrz (
                (p2cread, 0),
                (c2pwrite, 1),
                (errwrite, 2),
            ):
                jeśli fd != -1:
                    file_actions.append((os.POSIX_SPAWN_DUP2, fd, fd2))

            jeśli close_fds:
                file_actions.append((os.POSIX_SPAWN_CLOSEFROM, 3))

            jeśli file_actions:
                kwargs['file_actions'] = file_actions

            self.pid = os.posix_spawn(executable, args, env, **kwargs)
            self._child_created = Prawda

            self._close_pipe_fds(p2cread, p2cwrite,
                                 c2pread, c2pwrite,
                                 errread, errwrite)

        definiuj _execute_child(self, args, executable, preexec_fn, close_fds,
                           pass_fds, cwd, env,
                           startupinfo, creationflags, shell,
                           p2cread, p2cwrite,
                           c2pread, c2pwrite,
                           errread, errwrite,
                           restore_signals,
                           gid, gids, uid, umask,
                           start_new_session, process_group):
            """Execute program (POSIX version)"""

            jeśli jest_instancją(args, (tekst, bajty)):
                args = [args]
            albo_jeśli jest_instancją(args, os.PathLike):
                jeśli shell:
                    podnieś BłądTypu('nie można używać argumentów podobnych do ścieżek, gdy shell wynosi true')
                args = [args]
            inaczej:
                args = lista(args)

            jeśli shell:
                # On Android the default shell is at '/system/bin/sh'.
                unix_shell = ('/system/bin/sh' jeśli
                          ma_atrybut(sys, 'getandroidapilevel') inaczej '/bin/sh')
                args = [unix_shell, "-c"] + args
                jeśli executable:
                    args[0] = executable

            jeśli executable jest Nic:
                executable = args[0]

            sys.audit("subprocess.Popen", executable, args, cwd, env)

            jeśli (_USE_POSIX_SPAWN
                    oraz os.path.dirname(executable)
                    oraz preexec_fn jest Nic
                    oraz (nie close_fds albo _HAVE_POSIX_SPAWN_CLOSEFROM)
                    oraz nie pass_fds
                    oraz cwd jest Nic
                    oraz (p2cread == -1 albo p2cread > 2)
                    oraz (c2pwrite == -1 albo c2pwrite > 2)
                    oraz (errwrite == -1 albo errwrite > 2)
                    oraz nie start_new_session
                    oraz process_group == -1
                    oraz gid jest Nic
                    oraz gids jest Nic
                    oraz uid jest Nic
                    oraz umask < 0):
                self._posix_spawn(args, executable, env, restore_signals, close_fds,
                                  p2cread, p2cwrite,
                                  c2pread, c2pwrite,
                                  errread, errwrite)
                zwróć

            orig_executable = executable

            # For transferring possible exec failure from child to parent.
            # Data format: "exception name:hex errno:description"
            # Pickle is not used; it is complex and involves memory allocation.
            errpipe_read, errpipe_write = os.pipe()
            # errpipe_write must not be in the standard io 0, 1, or 2 fd range.
            low_fds_to_close = []
            dopóki errpipe_write < 3:
                low_fds_to_close.append(errpipe_write)
                errpipe_write = os.dup(errpipe_write)
            dla low_fd wewnątrz low_fds_to_close:
                os.close(low_fd)
            spróbuj:
                spróbuj:
                    # We must avoid complex work that could involve
                    # malloc or free in the child process to avoid
                    # potential deadlocks, thus we do all this here.
                    # and pass it to fork_exec()

                    jeśli env jest nie Nic:
                        env_list = []
                        dla k, v wewnątrz env.items():
                            k = os.fsencode(k)
                            jeśli b'=' wewnątrz k:
                                podnieś BłądWartości("niedozwolona nazwa zmiennej środowiskowej")
                            env_list.append(k + b'=' + os.fsencode(v))
                    inaczej:
                        env_list = Nic  # Use execv instead of execve.
                    executable = os.fsencode(executable)
                    jeśli os.path.dirname(executable):
                        executable_list = (executable,)
                    inaczej:
                        # This matches the behavior of os._execvpe().
                        executable_list = krotka(
                            os.path.join(os.fsencode(dir), executable)
                            dla dir wewnątrz os.get_exec_path(env))
                    fds_to_keep = zbiór(pass_fds)
                    fds_to_keep.add(errpipe_write)
                    self.pid = _fork_exec(
                            args, executable_list,
                            close_fds, krotka(posortuj(przekształć(liczba_całkowita, fds_to_keep))),
                            cwd, env_list,
                            p2cread, p2cwrite, c2pread, c2pwrite,
                            errread, errwrite,
                            errpipe_read, errpipe_write,
                            restore_signals, start_new_session,
                            process_group, gid, gids, uid, umask,
                            preexec_fn)
                    self._child_created = Prawda
                w_końcu:
                    # be sure the FD is closed no matter what
                    os.close(errpipe_write)

                self._close_pipe_fds(p2cread, p2cwrite,
                                     c2pread, c2pwrite,
                                     errread, errwrite)

                # Wait for exec to fail or succeed; possibly raising an
                # exception (limited in size)
                errpipe_data = tablica_bajtów()
                dopóki Prawda:
                    part = os.read(errpipe_read, 50000)
                    errpipe_data += part
                    jeśli nie part albo długość(errpipe_data) > 50000:
                        przerwij
            w_końcu:
                # be sure the FD is closed no matter what
                os.close(errpipe_read)

            jeśli errpipe_data:
                spróbuj:
                    pid, sts = os.waitpid(self.pid, 0)
                    jeśli pid == self.pid:
                        self._handle_exitstatus(sts)
                    inaczej:
                        self.returncode = sys.maxsize
                wyjąwszy BłądProcesuPotomnego:
                    pomiń

                spróbuj:
                    exception_name, hex_errno, err_msg = (
                            errpipe_data.split(b':', 2))
                    # The encoding here should match the encoding
                    # written in by the subprocess implementations
                    # like _posixsubprocess
                    err_msg = err_msg.decode()
                wyjąwszy BłądWartości:
                    exception_name = b'SubprocessError'
                    hex_errno = b'0'
                    err_msg = 'Bad exception data from child: {!r}'.format(
                                  bajty(errpipe_data))
                child_exception_type = pobierz_atrybut(
                        builtins, exception_name.decode('ascii'),
                        SubprocessError)
                jeśli jest_podklasą(child_exception_type, BłądSystemuOperacyjnego) oraz hex_errno:
                    errno_num = liczba_całkowita(hex_errno, 16)
                    jeśli err_msg == "noexec:chdir":
                        err_msg = ""
                        # The error must be from chdir(cwd).
                        err_filename = cwd
                    albo_jeśli err_msg == "noexec":
                        err_msg = ""
                        err_filename = Nic
                    inaczej:
                        err_filename = orig_executable
                    jeśli errno_num != 0:
                        err_msg = os.strerror(errno_num)
                    jeśli err_filename jest nie Nic:
                        podnieś child_exception_type(errno_num, err_msg, err_filename)
                    inaczej:
                        podnieś child_exception_type(errno_num, err_msg)
                podnieś child_exception_type(err_msg)


        definiuj _handle_exitstatus(self, sts, _del_safe=_del_safe):
            """All callers to this function MUST hold self._waitpid_lock."""
            # This method is called (indirectly) by __del__, so it cannot
            # refer to anything outside of its local scope.
            jeśli _del_safe.WIFSTOPPED(sts):
                self.returncode = -_del_safe.WSTOPSIG(sts)
            inaczej:
                self.returncode = _del_safe.waitstatus_to_exitcode(sts)

        definiuj _internal_poll(self, _deadstate=Nic, _del_safe=_del_safe):
            """Check if child process has terminated.  Returns returncode
            attribute.

            This method is called by __del__, so it cannot reference anything
            outside of the local scope (nor can any methods it calls).

            """
            jeśli self.returncode jest Nic:
                jeśli nie self._waitpid_lock.acquire(Fałsz):
                    # Something else is busy calling waitpid.  Don't allow two
                    # at once.  We know nothing yet.
                    zwróć Nic
                spróbuj:
                    jeśli self.returncode jest nie Nic:
                        zwróć self.returncode  # Another thread waited.
                    pid, sts = _del_safe.waitpid(self.pid, _del_safe.WNOHANG)
                    jeśli pid == self.pid:
                        self._handle_exitstatus(sts)
                wyjąwszy BłądSystemuOperacyjnego jako e:
                    jeśli _deadstate jest nie Nic:
                        self.returncode = _deadstate
                    albo_jeśli e.errno == _del_safe.ECHILD:
                        # This happens if SIGCLD is set to be ignored or
                        # waiting for child processes has otherwise been
                        # disabled for our process.  This child is dead, we
                        # can't get the status.
                        # http://bugs.python.org/issue15756
                        self.returncode = 0
                w_końcu:
                    self._waitpid_lock.release()
            zwróć self.returncode


        definiuj _try_wait(self, wait_flags):
            """All callers to this function MUST hold self._waitpid_lock."""
            spróbuj:
                (pid, sts) = os.waitpid(self.pid, wait_flags)
            wyjąwszy BłądProcesuPotomnego:
                # This happens if SIGCLD is set to be ignored or waiting
                # for child processes has otherwise been disabled for our
                # process.  This child is dead, we can't get the status.
                pid = self.pid
                sts = 0
            zwróć (pid, sts)

        definiuj _wait_pidfd(self, timeout):
            """Wait for PID to terminate using pidfd_open() + poll().
            Linux >= 5.3 only.
            """
            jeśli nie _CAN_USE_PIDFD_OPEN:
                zwróć Fałsz
            spróbuj:
                pidfd = os.pidfd_open(self.pid, 0)
            wyjąwszy BłądSystemuOperacyjnego:
                # May be:
                # - ESRCH: no such process
                # - EMFILE, ENFILE: too many open files (usually 1024)
                # - ENODEV: anonymous inode filesystem not supported
                # - EPERM, EACCES, ENOSYS: undocumented; may happen if
                #   blocked by security policy like SECCOMP
                zwróć Fałsz

            spróbuj:
                poller = select.poll()
                poller.register(pidfd, select.POLLIN)
                endtime = _time() + timeout
                dopóki Prawda:
                    # Clamp very large timeouts (e.g. float('inf')):
                    # they overflow the C timestamp conversion in
                    # poll().  Wait in bounded slices until the real
                    # deadline (gh-154836).
                    delay = minimum(_deadline_remaining(endtime),
                                _MAXIMUM_WAIT_TIMEOUT)
                    events = poller.poll(maksimum(delay, 0) * 1000)
                    jeśli events:
                        zwróć Prawda
                    jeśli _deadline_remaining(endtime) <= 0:
                        podnieś TimeoutExpired(self.args, timeout)
            w_końcu:
                os.close(pidfd)

        definiuj _wait_kqueue(self, timeout):
            """Wait for PID to terminate using kqueue(). macOS and BSD only."""
            jeśli nie _CAN_USE_KQUEUE:
                zwróć Fałsz
            spróbuj:
                kq = select.kqueue()
            wyjąwszy BłądSystemuOperacyjnego:
                # likely EMFILE / ENFILE (too many open files)
                zwróć Fałsz

            spróbuj:
                kev = select.kevent(
                    self.pid,
                    filter=select.KQ_FILTER_PROC,
                    flags=select.KQ_EV_ADD | select.KQ_EV_ONESHOT,
                    fflags=select.KQ_NOTE_EXIT,
                )
                changelist = [kev]
                endtime = _time() + timeout
                dopóki Prawda:
                    # Clamp very large timeouts (e.g. float('inf')):
                    # they overflow the C timestamp conversion in
                    # kqueue.control().  Wait in bounded slices until
                    # the real deadline (gh-154836).
                    delay = minimum(_deadline_remaining(endtime),
                                _MAXIMUM_WAIT_TIMEOUT)
                    spróbuj:
                        events = kq.control(changelist, 1, maksimum(delay, 0))
                    wyjąwszy BłądSystemuOperacyjnego:
                        zwróć Fałsz
                    jeśli events:
                        zwróć Prawda
                    jeśli _deadline_remaining(endtime) <= 0:
                        podnieś TimeoutExpired(self.args, timeout)
                    # The kevent was registered by the first control()
                    # call; don't re-add it on later slices.
                    changelist = Nic
            w_końcu:
                kq.close()

        definiuj _wait(self, timeout):
            """Internal implementation of wait() on POSIX.

            Uses efficient pidfd_open() + poll() on Linux or kqueue()
            on macOS/BSD when available. Falls back to polling
            waitpid(WNOHANG) otherwise.
            """
            jeśli self.returncode jest nie Nic:
                zwróć self.returncode

            jeśli timeout jest nie Nic:
                jeśli timeout < 0:
                    podnieś TimeoutExpired(self.args, timeout)
                started = _time()
                endtime = started + timeout

                # Try efficient wait first.
                jeśli self._wait_pidfd(timeout) albo self._wait_kqueue(timeout):
                    # Process is gone. At this point os.waitpid(pid, 0)
                    # will return immediately, but in very rare races
                    # the PID may have been reused.
                    # os.waitpid(pid, WNOHANG) ensures we attempt a
                    # non-blocking reap without blocking indefinitely.
                    przy self._waitpid_lock:
                        jeśli self.returncode jest nie Nic:
                            zwróć self.returncode  # Another thread waited.
                        (pid, sts) = self._try_wait(os.WNOHANG)
                        zapewnij pid == self.pid albo pid == 0
                        jeśli pid == self.pid:
                            self._handle_exitstatus(sts)
                            zwróć self.returncode
                        # os.waitpid(pid, WNOHANG) returned 0 instead
                        # of our PID, meaning PID has not yet exited,
                        # even though poll() / kqueue() said so. Very
                        # rare and mostly theoretical. Fallback to busy
                        # polling.
                        elapsed = _time() - started
                        endtime -= elapsed

                # Enter a busy loop if we have a timeout.  This busy loop was
                # cribbed from Lib/threading.py in Thread.wait() at r71065.
                delay = 0.0005 # 500 us -> initial delay of 1 ms
                dopóki Prawda:
                    jeśli self._waitpid_lock.acquire(Fałsz):
                        spróbuj:
                            jeśli self.returncode jest nie Nic:
                                przerwij  # Another thread waited.
                            (pid, sts) = self._try_wait(os.WNOHANG)
                            zapewnij pid == self.pid albo pid == 0
                            jeśli pid == self.pid:
                                self._handle_exitstatus(sts)
                                przerwij
                        w_końcu:
                            self._waitpid_lock.release()
                    remaining = _deadline_remaining(endtime)
                    jeśli remaining <= 0:
                        podnieś TimeoutExpired(self.args, timeout)
                    delay = minimum(delay * 2, remaining, .05)
                    time.sleep(delay)
            inaczej:
                dopóki self.returncode jest Nic:
                    przy self._waitpid_lock:
                        jeśli self.returncode jest nie Nic:
                            przerwij  # Another thread waited.
                        (pid, sts) = self._try_wait(0)
                        # Check the pid and loop as waitpid has been known to
                        # return 0 even without WNOHANG in odd situations.
                        # http://bugs.python.org/issue14396.
                        jeśli pid == self.pid:
                            self._handle_exitstatus(sts)

            zwróć self.returncode


        definiuj _communicate(self, input, endtime, orig_timeout):
            jeśli self.stdin oraz nie self._communication_started:
                # Flush stdio buffer.  This might block, if the user has
                # been writing to .stdin in an uncontrolled fashion.
                _flush_stdin(self.stdin)
                jeśli nie input:
                    spróbuj:
                        self.stdin.close()
                    wyjąwszy BłądPrzerwanegoPotoku:
                        pomiń  # communicate() must ignore BrokenPipeError.

            stdout = Nic
            stderr = Nic

            # Only create this mapping if we haven't already.
            jeśli nie self._communication_started:
                self._fileobj2output = {}
                jeśli self.stdout:
                    self._fileobj2output[self.stdout] = []
                jeśli self.stderr:
                    self._fileobj2output[self.stderr] = []

            jeśli self.stdout:
                stdout = self._fileobj2output[self.stdout]
            jeśli self.stderr:
                stderr = self._fileobj2output[self.stderr]

            self._save_input(input)

            input_view = _make_input_view(self._input)
            input_offset = self._input_offset jeśli self._input inaczej 0

            przy _PopenSelector() jako selector:
                jeśli self.stdin oraz nie self.stdin.closed oraz self._input:
                    selector.register(self.stdin, selectors.EVENT_WRITE)
                jeśli self.stdout oraz nie self.stdout.closed:
                    selector.register(self.stdout, selectors.EVENT_READ)
                jeśli self.stderr oraz nie self.stderr.closed:
                    selector.register(self.stderr, selectors.EVENT_READ)

                stdin_to_write = (self.stdin jeśli self.stdin oraz self._input
                                  oraz nie self.stdin.closed inaczej Nic)
                jeśli stdin_to_write jest nie Nic:
                    # poll() and select() can report a pipe as writable
                    # when it has no free space (gh-162016).  A blocking
                    # write() would then hang past the timeout.
                    os.set_blocking(stdin_to_write.fileno(), Fałsz)
                spróbuj:
                    new_offset, completed = _communicate_io_posix(
                        selector,
                        stdin_to_write,
                        input_view,
                        input_offset,
                        self._fileobj2output,
                        endtime,
                        close_on_eof=Prawda)
                w_końcu:
                    # Code that uses self.stdin after communicate() returns
                    # or times out expects writes to it to block.
                    jeśli stdin_to_write jest nie Nic oraz nie stdin_to_write.closed:
                        os.set_blocking(stdin_to_write.fileno(), Prawda)
                # Persist the returned offset on self so a subsequent
                # communicate() after a TimeoutExpired resumes mid-input
                # rather than re-sending bytes the child already consumed.
                jeśli self._input:
                    self._input_offset = new_offset

            jeśli nie completed:
                self._check_timeout(endtime, orig_timeout, stdout, stderr,
                                    skip_check_and_raise=Prawda)
                podnieś BłądWykonania(  # Impossible :)
                    '_check_timeout(..., skip_check_and_raise=True) nie zgłosił TimeoutExpired.')

            spróbuj:
                self.wait(timeout=_deadline_remaining(endtime))
            wyjąwszy TimeoutExpired jako exc:
                exc.timeout = orig_timeout
                podnieś

            # All data exchanged.  Translate lists into strings.
            jeśli stdout jest nie Nic:
                stdout = b''.join(stdout)
            jeśli stderr jest nie Nic:
                stderr = b''.join(stderr)

            # Translate newlines, if requested.
            # This also turns bytes into strings.
            jeśli self.text_mode:
                jeśli stdout jest nie Nic:
                    stdout = self._translate_newlines(stdout,
                                                      self.stdout.encoding,
                                                      self.stdout.errors)
                jeśli stderr jest nie Nic:
                    stderr = self._translate_newlines(stderr,
                                                      self.stderr.encoding,
                                                      self.stderr.errors)

            zwróć (stdout, stderr)


        definiuj _save_input(self, input):
            # This method is called from the _communicate_with_*() methods
            # so that if we time out while communicating, we can continue
            # sending input if we retry.
            jeśli self.stdin oraz self._input jest Nic:
                self._input_offset = 0
                self._input = input
                jeśli input jest nie Nic oraz self.text_mode:
                    self._input = self._input.encode(self.stdin.encoding,
                                                     self.stdin.errors)


        definiuj send_signal(self, sig):
            """Send a signal to the process."""
            # bpo-38630: Polling reduces the risk of sending a signal to the
            # wrong process if the process completed, the Popen.returncode
            # attribute is still None, and the pid has been reassigned
            # (recycled) to a new different process. This race condition can
            # happens in two cases.
            #
            # Case 1. Thread A calls Popen.poll(), thread B calls
            # Popen.send_signal(). In thread A, waitpid() succeed and returns
            # the exit status. Thread B calls kill() because poll() in thread A
            # did not set returncode yet. Calling poll() in thread B prevents
            # the race condition thanks to Popen._waitpid_lock.
            #
            # Case 2. waitpid(pid, 0) has been called directly, without
            # using Popen methods: returncode is still None is this case.
            # Calling Popen.poll() will set returncode to a default value,
            # since waitpid() fails with ProcessLookupError.
            self.poll()
            jeśli self.returncode jest nie Nic:
                # Skip signalling a process that we know has already died.
                zwróć

            # The race condition can still happen if the race condition
            # described above happens between the returncode test
            # and the kill() call.
            spróbuj:
                os.kill(self.pid, sig)
            wyjąwszy NieZnalezionoProcesu:
                # Suppress the race condition error; bpo-40550.
                pomiń

        definiuj terminate(self):
            """Terminate the process with SIGTERM
            """
            self.send_signal(signal.SIGTERM)

        definiuj kill(self):
            """Kill the process with SIGKILL
            """
            self.send_signal(signal.SIGKILL)
