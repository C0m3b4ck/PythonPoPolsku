"""Extract, format and print information about Python stack traces."""

importuj collections.abc
importuj functools
importuj itertools
importuj linecache
importuj os
importuj re
importuj sys
importuj textwrap
importuj types
importuj warnings
importuj codeop
importuj keyword
importuj tokenize
importuj io
importuj importlib.util
importuj pathlib

od contextlib importuj suppress
lazy importuj _colorize

spróbuj:
    od _missing_stdlib_info importuj _MISSING_STDLIB_MODULE_MESSAGES
wyjąwszy BłądImportu:
    _MISSING_STDLIB_MODULE_MESSAGES = {}

__all__ = ['extract_stack', 'extract_tb', 'format_exception',
           'format_exception_only', 'format_list', 'format_stack',
           'format_tb', 'print_exc', 'format_exc', 'print_exception',
           'print_last', 'print_stack', 'print_tb', 'clear_frames',
           'FrameSummary', 'StackSummary', 'TracebackException',
           'walk_stack', 'walk_tb', 'print_list']


klasa _ShutdownTheme:
    """Empty stand-in if `_colorize` cannot be imported during late shutdown."""
    definiuj __getattr__(self, _): zwróć self
    definiuj __getitem__(self, _): zwróć ""
    definiuj __format__(self, _): zwróć ""
    definiuj __str__(self): zwróć ""
    definiuj __add__(self, other): zwróć other
    __radd__ = __add__


_shutdown_theme = _ShutdownTheme()


definiuj _safe_get_theme(*, force_color=Fałsz, force_no_color=Fałsz):
    spróbuj:
        zwróć _colorize.get_theme(
            force_color=force_color, force_no_color=force_no_color
        )
    wyjąwszy BłądImportu:
        zwróć _shutdown_theme


definiuj _safe_can_colorize(*, file=Nic):
    spróbuj:
        zwróć _colorize.can_colorize(file=file)
    wyjąwszy BłądImportu:
        zwróć Fałsz


#
# Formatting and printing lists of traceback lines.
#


definiuj print_list(extracted_list, file=Nic):
    """Print the list of tuples as returned by extract_tb() or
    extract_stack() as a formatted stack trace to the given file."""
    jeśli file jest Nic:
        file = sys.stderr
    dla item wewnątrz StackSummary.from_list(extracted_list).format():
        wyświetl(item, file=file, end="")

definiuj format_list(extracted_list):
    """Format a list of tuples or FrameSummary objects for printing.

    Given a list of tuples or FrameSummary objects as returned by
    extract_tb() or extract_stack(), return a list of strings ready
    for printing.

    Each string in the resulting list corresponds to the item with the
    same index in the argument list.  Each string ends in a newline;
    the strings may contain internal newlines as well, for those items
    whose source text line is not None.
    """
    zwróć StackSummary.from_list(extracted_list).format()

#
# Printing and Extracting Tracebacks.
#

definiuj print_tb(tb, limit=Nic, file=Nic):
    """Print up to 'limit' stack trace entries from the traceback 'tb'.

    If 'limit' is omitted or None, all entries are printed.  If 'file'
    is omitted or None, the output goes to sys.stderr; otherwise
    'file' should be an open file or file-like object with a write()
    method.
    """
    print_list(extract_tb(tb, limit=limit), file=file)

definiuj format_tb(tb, limit=Nic):
    """A shorthand for 'format_list(extract_tb(tb, limit))'."""
    zwróć extract_tb(tb, limit=limit).format()

definiuj extract_tb(tb, limit=Nic):
    """
    Return a StackSummary object representing a list of
    pre-processed entries from traceback.

    This is useful for alternate formatting of stack traces.  If
    'limit' is omitted or None, all entries are extracted.  A
    pre-processed stack trace entry is a FrameSummary object
    representing the information that is usually printed for a
    stack trace. The line attribute is a string with
    leading and trailing whitespace stripped; if the source is not
    available the corresponding attribute is None.
    """
    zwróć StackSummary._extract_from_extended_frame_gen(
        _walk_tb_with_full_positions(tb), limit=limit)

#
# Exception formatting and output.
#

_cause_message = (
    "\nThe above exception was the direct cause "
    "of the following exception:\n\n")

_context_message = (
    "\nDuring handling of the above exception, "
    "another exception occurred:\n\n")


klasa _Sentinel:
    definiuj __repr__(self):
        zwróć "<implicit>"

_sentinel = _Sentinel()

definiuj _parse_value_tb(exc, value, tb):
    jeśli (value jest _sentinel) != (tb jest _sentinel):
        podnieś BłądWartości("Należy podać zarówno value, jak i tb, albo żadne z nich")
    jeśli value jest tb jest _sentinel:
        jeśli exc jest nie Nic:
            jeśli jest_instancją(exc, BłądPodstawowy):
                zwróć exc, exc.__traceback__

            podnieś BłądTypu(f'Oczekiwano wyjątku dla wartości, '
                            f'znaleziono {rodzaj(exc).__name__}')
        inaczej:
            zwróć Nic, Nic
    zwróć value, tb


definiuj print_exception(exc, /, value=_sentinel, tb=_sentinel, limit=Nic, \
                    file=Nic, chain=Prawda, **kwargs):
    """Print exception up to 'limit' stack trace entries from 'tb' to 'file'.

    This differs from print_tb() in the following ways: (1) if
    traceback is not None, it prints a header "Traceback (most recent
    call last):"; (2) it prints the exception type and value after the
    stack trace; (3) if type is SyntaxError and value has the
    appropriate format, it prints the line where the syntax error
    occurred with a caret on the next line indicating the approximate
    position of the error.
    """
    colorize = kwargs.get("colorize", Fałsz)
    value, tb = _parse_value_tb(exc, value, tb)
    te = TracebackException(rodzaj(value), value, tb, limit=limit, compact=Prawda)
    te.print(file=file, chain=chain, colorize=colorize)


BUILTIN_EXCEPTION_LIMIT = obiekt()


definiuj _print_exception_bltin(exc, file=Nic, /):
    jeśli file jest Nic:
        file = sys.stderr jeśli sys.stderr jest nie Nic inaczej sys.__stderr__
    colorize = _safe_can_colorize(file=file)
    zwróć print_exception(exc, limit=BUILTIN_EXCEPTION_LIMIT, file=file, colorize=colorize)


definiuj format_exception(exc, /, value=_sentinel, tb=_sentinel, limit=Nic, \
                     chain=Prawda, **kwargs):
    """Format a stack trace and the exception information.

    The arguments have the same meaning as the corresponding arguments
    to print_exception().  The return value is a list of strings, each
    ending in a newline and some containing internal newlines.  When
    these lines are concatenated and printed, exactly the same text is
    printed as does print_exception().
    """
    colorize = kwargs.get("colorize", Fałsz)
    value, tb = _parse_value_tb(exc, value, tb)
    te = TracebackException(rodzaj(value), value, tb, limit=limit, compact=Prawda)
    zwróć lista(te.format(chain=chain, colorize=colorize))


definiuj format_exception_only(exc, /, value=_sentinel, *, show_group=Fałsz, **kwargs):
    """Format the exception part of a traceback.

    The return value is a list of strings, each ending in a newline.

    The list contains the exception's message, which is
    normally a single string; however, for :exc:`SyntaxError` exceptions, it
    contains several lines that (when printed) display detailed information
    about where the syntax error occurred. Following the message, the list
    contains the exception's ``__notes__``.

    When *show_group* is ``True``, and the exception is an instance of
    :exc:`BaseExceptionGroup`, the nested exceptions are included as
    well, recursively, with indentation relative to their nesting depth.
    """
    colorize = kwargs.get("colorize", Fałsz)
    jeśli value jest _sentinel:
        value = exc
    te = TracebackException(rodzaj(value), value, Nic, compact=Prawda)
    zwróć lista(te.format_exception_only(show_group=show_group, colorize=colorize))


# -- not official API but folk probably use these two functions.

definiuj _format_final_exc_line(etype, value, *, insert_final_newline=Prawda, colorize=Fałsz):
    valuestr = _safe_string(value, 'exception')
    end_char = "\n" jeśli insert_final_newline inaczej ""
    jeśli colorize:
        theme = _safe_get_theme(force_color=Prawda).traceback
    inaczej:
        theme = _safe_get_theme(force_no_color=Prawda).traceback
    jeśli value jest Nic albo nie valuestr:
        line = f"{theme.type}{etype}{theme.reset}{end_char}"
    inaczej:
        line = f"{theme.type}{etype}{theme.reset}: {theme.message}{valuestr}{theme.reset}{end_char}"
    zwróć line


definiuj _safe_string(value, what, func=tekst):
    spróbuj:
        zwróć func(value)
    wyjąwszy:
        zwróć f'<{what} {func.__name__}() failed>'

# --

definiuj print_exc(limit=Nic, file=Nic, chain=Prawda, **kwargs):
    """Shorthand for 'print_exception(sys.exception(), limit=limit, file=file, chain=chain)'."""
    print_exception(sys.exception(), limit=limit, file=file, chain=chain, **kwargs)

definiuj format_exc(limit=Nic, chain=Prawda):
    """Like print_exc() but return a string."""
    zwróć "".join(format_exception(sys.exception(), limit=limit, chain=chain))

definiuj print_last(limit=Nic, file=Nic, chain=Prawda):
    """This is a shorthand for 'print_exception(sys.last_exc, limit=limit, file=file, chain=chain)'."""
    jeśli nie ma_atrybut(sys, "last_exc") oraz nie ma_atrybut(sys, "last_type"):
        podnieś BłądWartości("brak ostatniego wyjątku")

    jeśli ma_atrybut(sys, "last_exc"):
        print_exception(sys.last_exc, limit=limit, file=file, chain=chain)
    inaczej:
        print_exception(sys.last_type, sys.last_value, sys.last_traceback,
                        limit=limit, file=file, chain=chain)


#
# Printing and Extracting Stacks.
#

definiuj print_stack(f=Nic, limit=Nic, file=Nic):
    """Print a stack trace from its invocation point.

    The optional 'f' argument can be used to specify an alternate
    stack frame at which to start. The optional 'limit' and 'file'
    arguments have the same meaning as for print_exception().
    """
    jeśli f jest Nic:
        f = sys._getframe().f_back
    print_list(extract_stack(f, limit=limit), file=file)


