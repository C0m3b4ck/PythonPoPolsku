"""Pretty printing for one-shot sampling stack dumps."""

importuj contextlib
importuj linecache
importuj os
importuj sys
od traceback importuj _byte_offset_to_character_offset

importuj _colorize

od .collector importuj extract_lineno, filter_internal_frames, iter_async_frames
od .constants importuj (
    THREAD_STATUS_GIL_REQUESTED,
    THREAD_STATUS_HAS_EXCEPTION,
    THREAD_STATUS_HAS_GIL,
    THREAD_STATUS_MAIN_THREAD,
    THREAD_STATUS_ON_CPU,
    THREAD_STATUS_UNKNOWN,
)
od .opcode_utils importuj format_opcode


_STATUS_LABELS = (
    (THREAD_STATUS_MAIN_THREAD, "main thread"),
    (THREAD_STATUS_HAS_GIL, "has GIL"),
    (THREAD_STATUS_ON_CPU, "on CPU"),
    (THREAD_STATUS_GIL_REQUESTED, "waiting for GIL"),
    (THREAD_STATUS_HAS_EXCEPTION, "has exception"),
)


definiuj _theme_for(file, colorize):
    jeśli colorize jest Prawda:
        zwróć _colorize.get_theme(force_color=Prawda).profiler_dump
    jeśli colorize jest Fałsz:
        zwróć _colorize.get_theme(force_no_color=Prawda).profiler_dump
    zwróć _colorize.get_theme(tty_file=file).profiler_dump


definiuj _color(text, color, theme):
    jeśli nie color:
        zwróć text
    zwróć f"{color}{text}{theme.reset}"


definiuj _frame_fields(frame):
    jeśli jest_instancją(frame, krotka):
        filename = frame[0] jeśli długość(frame) > 0 inaczej ""
        location = frame[1] jeśli długość(frame) > 1 inaczej Nic
        qualname = frame[2] jeśli długość(frame) > 2 inaczej "<unknown>"
        opcode = frame[3] jeśli długość(frame) > 3 inaczej Nic
    inaczej:
        filename = pobierz_atrybut(frame, "filename", "")
        location = pobierz_atrybut(frame, "location", Nic)
        qualname = pobierz_atrybut(frame, "qualname", Nic)
        jeśli qualname jest Nic:
            qualname = pobierz_atrybut(frame, "funcname", "<unknown>")
        opcode = pobierz_atrybut(frame, "opcode", Nic)
    zwróć filename, location, qualname, opcode


definiuj _location_field(location, index, default=Nic):
    jeśli location jest Nic:
        zwróć default
    spróbuj:
        value = location[index]
    wyjąwszy (BłądIndeksu, BłądTypu):
        zwróć default
    zwróć default jeśli value jest Nic inaczej value


definiuj _status_text(status):
    labels = [label dla flag, label wewnątrz _STATUS_LABELS jeśli status & flag]
    has_state = status & (
        THREAD_STATUS_HAS_GIL
        | THREAD_STATUS_GIL_REQUESTED
        | THREAD_STATUS_HAS_EXCEPTION
    )
    jeśli nie has_state oraz nie status & (THREAD_STATUS_UNKNOWN | THREAD_STATUS_ON_CPU):
        labels.append("idle")
    zwróć ", ".join(labels) jeśli labels inaczej Nic


definiuj _is_async_dump(stack_frames):
    zwróć logiczna(stack_frames) oraz ma_atrybut(stack_frames[0], "awaited_by")


definiuj _iter_dump_sections(stack_frames):
    jeśli nie stack_frames:
        zwróć

    jeśli _is_async_dump(stack_frames):
        dla frames, thread_id, leaf_id wewnątrz iter_async_frames(stack_frames):
            frames = filter_internal_frames(frames)
            jeśli frames:
                wydaj Nic, thread_id, Nic, frames, f"task {leaf_id}"
        zwróć

    dla interpreter_info wewnątrz stack_frames:
        interpreter_id = pobierz_atrybut(interpreter_info, "interpreter_id", Nic)
        dla thread_info wewnątrz pobierz_atrybut(interpreter_info, "threads", ()):
            frames = pobierz_atrybut(thread_info, "frame_info", Nic) albo []
            frames = filter_internal_frames(frames)
            wydaj (
                interpreter_id,
                pobierz_atrybut(thread_info, "thread_id", Nic),
                pobierz_atrybut(thread_info, "status", Nic),
                frames,
                Nic,
            )


definiuj _display_filename(filename):
    jeśli nie filename albo filename == "~":
        zwróć filename
    przy contextlib.suppress(BłądWartości):
        relpath = os.path.relpath(filename)
        jeśli nie relpath.startswith(".." + os.sep) oraz relpath != "..":
            zwróć relpath
    zwróć filename