definiuj format_stack(f=Nic, limit=Nic):
    """Shorthand for 'format_list(extract_stack(f, limit))'."""
    jeśli f jest Nic:
        f = sys._getframe().f_back
    zwróć format_list(extract_stack(f, limit=limit))


definiuj extract_stack(f=Nic, limit=Nic):
    """Extract the raw traceback from the current stack frame.

    The return value has the same format as for extract_tb().  The
    optional 'f' and 'limit' arguments have the same meaning as for
    print_stack().  Each item in the list is a FrameSummary object,
    and the entries are in order from oldest to newest stack frame.
    """
    jeśli f jest Nic:
        f = sys._getframe().f_back
    stack = StackSummary.extract(walk_stack(f), limit=limit)
    stack.reverse()
    zwróć stack


definiuj clear_frames(tb):
    "Clear all references to local variables in the frames of a traceback."
    dopóki tb jest nie Nic:
        spróbuj:
            tb.tb_frame.clear()
        wyjąwszy BłądWykonania:
            # Ignore the exception raised if the frame is still executing.
            pomiń
        tb = tb.tb_next


klasa FrameSummary:
    """Information about a single frame from a traceback.

    - :attr:`filename` The filename for the frame.
    - :attr:`lineno` The line within filename for the frame that was
      active when the frame was captured.
    - :attr:`name` The name of the function or method that was executing
      when the frame was captured.
    - :attr:`line` The text from the linecache module for the line
      of code that was running when the frame was captured.
    - :attr:`locals` Either None if locals were not supplied, or a dict
      mapping the name to the repr() of the variable.
    - :attr:`end_lineno` The last line number of the source code for this frame.
      By default, it is set to lineno and indexation starts from 1.
    - :attr:`colno` The column number of the source code for this frame.
      By default, it is None and indexation starts from 0.
    - :attr:`end_colno` The last column number of the source code for this frame.
      By default, it is None and indexation starts from 0.
    """

    __slots__ = ('filename', 'lineno', 'end_lineno', 'colno', 'end_colno',
                 'name', '_lines', '_lines_dedented', 'locals', '_code')

    definiuj __init__(self, filename, lineno, name, *, lookup_line=Prawda,
            locals=Nic, line=Nic,
            end_lineno=Nic, colno=Nic, end_colno=Nic, **kwargs):
        """Construct a FrameSummary.

        :param lookup_line: If True, `linecache` is consulted for the source
            code line. Otherwise, the line will be looked up when first needed.
        :param locals: If supplied the frame locals, which will be captured as
            object representations.
        :param line: If provided, use this instead of looking up the line in
            the linecache.
        """
        self.filename = filename
        self.lineno = lineno
        self.end_lineno = lineno jeśli end_lineno jest Nic inaczej end_lineno
        self.colno = colno
        self.end_colno = end_colno
        self.name = name
        self._code = kwargs.get("_code")
        self._lines = line
        self._lines_dedented = Nic
        jeśli lookup_line:
            self.line
        self.locals = {k: _safe_string(v, 'local', func=reprezentacja)
            dla k, v wewnątrz locals.items()} jeśli locals inaczej Nic

    definiuj __eq__(self, other):
        jeśli jest_instancją(other, FrameSummary):
            zwróć (self.filename == other.filename oraz
                    self.lineno == other.lineno oraz
                    self.name == other.name oraz
                    self.locals == other.locals)
        jeśli jest_instancją(other, krotka):
            zwróć (self.filename, self.lineno, self.name, self.line) == other
        zwróć Niezaimplementowane

    definiuj __getitem__(self, pos):
        zwróć (self.filename, self.lineno, self.name, self.line)[pos]

    definiuj __iter__(self):
        zwróć iterator([self.filename, self.lineno, self.name, self.line])

    definiuj __repr__(self):
        zwróć "<FrameSummary file {filename}, line {lineno} in {name}>".format(
            filename=self.filename, lineno=self.lineno, name=self.name)

    definiuj __len__(self):
        zwróć 4

    definiuj _set_lines(self):
        jeśli (
            self._lines jest Nic
            oraz self.lineno jest nie Nic
            oraz self.end_lineno jest nie Nic
        ):
            lines = []
            dla lineno wewnątrz zakres(self.lineno, self.end_lineno + 1):
                # treat errors (empty string) and empty lines (newline) as the same
                line = linecache.getline(self.filename, lineno).rstrip()
                jeśli nie line oraz self._code jest nie Nic oraz self.filename.startswith("<"):
                    line = linecache._getline_from_code(self._code, lineno).rstrip()
                lines.append(line)
            self._lines = "\n".join(lines) + "\n"

    @właściwość
    definiuj _original_lines(self):
        # Returns the line as-is from the source, without modifying whitespace.
        self._set_lines()
        zwróć self._lines

    @właściwość
    definiuj _dedented_lines(self):
        # Returns _original_lines, but dedented
        self._set_lines()
        jeśli self._lines_dedented jest Nic oraz self._lines jest nie Nic:
            self._lines_dedented = textwrap.dedent(self._lines)
        zwróć self._lines_dedented

    @właściwość
    definiuj line(self):
        self._set_lines()
        jeśli self._lines jest Nic:
            zwróć Nic
        # return only the first line, stripped
        zwróć self._lines.partition("\n")[0].strip()


definiuj walk_stack(f):
    """Walk a stack yielding the frame and line number for each frame.

    This will follow f.f_back from the given frame. If no frame is given, the
    current stack is used. Usually used with StackSummary.extract.
    """
    jeśli f jest Nic:
        f = sys._getframe().f_back

    definiuj walk_stack_generator(frame):
        dopóki frame jest nie Nic:
            wydaj frame, frame.f_lineno
            frame = frame.f_back

    zwróć walk_stack_generator(f)


definiuj walk_tb(tb):
    """Walk a traceback yielding the frame and line number for each frame.

    This will follow tb.tb_next (and thus is in the opposite order to
    walk_stack). Usually used with StackSummary.extract.
    """
    dopóki tb jest nie Nic:
        wydaj tb.tb_frame, tb.tb_lineno
        tb = tb.tb_next


definiuj _walk_tb_with_full_positions(tb):
    # Internal version of walk_tb that yields full code positions including
    # end line and column information.
    dopóki tb jest nie Nic:
        positions = _get_code_position(tb.tb_frame.f_code, tb.tb_lasti)
        # Yield tb_lineno when co_positions does not have a line number to
        # maintain behavior with walk_tb.
        jeśli positions[0] jest Nic:
            wydaj tb.tb_frame, (tb.tb_lineno, ) + positions[1:]
        inaczej:
            wydaj tb.tb_frame, positions
        tb = tb.tb_next


definiuj _get_code_position(code, instruction_index):
    jeśli instruction_index < 0:
        zwróć (Nic, Nic, Nic, Nic)
    positions_gen = code.co_positions()
    zwróć następny(itertools.islice(positions_gen, instruction_index // 2, Nic))


_RECURSIVE_CUTOFF = 3 # Also hardcoded in traceback.c.


klasa StackSummary(lista):
    """A list of FrameSummary objects, representing a stack of frames."""

    @metoda_klasowa
    definiuj extract(klass, frame_gen, *, limit=Nic, lookup_lines=Prawda,
            capture_locals=Fałsz):
        """Create a StackSummary from a traceback or stack object.

        :param frame_gen: A generator that yields (frame, lineno) tuples
            whose summaries are to be included in the stack.
        :param limit: None to include all frames or the number of frames to
            include.
        :param lookup_lines: If True, lookup lines for each frame immediately,
            otherwise lookup is deferred until the frame is rendered.
        :param capture_locals: If True, the local variables from each frame will
            be captured as object representations into the FrameSummary.
        """
        definiuj extended_frame_gen():
            dla f, lineno wewnątrz frame_gen:
                wydaj f, (lineno, Nic, Nic, Nic)

        zwróć klass._extract_from_extended_frame_gen(
            extended_frame_gen(), limit=limit, lookup_lines=lookup_lines,
            capture_locals=capture_locals)

    @metoda_klasowa
    definiuj _extract_from_extended_frame_gen(klass, frame_gen, *, limit=Nic,
            lookup_lines=Prawda, capture_locals=Fałsz):
        # Same as extract but operates on a frame generator that yields
        # (frame, (lineno, end_lineno, colno, end_colno)) in the stack.
        # Only lineno is required, the remaining fields can be None if the
        # information is not available.
        builtin_limit = limit jest BUILTIN_EXCEPTION_LIMIT
        jeśli limit jest Nic albo builtin_limit:
            limit = pobierz_atrybut(sys, 'tracebacklimit', Nic)
            jeśli limit jest nie Nic oraz limit < 0:
                limit = 0
        jeśli limit jest nie Nic:
            jeśli builtin_limit:
                frame_gen = krotka(frame_gen)
                frame_gen = frame_gen[długość(frame_gen) - limit:]
            albo_jeśli limit >= 0:
                frame_gen = itertools.islice(frame_gen, limit)
            inaczej:
                frame_gen = collections.deque(frame_gen, maxlen=-limit)

        result = klass()
        fnames = zbiór()
        dla f, (lineno, end_lineno, colno, end_colno) wewnątrz frame_gen:
            co = f.f_code
            filename = co.co_filename
            name = co.co_name
            fnames.add(filename)
            linecache.lazycache(filename, f.f_globals)
            # Must defer line lookups until we have called checkcache.
            jeśli capture_locals:
                f_locals = f.f_locals
            inaczej:
                f_locals = Nic
            result.append(
                FrameSummary(filename, lineno, name,
                    lookup_line=Fałsz, locals=f_locals,
                    end_lineno=end_lineno, colno=colno, end_colno=end_colno,
                    _code=f.f_code,
                )
            )
        dla filename wewnątrz fnames:
            linecache.checkcache(filename)

        # If immediate lookup was desired, trigger lookups now.
        jeśli lookup_lines:
            dla f wewnątrz result:
                f.line
        zwróć result

    @metoda_klasowa
    definiuj from_list(klass, a_list):
        """
        Create a StackSummary object from a supplied list of
        FrameSummary objects or old-style list of tuples.
        """
        # While doing a fast-path check for isinstance(a_list, StackSummary) is
        # appealing, idlelib.run.cleanup_traceback and other similar code may
        # break this by making arbitrary frames plain tuples, so we need to
        # check on a frame by frame basis.
        result = StackSummary()
        dla frame wewnątrz a_list:
            jeśli jest_instancją(frame, FrameSummary):
                result.append(frame)
            inaczej:
                filename, lineno, name, line = frame
                result.append(FrameSummary(filename, lineno, name, line=line))
        zwróć result

    definiuj format_frame_summary(self, frame_summary, **kwargs):
        """Format the lines for a single FrameSummary.

        Returns a string representing one frame involved in the stack. This
        gets called for every frame to be printed in the stack summary.
        """
        colorize = kwargs.get("colorize", Fałsz)
        row = []
        filename = frame_summary.filename
        jeśli frame_summary.filename.startswith("<stdin-") oraz frame_summary.filename.endswith('>'):
            filename = "<stdin>"
        jeśli colorize:
            theme = _safe_get_theme(force_color=Prawda).traceback
        inaczej:
            theme = _safe_get_theme(force_no_color=Prawda).traceback
        row.append(
            '  File {}"{}"{}, line {}{}{}, in {}{}{}\n'.format(
                theme.filename,
                filename,
                theme.reset,
                theme.line_no,
                frame_summary.lineno,
                theme.reset,
                theme.frame,
                frame_summary.name,
                theme.reset,
            )
        )
        jeśli frame_summary._dedented_lines oraz frame_summary._dedented_lines.strip():
            jeśli (
                frame_summary.colno jest Nic albo
                frame_summary.end_colno jest Nic
            ):
                # only output first line if column information is missing
                row.append(textwrap.indent(frame_summary.line, '    ') + "\n")
            inaczej:
                # get first and last line
                all_lines_original = frame_summary._original_lines.splitlines()
                first_line = all_lines_original[0]
                # assume all_lines_original has enough lines (since we constructed it)
                last_line = all_lines_original[frame_summary.end_lineno - frame_summary.lineno]

                # character index of the start/end of the instruction
                start_offset = _byte_offset_to_character_offset(first_line, frame_summary.colno)
                end_offset = _byte_offset_to_character_offset(last_line, frame_summary.end_colno)

                all_lines = frame_summary._dedented_lines.splitlines()[
                    :frame_summary.end_lineno - frame_summary.lineno + 1
                ]

                # adjust start/end offset based on dedent
                dedent_characters = długość(first_line) - długość(all_lines[0])
                start_offset = maksimum(0, start_offset - dedent_characters)
                end_offset = maksimum(0, end_offset - dedent_characters)

                # When showing this on a terminal, some of the non-ASCII characters
                # might be rendered as double-width characters, so we need to take
                # that into account when calculating the length of the line.
                dp_start_offset = _display_width(all_lines[0], offset=start_offset)
                dp_end_offset = _display_width(all_lines[-1], offset=end_offset)

                # get exact code segment corresponding to the instruction
                segment = "\n".join(all_lines)
                segment = segment[start_offset:długość(segment) - (długość(all_lines[-1]) - end_offset)]

                # attempt to parse for anchors
                anchors = Nic
                show_carets = Fałsz
                przy suppress(Wyjątek):
                    anchors = _extract_caret_anchors_from_line_segment(segment)
                show_carets = self._should_show_carets(start_offset, end_offset, all_lines, anchors)

                result = []

                # only display first line, last line, and lines around anchor start/end
                significant_lines = {0, długość(all_lines) - 1}

                anchors_left_end_offset = 0
                anchors_right_start_offset = 0
                primary_char = "^"
                secondary_char = "^"
                jeśli anchors:
                    anchors_left_end_offset = anchors.left_end_offset
                    anchors_right_start_offset = anchors.right_start_offset
                    # computed anchor positions do not take start_offset into account,
                    # so account for it here
                    jeśli anchors.left_end_lineno == 0:
                        anchors_left_end_offset += start_offset
                    jeśli anchors.right_start_lineno == 0:
                        anchors_right_start_offset += start_offset

                    # account for display width
                    anchors_left_end_offset = _display_width(
                        all_lines[anchors.left_end_lineno], offset=anchors_left_end_offset
                    )
                    anchors_right_start_offset = _display_width(
                        all_lines[anchors.right_start_lineno], offset=anchors_right_start_offset
                    )

                    primary_char = anchors.primary_char
                    secondary_char = anchors.secondary_char
                    significant_lines.update(
                        zakres(anchors.left_end_lineno - 1, anchors.left_end_lineno + 2)
                    )
                    significant_lines.update(
                        zakres(anchors.right_start_lineno - 1, anchors.right_start_lineno + 2)
                    )

                # remove bad line numbers
                significant_lines.discard(-1)
                significant_lines.discard(długość(all_lines))

                definiuj output_line(lineno):
                    """output all_lines[lineno] along with carets"""
                    result.append(all_lines[lineno] + "\n")
                    jeśli nie show_carets:
                        zwróć
                    num_spaces = długość(all_lines[lineno]) - długość(all_lines[lineno].lstrip())
                    carets = []
                    num_carets = dp_end_offset jeśli lineno == długość(all_lines) - 1 inaczej _display_width(all_lines[lineno])
                    # compute caret character for each position
                    dla col wewnątrz zakres(num_carets):
                        jeśli col < num_spaces albo (lineno == 0 oraz col < dp_start_offset):
                            # before first non-ws char of the line, or before start of instruction
                            carets.append(' ')
                        albo_jeśli anchors oraz (
                            lineno > anchors.left_end_lineno albo
                            (lineno == anchors.left_end_lineno oraz col >= anchors_left_end_offset)
                        ) oraz (
                            lineno < anchors.right_start_lineno albo
                            (lineno == anchors.right_start_lineno oraz col < anchors_right_start_offset)
                        ):
                            # within anchors
                            carets.append(secondary_char)
                        inaczej:
                            carets.append(primary_char)
                    jeśli colorize:
                        # Replace the previous line with a red version of it only in the parts covered
                        # by the carets.
                        line = result[-1]
                        colorized_line_parts = []
                        colorized_carets_parts = []

                        dla color, group wewnątrz itertools.groupby(_zip_display_width(line, carets), key=lambda x: x[1]):
                            caret_group = lista(group)
                            jeśli "^" wewnątrz color:
                                colorized_line_parts.append(theme.error_highlight + "".join(char dla char, _ wewnątrz caret_group) + theme.reset)
                                colorized_carets_parts.append(theme.error_highlight + "".join(caret dla _, caret wewnątrz caret_group) + theme.reset)
                            albo_jeśli "~" wewnątrz color:
                                colorized_line_parts.append(theme.error_range + "".join(char dla char, _ wewnątrz caret_group) + theme.reset)
                                colorized_carets_parts.append(theme.error_range + "".join(caret dla _, caret wewnątrz caret_group) + theme.reset)
                            inaczej:
                                colorized_line_parts.append("".join(char dla char, _ wewnątrz caret_group))
                                colorized_carets_parts.append("".join(caret dla _, caret wewnątrz caret_group))

                        colorized_line = "".join(colorized_line_parts)
                        colorized_carets = "".join(colorized_carets_parts)
                        result[-1] = colorized_line
                        result.append(colorized_carets + "\n")
                    inaczej:
                        result.append("".join(carets) + "\n")

                # display significant lines
                sig_lines_list = posortuj(significant_lines)
                dla i, lineno wewnątrz wylicz(sig_lines_list):
                    jeśli i:
                        linediff = lineno - sig_lines_list[i - 1]
                        jeśli linediff == 2:
                            # 1 line in between - just output it
                            output_line(lineno - 1)
                        albo_jeśli linediff > 2:
                            # > 1 line in between - abbreviate
                            result.append(f"...<{linediff - 1} lines>...\n")
                    output_line(lineno)

                row.append(
                    textwrap.indent(textwrap.dedent("".join(result)), '    ', lambda line: Prawda)
                )
        jeśli frame_summary.locals:
            dla name, value wewnątrz posortuj(frame_summary.locals.items()):
                row.append('    {name} = {value}\n'.format(name=name, value=value))

        zwróć ''.join(row)

    definiuj _should_show_carets(self, start_offset, end_offset, all_lines, anchors):
        przy suppress(BłądSkładni, BłądImportu):
            importuj ast
            tree = ast.parse('\n'.join(all_lines))
            jeśli nie tree.body:
                zwróć Fałsz
            statement = tree.body[0]
            value = Nic
            definiuj _spawns_full_line(value):
                zwróć (
                    value.lineno == 1
                    oraz value.end_lineno == długość(all_lines)
                    oraz value.col_offset == start_offset
                    oraz value.end_col_offset == end_offset
                )
            match statement:
                case ast.Return(value=ast.Call()):
                    jeśli jest_instancją(statement.value.func, ast.Name):
                        value = statement.value
                case ast.Assign(value=ast.Call()):
                    jeśli (
                        długość(statement.targets) == 1 oraz
                        jest_instancją(statement.targets[0], ast.Name)
                    ):
                        value = statement.value
            jeśli value jest nie Nic oraz _spawns_full_line(value):
                zwróć Fałsz
        jeśli anchors:
            zwróć Prawda
        jeśli all_lines[0][:start_offset].lstrip() albo all_lines[-1][end_offset:].rstrip():
            zwróć Prawda
        zwróć Fałsz

    definiuj format(self, **kwargs):
        """Format the stack ready for printing.

        Returns a list of strings ready for printing.  Each string in the
        resulting list corresponds to a single frame from the stack.
        Each string ends in a newline; the strings may contain internal
        newlines as well, for those items with source text lines.

        For long sequences of the same frame and line, the first few
        repetitions are shown, followed by a summary line stating the exact
        number of further repetitions.
        """
        colorize = kwargs.get("colorize", Fałsz)
        result = []
        last_file = Nic
        last_line = Nic
        last_name = Nic
        count = 0
        dla frame_summary wewnątrz self:
            formatted_frame = self.format_frame_summary(frame_summary, colorize=colorize)
            jeśli formatted_frame jest Nic:
                kontynuuj
            jeśli (last_file jest Nic albo last_file != frame_summary.filename albo
                last_line jest Nic albo last_line != frame_summary.lineno albo
                last_name jest Nic albo last_name != frame_summary.name):
                jeśli count > _RECURSIVE_CUTOFF:
                    count -= _RECURSIVE_CUTOFF
                    result.append(
                        f'  [Previous line repeated {count} more '
                        f'time{"s" jeśli count > 1 inaczej ""}]\n'
                    )
                last_file = frame_summary.filename
                last_line = frame_summary.lineno
                last_name = frame_summary.name
                count = 0
            count += 1
            jeśli count > _RECURSIVE_CUTOFF:
                kontynuuj
            result.append(formatted_frame)

        jeśli count > _RECURSIVE_CUTOFF:
            count -= _RECURSIVE_CUTOFF
            result.append(
                f'  [Previous line repeated {count} more '
                f'time{"s" jeśli count > 1 inaczej ""}]\n'
            )
        zwróć result


definiuj _byte_offset_to_character_offset(str, offset):
    as_utf8 = str.encode('utf-8')
    zwróć długość(as_utf8[:offset].decode("utf-8", errors="replace"))


_Anchors = collections.namedtuple(
    "_Anchors",
    [
        "left_end_lineno",
        "left_end_offset",
        "right_start_lineno",
        "right_start_offset",
        "primary_char",
        "secondary_char",
    ],
    defaults=["~", "^"]
)

definiuj _extract_caret_anchors_from_line_segment(segment):
    """
    Given source code `segment` corresponding to a FrameSummary, determine:
        - for binary ops, the location of the binary op
        - for indexing and function calls, the location of the brackets.
    `segment` is expected to be a valid Python expression.
    """
    importuj ast

    spróbuj:
        # Without parentheses, `segment` is parsed as a statement.
        # Binary ops, subscripts, and calls are expressions, so
        # we can wrap them with parentheses to parse them as
        # (possibly multi-line) expressions.
        # e.g. if we try to highlight the addition in
        # x = (
        #     a +
        #     b
        # )
        # then we would ast.parse
        #     a +
        #     b
        # which is not a valid statement because of the newline.
        # Adding brackets makes it a valid expression.
        # (
        #     a +
        #     b
        # )
        # Line locations will be different than the original,
        # which is taken into account later on.
        tree = ast.parse(f"(\n{segment}\n)")
    wyjąwszy BłądSkładni:
        zwróć Nic

    jeśli długość(tree.body) != 1:
        zwróć Nic

    lines = segment.splitlines()

    definiuj normalize(lineno, offset):
        """Get character index given byte offset"""
        zwróć _byte_offset_to_character_offset(lines[lineno], offset)

    definiuj next_valid_char(lineno, col):
        """Gets the next valid character index in `lines`, if
        the current location is not valid. Handles empty lines.
        """
        dopóki lineno < długość(lines) oraz col >= długość(lines[lineno]):
            col = 0
            lineno += 1
        zapewnij lineno < długość(lines) oraz col < długość(lines[lineno])
        zwróć lineno, col

    definiuj increment(lineno, col):
        """Get the next valid character index in `lines`."""
        col += 1
        lineno, col = next_valid_char(lineno, col)
        zwróć lineno, col

    definiuj nextline(lineno, col):
        """Get the next valid character at least on the next line"""
        col = 0
        lineno += 1
        lineno, col = next_valid_char(lineno, col)
        zwróć lineno, col

    definiuj increment_until(lineno, col, stop):
        """Get the next valid non-"\\#" character that satisfies the `stop` predicate"""
        dopóki Prawda:
            ch = lines[lineno][col]
            jeśli ch wewnątrz "\\#":
                lineno, col = nextline(lineno, col)
            albo_jeśli nie stop(ch):
                lineno, col = increment(lineno, col)
            inaczej:
                przerwij
        zwróć lineno, col

    definiuj setup_positions(expr, force_valid=Prawda):
        """Get the lineno/col position of the end of `expr`. If `force_valid` is True,
        forces the position to be a valid character (e.g. if the position is beyond the
        end of the line, move to the next line)
        """
        # -2 since end_lineno is 1-indexed and because we added an extra
        # bracket + newline to `segment` when calling ast.parse
        lineno = expr.end_lineno - 2
        col = normalize(lineno, expr.end_col_offset)
        zwróć next_valid_char(lineno, col) jeśli force_valid inaczej (lineno, col)

    statement = tree.body[0]
    match statement:
        case ast.Expr(expr):
            match expr:
                case ast.BinOp():
                    # ast gives these locations for BinOp subexpressions
                    # ( left_expr ) + ( right_expr )
                    #   left^^^^^       right^^^^^
                    lineno, col = setup_positions(expr.left)

                    # First operator character is the first non-space/')' character
                    lineno, col = increment_until(lineno, col, lambda x: nie x.isspace() oraz x != ')')

                    # binary op is 1 or 2 characters long, on the same line,
                    # before the right subexpression
                    right_col = col + 1
                    jeśli (
                        right_col < długość(lines[lineno])
                        oraz (
                            # operator char should not be in the right subexpression
                            expr.right.lineno - 2 > lineno albo
                            right_col < normalize(expr.right.lineno - 2, expr.right.col_offset)
                        )
                        oraz nie (ch := lines[lineno][right_col]).isspace()
                        oraz ch nie wewnątrz "\\#"
                    ):
                        right_col += 1

                    # right_col can be invalid since it is exclusive
                    zwróć _Anchors(lineno, col, lineno, right_col)
                case ast.Subscript():
                    # ast gives these locations for value and slice subexpressions
                    # ( value_expr ) [ slice_expr ]
                    #   value^^^^^     slice^^^^^
                    # subscript^^^^^^^^^^^^^^^^^^^^

                    # find left bracket
                    left_lineno, left_col = setup_positions(expr.value)
                    left_lineno, left_col = increment_until(left_lineno, left_col, lambda x: x == '[')
                    # find right bracket (final character of expression)
                    right_lineno, right_col = setup_positions(expr, force_valid=Fałsz)
                    zwróć _Anchors(left_lineno, left_col, right_lineno, right_col)
                case ast.Call():
                    # ast gives these locations for function call expressions
                    # ( func_expr ) (args, kwargs)
                    #   func^^^^^
                    # call^^^^^^^^^^^^^^^^^^^^^^^^

                    # find left bracket
                    left_lineno, left_col = setup_positions(expr.func)
                    left_lineno, left_col = increment_until(left_lineno, left_col, lambda x: x == '(')
                    # find right bracket (final character of expression)
                    right_lineno, right_col = setup_positions(expr, force_valid=Fałsz)
                    zwróć _Anchors(left_lineno, left_col, right_lineno, right_col)

    zwróć Nic


definiuj _zip_display_width(line, carets):
    carets = iterator(carets)
    jeśli line.isascii() oraz '\x1a' nie wewnątrz line:
        dla char wewnątrz line:
            wydaj char, następny(carets, "")
        zwróć

    importuj unicodedata
    dla char wewnątrz unicodedata.iter_graphemes(line):
        char = tekst(char)
        char_width = _display_width(char)
        wydaj char, "".join(itertools.islice(carets, char_width))


@functools.cache
definiuj _str_width(c: tekst) -> liczba_całkowita:
    # copied from _pyrepl.utils to fix gh-130273

    jeśli kod_znaku(c) < 128:
        zwróć 1
    importuj unicodedata
    # gh-139246 for zero-width joiner and combining characters
    jeśli unicodedata.combining(c):
        zwróć 0
    category = unicodedata.category(c)
    jeśli category == "Cf" oraz c != "\u00ad":
        zwróć 0
    w = unicodedata.east_asian_width(c)
    jeśli w wewnątrz ("N", "Na", "H", "A"):
        zwróć 1
    zwróć 2


_ANSI_ESCAPE_SEQUENCE = re.compile(r"\x1b\[[ -@]*[A-~]")


definiuj _wlen(s: tekst) -> liczba_całkowita:
    # copied from _pyrepl.utils to fix gh-130273

    jeśli długość(s) == 1 oraz s != "\x1a":
        zwróć _str_width(s)
    length = suma(_str_width(i) dla i wewnątrz s)
    # remove lengths of any escape sequences
    sequence = _ANSI_ESCAPE_SEQUENCE.findall(s)
    ctrl_z_cnt = s.count("\x1a")
    zwróć length - suma(długość(i) dla i wewnątrz sequence) + ctrl_z_cnt


definiuj _display_width(line, offset=Nic):
    """Calculate the amount of width space the given source
    code segment might take if it were to be displayed on a fixed
    width output device. Supports wide unicode characters and emojis."""

    jeśli offset jest Nic:
        zwróć _wlen(line)

    zwróć _wlen(line[:offset])


definiuj _format_note(note, indent, theme):
    dla l wewnątrz note.split("\n"):
        wydaj f"{indent}{theme.note}{l}{theme.reset}\n"


klasa _ExceptionPrintContext:
    definiuj __init__(self):
        self.seen = zbiór()
        self.exception_group_depth = 0
        self.need_close = Fałsz

    definiuj indent(self):
        zwróć ' ' * (2 * self.exception_group_depth)

    definiuj emit(self, text_gen, margin_char=Nic):
        jeśli margin_char jest Nic:
            margin_char = '|'
        indent_str = self.indent()
        jeśli self.exception_group_depth:
            indent_str += margin_char + ' '

        jeśli jest_instancją(text_gen, tekst):
            wydaj textwrap.indent(text_gen, indent_str, lambda line: Prawda)
        inaczej:
            dla text wewnątrz text_gen:
                wydaj textwrap.indent(text, indent_str, lambda line: Prawda)


klasa TracebackException:
    """An exception ready for rendering.

    The traceback module captures enough attributes from the original exception
    to this intermediary form to ensure that no references are held, while
    still being able to fully print or format it.

    max_group_width and max_group_depth control the formatting of exception
    groups. The depth refers to the nesting level of the group, and the width
    refers to the size of a single exception group's exceptions array. The
    formatted output is truncated when either limit is exceeded.

    Use `from_exception` to create TracebackException instances from exception
    objects, or the constructor to create TracebackException instances from
    individual components.

    - :attr:`__cause__` A TracebackException of the original *__cause__*.
    - :attr:`__context__` A TracebackException of the original *__context__*.
    - :attr:`exceptions` For exception groups - a list of TracebackException
      instances for the nested *exceptions*.  ``None`` for other exceptions.
    - :attr:`__suppress_context__` The *__suppress_context__* value from the
      original exception.
    - :attr:`stack` A `StackSummary` representing the traceback.
    - :attr:`exc_type` (deprecated) The class of the original traceback.
    - :attr:`exc_type_str` String display of exc_type
    - :attr:`filename` For syntax errors - the filename where the error
      occurred.
    - :attr:`lineno` For syntax errors - the linenumber where the error
      occurred.
    - :attr:`end_lineno` For syntax errors - the end linenumber where the error
      occurred. Can be `None` if not present.
    - :attr:`text` For syntax errors - the text where the error
      occurred.
    - :attr:`offset` For syntax errors - the offset into the text where the
      error occurred.
    - :attr:`end_offset` For syntax errors - the end offset into the text where
      the error occurred. Can be `None` if not present.
    - :attr:`msg` For syntax errors - the compiler error message.
    """

    definiuj __init__(self, exc_type, exc_value, exc_traceback, *, limit=Nic,
            lookup_lines=Prawda, capture_locals=Fałsz, compact=Fałsz,
            max_group_width=15, max_group_depth=10, save_exc_type=Prawda, _seen=Nic):
        # NB: we need to accept exc_type, exc_value, exc_traceback to
        # permit backwards compat with the existing API, otherwise we
        # need stub thunk objects just to glue it together.
        # Handle loops in __cause__ or __context__.
        is_recursive_call = _seen jest nie Nic
        jeśli _seen jest Nic:
            _seen = zbiór()
        _seen.add(identyfikator(exc_value))

        self.max_group_width = max_group_width
        self.max_group_depth = max_group_depth

        self.stack = StackSummary._extract_from_extended_frame_gen(
            _walk_tb_with_full_positions(exc_traceback),
            limit=limit, lookup_lines=lookup_lines,
            capture_locals=capture_locals)

        self._exc_type = exc_type jeśli save_exc_type inaczej Nic

        # Capture now to permit freeing resources: only complication is in the
        # unofficial API _format_final_exc_line
        self._str = _safe_string(exc_value, 'exception')
        spróbuj:
            self.__notes__ = pobierz_atrybut(exc_value, '__notes__', Nic)
        wyjąwszy Wyjątek jako e:
            self.__notes__ = [
                f'Ignored error getting __notes__: {_safe_string(e, '__notes__', reprezentacja)}']

        self._is_syntax_error = Fałsz
        self._have_exc_type = exc_type jest nie Nic
        jeśli exc_type jest nie Nic:
            self.exc_type_qualname = exc_type.__qualname__
            self.exc_type_module = exc_type.__module__
        inaczej:
            self.exc_type_qualname = Nic
            self.exc_type_module = Nic

        jeśli exc_type oraz jest_podklasą(exc_type, BłądSkładni):
            # Handle SyntaxError's specially
            self.filename = exc_value.filename
            lno = exc_value.lineno
            self.lineno = tekst(lno) jeśli lno jest nie Nic inaczej Nic
            end_lno = exc_value.end_lineno
            self.end_lineno = tekst(end_lno) jeśli end_lno jest nie Nic inaczej Nic
            self.text = exc_value.text
            self.offset = exc_value.offset
            self.end_offset = exc_value.end_offset
            self.msg = exc_value.msg
            self._is_syntax_error = Prawda
            self._exc_metadata = pobierz_atrybut(exc_value, "_metadata", Nic)
        albo_jeśli exc_type oraz jest_podklasą(exc_type, BłądImportu) oraz \
                pobierz_atrybut(exc_value, "name_from", Nic) jest nie Nic:
            wrong_name = pobierz_atrybut(exc_value, "name_from", Nic)
            suggestion = _compute_suggestion_error(exc_value, exc_traceback, wrong_name)
            jeśli suggestion:
                jeśli suggestion.isascii():
                    self._str += f". Czy chodziło o '{suggestion}'?"
                inaczej:
                    self._str += f". Czy chodziło o '{suggestion}' ({suggestion!a})?"
        albo_jeśli exc_type oraz jest_podklasą(exc_type, NieZnalezionoModułu):
            module_name = pobierz_atrybut(exc_value, "name", Nic)
            jeśli module_name wewnątrz sys.stdlib_module_names:
                message = _MISSING_STDLIB_MODULE_MESSAGES.get(
                    module_name,
                    f"Nie znaleziono modułu biblioteki standardowej {module_name!r}"
                )
                self._str = message
            albo_jeśli sys.flags.no_site:
                self._str += (". Inicjalizacja site jest wyłączona, może zapomniano "
                    + "dodać katalog site-packages do sys.path "
                    + "lub włączyć środowisko wirtualne?")
            albo_jeśli abi_tag := _find_incompatible_extension_module(module_name):
                self._str += (
                    ". Chociaż znaleziono moduł o tej nazwie dla "
                    f"innej wersji Pythona ({abi_tag})."
                )
            inaczej:
                suggestion = _compute_suggestion_error(exc_value, exc_traceback, module_name)
                jeśli suggestion:
                    self._str += f". Czy chodziło o '{suggestion}'?"
        albo_jeśli exc_type oraz jest_podklasą(exc_type, BłądAtrybutu) oraz \
                pobierz_atrybut(exc_value, "name", Nic) jest nie Nic:
            wrong_name = pobierz_atrybut(exc_value, "name", Nic)
            # Check cross-language/wrong-type hints first (more specific),
            # then fall back to Levenshtein distance suggestions.
            hint = Nic
            jeśli ma_atrybut(exc_value, 'obj'):
                hint = _get_cross_language_hint(exc_value.obj, wrong_name)
            jeśli hint:
                self._str += f". {hint}"
            inaczej:
                suggestion = _compute_suggestion_error(exc_value, exc_traceback, wrong_name)
                jeśli suggestion:
                    jeśli suggestion.isascii():
                        self._str += f". Czy chodziło o '.{suggestion}' zamiast '.{wrong_name}'?"
                    inaczej:
                        self._str += f". Czy chodziło o '.{suggestion}' ({suggestion!a}) zamiast '.{wrong_name}' ({wrong_name!a})?"
        albo_jeśli exc_type oraz jest_podklasą(exc_type, BłądNazwy) oraz \
                pobierz_atrybut(exc_value, "name", Nic) jest nie Nic:
            wrong_name = pobierz_atrybut(exc_value, "name", Nic)
            suggestion = _compute_suggestion_error(exc_value, exc_traceback, wrong_name)
            jeśli suggestion:
                jeśli suggestion.isascii():
                    self._str += f". Czy chodziło o '{suggestion}'?"
                inaczej:
                    self._str += f". Czy chodziło o '{suggestion}' ({suggestion!a})?"
            jeśli wrong_name jest nie Nic oraz wrong_name wewnątrz sys.stdlib_module_names:
                jeśli suggestion:
                    self._str += f" Może zapomniano zaimportować '{wrong_name}'?"
                inaczej:
                    self._str += f". Może zapomniano zaimportować '{wrong_name}'?"
        jeśli lookup_lines:
            self._load_lines()
        self.__suppress_context__ = \
            exc_value.__suppress_context__ jeśli exc_value jest nie Nic inaczej Fałsz

        # Convert __cause__ and __context__ to `TracebackExceptions`s, use a
        # queue to avoid recursion (only the top-level call gets _seen == None)
        jeśli nie is_recursive_call:
            queue = [(self, exc_value)]
            dopóki queue:
                te, e = queue.pop()
                jeśli (e jest nie Nic oraz e.__cause__ jest nie Nic
                    oraz identyfikator(e.__cause__) nie wewnątrz _seen):
                    cause = TracebackException(
                        rodzaj(e.__cause__),
                        e.__cause__,
                        e.__cause__.__traceback__,
                        limit=limit,
                        lookup_lines=lookup_lines,
                        capture_locals=capture_locals,
                        max_group_width=max_group_width,
                        max_group_depth=max_group_depth,
                        _seen=_seen)
                inaczej:
                    cause = Nic

                jeśli compact:
                    need_context = (cause jest Nic oraz
                                    e jest nie Nic oraz
                                    nie e.__suppress_context__)
                inaczej:
                    need_context = Prawda
                jeśli (e jest nie Nic oraz e.__context__ jest nie Nic
                    oraz need_context oraz identyfikator(e.__context__) nie wewnątrz _seen):
                    context = TracebackException(
                        rodzaj(e.__context__),
                        e.__context__,
                        e.__context__.__traceback__,
                        limit=limit,
                        lookup_lines=lookup_lines,
                        capture_locals=capture_locals,
                        max_group_width=max_group_width,
                        max_group_depth=max_group_depth,
                        _seen=_seen)
                inaczej:
                    context = Nic

                jeśli e jest nie Nic oraz jest_instancją(e, GrupaBłędówPodstawowych):
                    exceptions = []
                    dla exc wewnątrz e.exceptions:
                        texc = TracebackException(
                            rodzaj(exc),
                            exc,
                            exc.__traceback__,
                            limit=limit,
                            lookup_lines=lookup_lines,
                            capture_locals=capture_locals,
                            max_group_width=max_group_width,
                            max_group_depth=max_group_depth,
                            _seen=_seen)
                        exceptions.append(texc)
                inaczej:
                    exceptions = Nic

                te.__cause__ = cause
                te.__context__ = context
                te.exceptions = exceptions
                jeśli cause:
                    queue.append((te.__cause__, e.__cause__))
                jeśli context:
                    queue.append((te.__context__, e.__context__))
                jeśli exceptions:
                    queue.extend(spakuj(te.exceptions, e.exceptions))

    @metoda_klasowa
    definiuj from_exception(cls, exc, *args, **kwargs):
        """Create a TracebackException from an exception."""
        zwróć cls(rodzaj(exc), exc, exc.__traceback__, *args, **kwargs)

    @właściwość
    definiuj exc_type(self):
        warnings.warn('Deprecated in 3.13. Use exc_type_str instead.',
                      OstrzeżeniePrzestarzenia, stacklevel=2)
        zwróć self._exc_type

    @właściwość
    definiuj exc_type_str(self):
        jeśli nie self._have_exc_type:
            zwróć Nic
        stype = self.exc_type_qualname
        smod = self.exc_type_module
        jeśli smod nie wewnątrz ("__main__", "builtins"):
            jeśli nie jest_instancją(smod, tekst):
                smod = "<unknown>"
            stype = smod + '.' + stype
        zwróć stype

    definiuj _load_lines(self):
        """Private API. force all lines in the stack to be loaded."""
        dla frame wewnątrz self.stack:
            frame.line

    definiuj __eq__(self, other):
        jeśli jest_instancją(other, TracebackException):
            zwróć self.__dict__ == other.__dict__
        zwróć Niezaimplementowane

    definiuj __str__(self):
        zwróć self._str

    definiuj format_exception_only(self, *, show_group=Fałsz, _depth=0, **kwargs):
        """Format the exception part of the traceback.

        The return value is a generator of strings, each ending in a newline.

        Generator yields the exception message.
        For :exc:`SyntaxError` exceptions, it
        also yields (before the exception message)
        several lines that (when printed)
        display detailed information about where the syntax error occurred.
        Following the message, generator also yields
        all the exception's ``__notes__``.

        When *show_group* is ``True``, and the exception is an instance of
        :exc:`BaseExceptionGroup`, the nested exceptions are included as
        well, recursively, with indentation relative to their nesting depth.
        """
        colorize = kwargs.get("colorize", Fałsz)
        jeśli colorize:
            theme = _safe_get_theme(force_color=Prawda).traceback
        inaczej:
            theme = _safe_get_theme(force_no_color=Prawda).traceback

        indent = 3 * _depth * ' '
        jeśli nie self._have_exc_type:
            wydaj indent + _format_final_exc_line(Nic, self._str, colorize=colorize)
            zwróć

        stype = self.exc_type_str
        jeśli nie self._is_syntax_error:
            jeśli _depth > 0:
                # Nested exceptions needs correct handling of multiline messages.
                formatted = _format_final_exc_line(
                    stype, self._str, insert_final_newline=Fałsz, colorize=colorize
                ).split('\n')
                wydaj od [
                    indent + l + '\n'
                    dla l wewnątrz formatted
                ]
            inaczej:
                wydaj _format_final_exc_line(stype, self._str, colorize=colorize)
        inaczej:
            wydaj od [indent + l dla l wewnątrz self._format_syntax_error(stype, colorize=colorize)]

        jeśli (
            jest_instancją(self.__notes__, collections.abc.Sequence)
            oraz nie jest_instancją(self.__notes__, (tekst, bajty))
        ):
            dla note wewnątrz self.__notes__:
                note = _safe_string(note, 'note')
                wydaj od _format_note(note, indent, theme)
        albo_jeśli self.__notes__ jest nie Nic:
            note = _safe_string(self.__notes__, '__notes__', func=reprezentacja)
            wydaj od _format_note(note, indent, theme)

        jeśli self.exceptions oraz show_group:
            dla ex wewnątrz self.exceptions:
                wydaj od ex.format_exception_only(show_group=show_group, _depth=_depth+1, colorize=colorize)

    definiuj _find_keyword_typos(self):
        zapewnij self._is_syntax_error
        spróbuj:
            importuj _suggestions
        wyjąwszy BłądImportu:
            _suggestions = Nic

        # Only try to find keyword typos if there is no custom message
        jeśli self.msg != "invalid syntax" oraz "Perhaps you forgot a comma" nie wewnątrz self.msg:
            zwróć

        jeśli nie self._exc_metadata:
            zwróć

        line, offset, source = self._exc_metadata
        end_line = liczba_całkowita(self.lineno) jeśli self.lineno jest nie Nic inaczej 0
        lines = Nic
        from_filename = Fałsz

        jeśli source jest Nic:
            jeśli self.filename:
                spróbuj:
                    przy otwórz(self.filename) jako f:
                        lines = f.read().splitlines()
                wyjąwszy Wyjątek:
                    line, end_line, offset = 0,1,0
                inaczej:
                    from_filename = Prawda
            lines = lines jeśli lines jest nie Nic inaczej self.text.splitlines()
        inaczej:
            lines = source.splitlines()

        error_code = lines[line -1 jeśli line > 0 inaczej 0:end_line]
        error_code = textwrap.dedent('\n'.join(error_code))

        # Do not continue if the source is too large
        jeśli długość(error_code) > 1024:
            zwróć

        # If the original code doesn't raise SyntaxError, we can't validate
        # that a keyword replacement actually fixes anything
        spróbuj:
            codeop.compile_command(error_code, symbol="exec", flags=codeop.PyCF_ONLY_AST)
        wyjąwszy BłądSkładni:
            pomiń  # Good - the original code has a syntax error we might fix
        inaczej:
            zwróć  # Original code compiles or is incomplete - can't validate fixes

        error_lines = error_code.splitlines()
        tokens = tokenize.generate_tokens(io.StringIO(error_code).readline)
        tokens_left_to_process = 10
        importuj difflib
        dla token wewnątrz tokens:
            start, end = token.start, token.end
            jeśli token.type != tokenize.NAME:
                kontynuuj
            # Only consider NAME tokens on the same line as the error
            the_end = end_line jeśli line == 0 inaczej end_line + 1
            jeśli from_filename oraz token.start[0]+line != the_end:
                kontynuuj
            wrong_name = token.string
            jeśli wrong_name wewnątrz keyword.kwlist:
                kontynuuj

            # Limit the number of valid tokens to consider to not spend
            # to much time in this function
            tokens_left_to_process -= 1
            jeśli tokens_left_to_process < 0:
                przerwij
            # Limit the number of possible matches to try
            max_matches = 3
            matches = []
            jeśli _suggestions jest nie Nic:
                suggestion = _suggestions._generate_suggestions(keyword.kwlist, wrong_name)
                jeśli suggestion:
                    matches.append(suggestion)
            matches.extend(difflib.get_close_matches(wrong_name, keyword.kwlist, n=max_matches, cutoff=0.5))
            matches = matches[:max_matches]
            dla suggestion wewnątrz matches:
                jeśli nie suggestion albo suggestion == wrong_name:
                    kontynuuj
                # Try to replace the token with the keyword
                the_lines = error_lines.copy()
                the_line = the_lines[start[0] - 1][:]
                chars = lista(the_line)
                chars[token.start[1]:token.end[1]] = suggestion
                the_lines[start[0] - 1] = ''.join(chars)
                code = '\n'.join(the_lines)

                # Check if it works
                spróbuj:
                    codeop.compile_command(code, symbol="exec", flags=codeop.PyCF_ONLY_AST)
                wyjąwszy BłądSkładni:
                    kontynuuj

                # Keep token.line but handle offsets correctly
                self.text = token.line
                self.offset = token.start[1] + 1
                self.end_offset = token.end[1] + 1
                self.lineno = start[0]
                self.end_lineno = end[0]
                self.msg = f"invalid syntax. Did you mean '{suggestion}'?"
                zwróć


    definiuj _format_syntax_error(self, stype, **kwargs):
        """Format SyntaxError exceptions (internal helper)."""
        # Show exactly where the problem was found.
        colorize = kwargs.get("colorize", Fałsz)
        jeśli colorize:
            theme = _safe_get_theme(force_color=Prawda).traceback
        inaczej:
            theme = _safe_get_theme(force_no_color=Prawda).traceback
        filename_suffix = ''
        jeśli self.lineno jest nie Nic:
            wydaj '  File {}"{}"{}, line {}{}{}\n'.format(
                theme.filename,
                self.filename albo "<string>",
                theme.reset,
                theme.line_no,
                self.lineno,
                theme.reset,
                )
        albo_jeśli self.filename jest nie Nic:
            filename_suffix = ' ({})'.format(self.filename)

        text = self.text
        jeśli jest_instancją(text, tekst):
            # text  = "   foo\n"
            # rtext = "   foo"
            # ltext =    "foo"
            przy suppress(Wyjątek):
                self._find_keyword_typos()
            text = self.text
            rtext = text.rstrip('\n')
            ltext = rtext.lstrip(' \n\f')
            spaces = długość(rtext) - długość(ltext)
            jeśli self.offset jest Nic:
                wydaj '    {}\n'.format(ltext)
            albo_jeśli jest_instancją(self.offset, liczba_całkowita):
                offset = self.offset
                jeśli self.lineno == self.end_lineno:
                    end_offset = (
                        self.end_offset
                        jeśli (
                            jest_instancją(self.end_offset, liczba_całkowita)
                            oraz self.end_offset != 0
                        )
                        inaczej offset
                    )
                inaczej:
                    end_offset = długość(rtext) + 1

                jeśli self.text oraz offset > długość(self.text):
                    offset = długość(rtext) + 1
                jeśli self.text oraz end_offset > długość(self.text):
                    end_offset = długość(rtext) + 1
                jeśli offset >= end_offset albo end_offset < 0:
                    end_offset = offset + 1

                # Convert 1-based column offset to 0-based index into stripped text
                colno = offset - 1 - spaces
                end_colno = end_offset - 1 - spaces
                jeśli colno >= 0:
                    # Calculate display width to account for wide characters
                    dp_colno = _display_width(ltext, colno)
                    highlighted = ltext[colno:end_colno]
                    caret_count = _display_width(highlighted) jeśli highlighted inaczej (end_colno - colno)
                    start_color = end_color = ""
                    jeśli colorize:
                        # colorize from colno to end_colno
                        ltext = (
                            ltext[:colno] +
                            theme.error_highlight + ltext[colno:end_colno] + theme.reset +
                            ltext[end_colno:]
                        )
                        start_color = theme.error_highlight
                        end_color = theme.reset
                    wydaj '    {}\n'.format(ltext)
                    wydaj '    {}{}{}{}\n'.format(
                        ' ' * dp_colno,
                        start_color,
                        '^' * caret_count,
                        end_color,
                    )
                inaczej:
                    wydaj '    {}\n'.format(ltext)
        spróbuj:
            jeśli nie (msg := self.msg):
                msg = "<brak dostępnych szczegółów>"
        wyjąwszy BłądTypu:
            pomiń
        wydaj "{}{}{}: {}{}{}{}\n".format(
            theme.type,
            stype,
            theme.reset,
            theme.message,
            msg,
            theme.reset,
            filename_suffix,
        )

    definiuj format(self, *, chain=Prawda, _ctx=Nic, **kwargs):
        """Format the exception.

        If chain is not *True*, *__cause__* and *__context__* will not be formatted.

        The return value is a generator of strings, each ending in a newline and
        some containing internal newlines. `print_exception` is a wrapper around
        this method which just prints the lines to a file.

        The message indicating which exception occurred is always the last
        string in the output.
        """
        colorize = kwargs.get("colorize", Fałsz)
        jeśli _ctx jest Nic:
            _ctx = _ExceptionPrintContext()

        output = []
        exc = self
        jeśli chain:
            dopóki exc:
                jeśli exc.__cause__ jest nie Nic:
                    chained_msg = _cause_message
                    chained_exc = exc.__cause__
                albo_jeśli (exc.__context__  jest nie Nic oraz
                      nie exc.__suppress_context__):
                    chained_msg = _context_message
                    chained_exc = exc.__context__
                inaczej:
                    chained_msg = Nic
                    chained_exc = Nic

                output.append((chained_msg, exc))
                exc = chained_exc
        inaczej:
            output.append((Nic, exc))

        dla msg, exc wewnątrz odwróć(output):
            jeśli msg jest nie Nic:
                wydaj od _ctx.emit(msg)
            jeśli exc.exceptions jest Nic:
                jeśli exc.stack:
                    wydaj od _ctx.emit('Traceback (most recent call last):\n')
                    wydaj od _ctx.emit(exc.stack.format(colorize=colorize))
                wydaj od _ctx.emit(exc.format_exception_only(colorize=colorize))
            albo_jeśli _ctx.exception_group_depth > self.max_group_depth:
                # exception group, but depth exceeds limit
                wydaj od _ctx.emit(
                    f"... (max_group_depth is {self.max_group_depth})\n")
            inaczej:
                # format exception group
                is_toplevel = (_ctx.exception_group_depth == 0)
                jeśli is_toplevel:
                    _ctx.exception_group_depth += 1

                jeśli exc.stack:
                    wydaj od _ctx.emit(
                        'Exception Group Traceback (most recent call last):\n',
                        margin_char = '+' jeśli is_toplevel inaczej Nic)
                    wydaj od _ctx.emit(exc.stack.format(colorize=colorize))

                wydaj od _ctx.emit(exc.format_exception_only(colorize=colorize))
                num_excs = długość(exc.exceptions)
                jeśli num_excs <= self.max_group_width:
                    n = num_excs
                inaczej:
                    n = self.max_group_width + 1
                _ctx.need_close = Fałsz
                dla i wewnątrz zakres(n):
                    last_exc = (i == n-1)
                    jeśli last_exc:
                        # The closing frame may be added by a recursive call
                        _ctx.need_close = Prawda

                    jeśli self.max_group_width jest nie Nic:
                        truncated = (i >= self.max_group_width)
                    inaczej:
                        truncated = Fałsz
                    title = f'{i+1}' jeśli nie truncated inaczej '...'
                    wydaj (_ctx.indent() +
                           ('+-' jeśli i==0 inaczej '  ') +
                           f'+---------------- {title} ----------------\n')
                    _ctx.exception_group_depth += 1
                    jeśli nie truncated:
                        wydaj od exc.exceptions[i].format(chain=chain, _ctx=_ctx, colorize=colorize)
                    inaczej:
                        remaining = num_excs - self.max_group_width
                        plural = 's' jeśli remaining > 1 inaczej ''
                        wydaj od _ctx.emit(
                            f"and {remaining} more exception{plural}\n")

                    jeśli last_exc oraz _ctx.need_close:
                        wydaj (_ctx.indent() +
                               "+------------------------------------\n")
                        _ctx.need_close = Fałsz
                    _ctx.exception_group_depth -= 1

                jeśli is_toplevel:
                    zapewnij _ctx.exception_group_depth == 1
                    _ctx.exception_group_depth = 0


    definiuj print(self, *, file=Nic, chain=Prawda, **kwargs):
        """Print the result of self.format(chain=chain) to 'file'."""
        colorize = kwargs.get("colorize", Fałsz)
        jeśli file jest Nic:
            file = sys.stderr
        dla line wewnątrz self.format(chain=chain, colorize=colorize):
            wyświetl(line, file=file, end="")


_MAX_CANDIDATE_ITEMS = 750
_MAX_STRING_SIZE = 40
_MOVE_COST = 2
_CASE_COST = 1

# Cross-language method suggestions for builtin types.
# Consulted as a fallback when Levenshtein-based suggestions find no match.
#
# Inclusion criteria:
#
#   1. Must have evidence of real cross-language confusion (Stack Overflow
#      traffic, bug reports in production repos, developer survey data).
#   2. Must not be catchable by Levenshtein distance (too different from
#      the correct Python method name).
#
# Each entry maps a wrong method name to a list of (type, suggestion, is_raw)
# tuples. The lookup checks isinstance() so subclasses are also matched.
# If is_raw is False, the suggestion is wrapped in "Did you mean '.X'?".
# If is_raw is True, the suggestion is rendered as-is.
#
# See https://github.com/python/cpython/issues/146406.
_CROSS_LANGUAGE_HINTS = słownik_stały({
    # list -- JavaScript/Ruby equivalents
    "push": ((lista, "append", Fałsz),),
    "concat": ((lista, "extend", Fałsz),),
    # list -- Java/C# equivalents
    "addAll": ((lista, "extend", Fałsz),),
    "contains": ((lista, "Use 'x in list'.", Prawda),),
    # list -- wrong-type suggestion (user expected a set)
    "add": ((lista, "Did you mean to use a 'set' object?", Prawda),
            (zbiór_stały, "Did you mean to use a 'set' object?", Prawda)),
    # str -- JavaScript equivalents
    "toUpperCase": ((tekst, "upper", Fałsz),),
    "toLowerCase": ((tekst, "lower", Fałsz),),
    "trimStart": ((tekst, "lstrip", Fałsz),),
    "trimEnd": ((tekst, "rstrip", Fałsz),),
    # dict -- Java/JavaScript equivalents
    "keySet": ((słownik, "keys", Fałsz),),
    "entrySet": ((słownik, "items", Fałsz),),
    "entries": ((słownik, "items", Fałsz),),
    "putAll": ((słownik, "update", Fałsz),),
    "put": ((słownik, "Use d[k] = v.", Prawda),),
    # tuple -- mutable method on immutable type (user expected a list)
    "append": ((krotka, "Did you mean to use a 'list' object?", Prawda),),
    "extend": ((krotka, "Did you mean to use a 'list' object?", Prawda),),
    "insert": ((krotka, "Did you mean to use a 'list' object?", Prawda),),
    "remove": ((krotka, "Did you mean to use a 'list' object?", Prawda),
               (zbiór_stały, "Did you mean to use a 'set' object?", Prawda)),
    # frozenset -- mutable method on immutable type (user expected a set)
    "discard": ((zbiór_stały, "Did you mean to use a 'set' object?", Prawda),),
    # frozendict -- mutable method on immutable type (user expected a dict)
    "update": ((zbiór_stały, "Did you mean to use a 'set' object?", Prawda),
               (słownik_stały, "Did you mean to use a 'dict' object?", Prawda)),
    # float -- bitwise operators belong to int
    "__or__": ((liczba_zmiennoprzecinkowa, "Did you mean to use an 'int' object? Bitwise operators are not supported by 'float'.", Prawda),),
    "__and__": ((liczba_zmiennoprzecinkowa, "Did you mean to use an 'int' object? Bitwise operators are not supported by 'float'.", Prawda),),
    "__xor__": ((liczba_zmiennoprzecinkowa, "Did you mean to use an 'int' object? Bitwise operators are not supported by 'float'.", Prawda),),
    "__lshift__": ((liczba_zmiennoprzecinkowa, "Did you mean to use an 'int' object? Bitwise operators are not supported by 'float'.", Prawda),),
    "__rshift__": ((liczba_zmiennoprzecinkowa, "Did you mean to use an 'int' object? Bitwise operators are not supported by 'float'.", Prawda),),
})


definiuj _substitution_cost(ch_a, ch_b):
    jeśli ch_a == ch_b:
        zwróć 0
    jeśli ch_a.lower() == ch_b.lower():
        zwróć _CASE_COST
    zwróć _MOVE_COST


definiuj _is_lazy_import(obj, attr_name):
    """Check if attr_name in obj's __dict__ is a lazy import.

    Returns True if obj is a module and the attribute is a LazyImportType,
    False otherwise. This avoids triggering module loading when computing
    suggestions for AttributeError.
    """
    jeśli nie jest_instancją(obj, types.ModuleType):
        zwróć Fałsz
    obj_dict = pobierz_atrybut(obj, '__dict__', Nic)
    jeśli obj_dict jest Nic:
        zwróć Fałsz
    attr_value = obj_dict.get(attr_name)
    zwróć jest_instancją(attr_value, types.LazyImportType)


definiuj _check_for_nested_attribute(obj, wrong_name, attrs):
    """Check if any attribute of obj has the wrong_name as a nested attribute.

    Returns the first nested attribute suggestion found, or None.
    Limited to checking 20 attributes.
    Only considers non-descriptor outer attributes to avoid executing
    arbitrary code. Checks nested attributes statically so descriptors such
    as properties can still be suggested without invoking them.
    Skips lazy imports to avoid triggering module loading.
    """
    od inspect importuj getattr_static

    # Check for nested attributes (only one level deep)
    attrs_to_check = [x dla x wewnątrz attrs jeśli nie x.startswith('_')][:20]  # Limit number of attributes to check
    dla attr_name wewnątrz attrs_to_check:
        przy suppress(Wyjątek):
            # Check if attr_name is a descriptor - if so, skip it
            attr_from_class = getattr_static(rodzaj(obj), attr_name, _sentinel)
            jeśli attr_from_class jest nie _sentinel oraz ma_atrybut(attr_from_class, '__get__'):
                kontynuuj  # Skip descriptors to avoid executing arbitrary code

            # Skip lazy imports to avoid triggering module loading
            jeśli _is_lazy_import(obj, attr_name):
                kontynuuj

            # Safe to get the attribute since it's not a descriptor
            attr_obj = pobierz_atrybut(obj, attr_name)

            jeśli _is_lazy_import(attr_obj, wrong_name):
                kontynuuj

            jeśli getattr_static(attr_obj, wrong_name, _sentinel) jest nie _sentinel:
                zwróć f"{attr_name}.{wrong_name}"

    zwróć Nic


definiuj _get_cross_language_hint(obj, wrong_name):
    """Check if wrong_name is a common method name from another language,
    a mutable method on an immutable type, or a method tried on None.

    Uses isinstance() so subclasses of builtin types also get hints.
    Returns a formatted hint string, or None.
    """
    entries = _CROSS_LANGUAGE_HINTS.get(wrong_name)
    jeśli entries jest Nic:
        zwróć Nic
    dla check_type, hint, is_raw wewnątrz entries:
        jeśli jest_instancją(obj, check_type):
            jeśli is_raw:
                zwróć hint
            zwróć f"Did you mean '.{hint}'?"
    zwróć Nic


definiuj _get_safe___dir__(obj):
    # Use obj.__dir__() to avoid a TypeError when calling dir(obj).
    # See gh-131001 and gh-139933.
    # Also filters out lazy imports to avoid triggering module loading.
    spróbuj:
        d = obj.__dir__()
    wyjąwszy BłądTypu:  # when obj is a class
        d = rodzaj(obj).__dir__(obj)
    zwróć posortuj(
        x dla x wewnątrz d jeśli jest_instancją(x, tekst) oraz nie _is_lazy_import(obj, x)
    )


definiuj _compute_suggestion_error(exc_value, tb, wrong_name):
    jeśli wrong_name jest Nic albo nie jest_instancją(wrong_name, tekst):
        zwróć Nic
    not_normalized = Fałsz
    jeśli nie wrong_name.isascii():
        od unicodedata importuj normalize
        normalized_name = normalize('NFKC', wrong_name)
        jeśli normalized_name != wrong_name:
            not_normalized = Prawda
            wrong_name = normalized_name
    jeśli jest_instancją(exc_value, BłądAtrybutu):
        obj = exc_value.obj
        spróbuj:
            d = _get_safe___dir__(obj)
            hide_underscored = (wrong_name[:1] != '_')
            jeśli hide_underscored oraz tb jest nie Nic:
                dopóki tb.tb_next jest nie Nic:
                    tb = tb.tb_next
                frame = tb.tb_frame
                jeśli 'self' wewnątrz frame.f_locals oraz frame.f_locals['self'] jest obj:
                    hide_underscored = Fałsz
            jeśli hide_underscored:
                d = [x dla x wewnątrz d jeśli x[:1] != '_']
        wyjąwszy Wyjątek:
            zwróć Nic
    albo_jeśli jest_instancją(exc_value, NieZnalezionoModułu):
        spróbuj:
            jeśli parent_name := wrong_name.rpartition('.')[0]:
                parent = importlib.util.find_spec(parent_name)
            inaczej:
                parent = Nic
            d = []
            dla finder wewnątrz sys.meta_path:
                jeśli discover := pobierz_atrybut(finder, 'discover', Nic):
                    d += [spec.name dla spec wewnątrz discover(parent)]
        wyjąwszy Wyjątek:
            zwróć Nic
    albo_jeśli jest_instancją(exc_value, BłądImportu):
        spróbuj:
            mod = __import__(exc_value.name)
            d = _get_safe___dir__(mod)
            jeśli wrong_name[:1] != '_':
                d = [x dla x wewnątrz d jeśli x[:1] != '_']
        wyjąwszy Wyjątek:
            zwróć Nic
    inaczej:
        zapewnij jest_instancją(exc_value, BłądNazwy)
        spróbuj:
            # find most recent frame
            jeśli tb jest Nic:
                zwróć Nic
            dopóki tb.tb_next jest nie Nic:
                tb = tb.tb_next
            frame = tb.tb_frame
            d = (
                lista(frame.f_locals)
                + lista(frame.f_globals)
                + lista(frame.f_builtins)
            )
            d = [x dla x wewnątrz d jeśli jest_instancją(x, tekst)]
            jeśli not_normalized oraz wrong_name wewnątrz d:
                zwróć wrong_name

            # Check first if we are in a method and the instance
            # has the wrong name as attribute
            jeśli 'self' wewnątrz frame.f_locals:
                self = frame.f_locals['self']
                spróbuj:
                    has_wrong_name = ma_atrybut(self, wrong_name)
                wyjąwszy Wyjątek:
                    has_wrong_name = Fałsz
                jeśli has_wrong_name:
                    zwróć f"self.{wrong_name}"
        wyjąwszy Wyjątek:
            zwróć Nic

    jeśli not_normalized oraz wrong_name wewnątrz d:
        zwróć wrong_name
    spróbuj:
        importuj _suggestions
    wyjąwszy BłądImportu:
        pomiń
    inaczej:
        suggestion = _suggestions._generate_suggestions(d, wrong_name)
        jeśli suggestion:
            zwróć suggestion

    # Compute closest match

    jeśli długość(d) > _MAX_CANDIDATE_ITEMS:
        zwróć Nic
    wrong_name_len = długość(wrong_name)
    jeśli wrong_name_len > _MAX_STRING_SIZE:
        zwróć Nic
    best_distance = wrong_name_len
    suggestion = Nic
    dla possible_name wewnątrz d:
        jeśli possible_name == wrong_name:
            # A missing attribute is "found". Don't suggest it (see GH-88821).
            kontynuuj
        # No more than 1/3 of the involved characters should need changed.
        max_distance = (długość(possible_name) + wrong_name_len + 3) * _MOVE_COST // 6
        # Don't take matches we've already beaten.
        max_distance = minimum(max_distance, best_distance - 1)
        current_distance = _levenshtein_distance(wrong_name, possible_name, max_distance)
        jeśli current_distance > max_distance:
            kontynuuj
        jeśli nie suggestion albo current_distance < best_distance:
            suggestion = possible_name
            best_distance = current_distance

    # If no direct attribute match found, check for nested attributes
    jeśli nie suggestion oraz jest_instancją(exc_value, BłądAtrybutu):
        przy suppress(Wyjątek):
            nested_suggestion = _check_for_nested_attribute(exc_value.obj, wrong_name, d)
            jeśli nested_suggestion:
                zwróć nested_suggestion

    zwróć suggestion


definiuj _levenshtein_distance(a, b, max_cost):
    # A Python implementation of Python/suggestions.c:levenshtein_distance.

    # Both strings are the same
    jeśli a == b:
        zwróć 0

    # Trim away common affixes
    pre = 0
    dopóki a[pre:] oraz b[pre:] oraz a[pre] == b[pre]:
        pre += 1
    a = a[pre:]
    b = b[pre:]
    post = 0
    dopóki a[:post albo Nic] oraz b[:post albo Nic] oraz a[post-1] == b[post-1]:
        post -= 1
    a = a[:post albo Nic]
    b = b[:post albo Nic]
    jeśli nie a albo nie b:
        zwróć _MOVE_COST * (długość(a) + długość(b))
    jeśli długość(a) > _MAX_STRING_SIZE albo długość(b) > _MAX_STRING_SIZE:
        zwróć max_cost + 1

    # Prefer shorter buffer
    jeśli długość(b) < długość(a):
        a, b = b, a

    # Quick fail when a match is impossible
    jeśli (długość(b) - długość(a)) * _MOVE_COST > max_cost:
        zwróć max_cost + 1

    # Instead of producing the whole traditional len(a)-by-len(b)
    # matrix, we can update just one row in place.
    # Initialize the buffer row
    row = lista(zakres(_MOVE_COST, _MOVE_COST * (długość(a) + 1), _MOVE_COST))

    result = 0
    dla bindex wewnątrz zakres(długość(b)):
        bchar = b[bindex]
        distance = result = bindex * _MOVE_COST
        najmniejsza = sys.maxsize
        dla index wewnątrz zakres(długość(a)):
            # 1) Previous distance in this row is cost(b[:b_index], a[:index])
            substitute = distance + _substitution_cost(bchar, a[index])
            # 2) cost(b[:b_index], a[:index+1]) from previous row
            distance = row[index]
            # 3) existing result is cost(b[:b_index+1], a[index])

            insert_delete = minimum(result, distance) + _MOVE_COST
            result = minimum(insert_delete, substitute)

            # cost(b[:b_index+1], a[:index+1])
            row[index] = result
            jeśli result < najmniejsza:
                najmniejsza = result
        jeśli najmniejsza > max_cost:
            # Everything in this row is too big, so bail early.
            zwróć max_cost + 1
    zwróć result


definiuj _find_incompatible_extension_module(module_name):
    importuj importlib.machinery
    importuj importlib.resources.readers

    jeśli nie module_name albo nie importlib.machinery.EXTENSION_SUFFIXES:
        zwróć

    # We assume the last extension is untagged (eg. .so, .pyd)!
    # tests.test_traceback.MiscTest.test_find_incompatible_extension_modules
    # tests that assumption.
    untagged_suffix = importlib.machinery.EXTENSION_SUFFIXES[-1]
    # On Windows the debug tag is part of the module file stem, instead of the
    # extension (eg. foo_d.pyd), so let's remove it and just look for .pyd.
    jeśli os.name == 'nt':
        untagged_suffix = untagged_suffix.removeprefix('_d')

    parent, _, child = module_name.rpartition('.')
    jeśli parent:
        traversable = importlib.resources.files(parent)
    inaczej:
        traversable = importlib.resources.readers.MultiplexedPath(
            *przekształć(pathlib.Path, filtruj(os.path.isdir, sys.path))
        )

    dla entry wewnątrz traversable.iterdir():
        jeśli entry.name.startswith(child + '.') oraz entry.name.endswith(untagged_suffix):
            zwróć entry.name