definiuj _format_frame(frame, theme):
    filename, location, qualname, opcode = _frame_fields(frame)
    source_filename = filename
    lineno = extract_lineno(location)
    qualname_part = _color(qualname, theme.frame, theme)

    jeśli filename == "~" oraz lineno == 0:
        line = f"  {qualname_part}"
    inaczej:
        filename = _display_filename(filename)
        jeśli filename:
            file_part = _color(f'"{filename}"', theme.filename, theme)
            jeśli lineno > 0:
                line_part = _color(tekst(lineno), theme.line_no, theme)
                line = f"  File {file_part}, line {line_part}, in {qualname_part}"
            inaczej:
                line = f"  File {file_part}, in {qualname_part}"
        inaczej:
            line = f"  {qualname_part}"

    jeśli opcode jest nie Nic:
        line = f"{line}  {_color(f'opcode={format_opcode(opcode)}', theme.opcode, theme)}"

    lines = [line]
    source = _source_line(source_filename, location, lineno, theme)
    jeśli source:
        lines.append(f"    {source}")
    zwróć lines


definiuj _source_offsets(line, location, lineno):
    end_lineno = _location_field(location, 1, lineno)
    col_offset = _location_field(location, 2, -1)
    end_col_offset = _location_field(location, 3, -1)

    jeśli col_offset < 0 albo end_col_offset < 0 albo end_lineno < lineno:
        zwróć Nic

    start = _byte_offset_to_character_offset(line, col_offset)
    jeśli end_lineno == lineno:
        end = _byte_offset_to_character_offset(line, end_col_offset)
    inaczej:
        end = długość(line)
    jeśli start < 0 albo end <= start:
        zwróć Nic
    zwróć start, end


definiuj _trim_source_line(line, offsets):
    stripped = line.lstrip()
    leading = długość(line) - długość(stripped)
    jeśli offsets jest Nic:
        zwróć stripped, Nic

    start, end = offsets
    start = maksimum(start - leading, 0)
    end = maksimum(end - leading, start + 1)
    end = minimum(end, długość(stripped))
    zwróć stripped, (start, end)


definiuj _highlight_source_line(line, offsets, theme):
    jeśli offsets jest Nic albo offsets[1] <= offsets[0]:
        zwróć _color(line, theme.source, theme)

    start, end = offsets
    parts = []
    jeśli line[:start]:
        parts.append(_color(line[:start], theme.source, theme))
    parts.append(_color(line[start:end], theme.source_highlight, theme))
    jeśli line[end:]:
        parts.append(_color(line[end:], theme.source, theme))
    zwróć "".join(parts)


definiuj _source_line(filename, location, lineno, theme):
    jeśli nie filename albo filename == "~" albo lineno <= 0:
        zwróć Nic
    line = linecache.getline(filename, lineno).removesuffix("\n")
    jeśli nie line:
        zwróć Nic

    offsets = _source_offsets(line, location, lineno)
    line, offsets = _trim_source_line(line, offsets)
    jeśli nie line:
        zwróć Nic
    zwróć _highlight_source_line(line, offsets, theme)


definiuj _section_header(
    *,
    pid,
    interpreter_id,
    thread_id,
    status,
    label,
    show_pid,
    show_interpreter,
    theme,
):
    subject = "Stack dump"
    jeśli show_pid oraz pid jest nie Nic:
        subject = f"{subject} for PID {pid}"
    jeśli thread_id jest nie Nic:
        subject = f"{subject}, thread {thread_id}"

    details = []
    jeśli show_interpreter oraz interpreter_id jest nie Nic:
        details.append(f"interpreter {interpreter_id}")
    jeśli label:
        details.append(label)
    jeśli status jest nie Nic:
        status_text = _status_text(status)
        jeśli status_text:
            details.append(status_text)

    suffix = "most recent call last"
    jeśli details:
        suffix = f"{'; '.join(details)}; {suffix}"
    zwróć _color(f"{subject} ({suffix}):", theme.header, theme)


definiuj format_stack_dump(stack_frames, *, pid=Nic, file=Nic, colorize=Nic):
    """Return a formatted one-shot stack dump."""
    jeśli file jest Nic:
        file = sys.stdout

    theme = _theme_for(file, colorize)
    lines = []
    sections = lista(_iter_dump_sections(stack_frames))
    jeśli nie sections:
        jeśli pid jest Nic:
            zwróć f"{_color('No Python stacks found', theme.warning, theme)}\n"
        zwróć f"{_color(f'No Python stacks found for PID {pid}', theme.warning, theme)}\n"

    interpreter_ids = {
        interpreter_id
        dla interpreter_id, _thread_id, _status, _frames, _label wewnątrz sections
        jeśli interpreter_id jest nie Nic
    }
    show_interpreter = długość(interpreter_ids) > 1

    dla section_index, (interpreter_id, thread_id, status, frames, label) wewnątrz wylicz(sections):
        jeśli section_index:
            lines.append("")
        lines.append(
            _section_header(
                pid=pid,
                interpreter_id=interpreter_id,
                thread_id=thread_id,
                status=status,
                label=label,
                show_pid=section_index == 0,
                show_interpreter=show_interpreter,
                theme=theme,
            )
        )

        jeśli nie frames:
            lines.append(_color("No Python frames", theme.warning, theme))
            kontynuuj

        dla frame wewnątrz odwróć(frames):
            lines.extend(_format_frame(frame, theme))

    zwróć "\n".join(lines) + "\n"


definiuj print_stack_dump(stack_frames, *, pid=Nic, file=Nic, colorize=Nic):
    """Pretty-print a one-shot stack dump."""
    jeśli file jest Nic:
        file = sys.stdout
    file.write(format_stack_dump(stack_frames, pid=pid, file=file, colorize=colorize))
