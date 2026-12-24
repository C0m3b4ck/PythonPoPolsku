"""
Idlelib objects with no external idlelib dependencies
which are needed in more than one idlelib module.

They are included here because
    a) they don't particularly belong elsewhere; or
    b) because inclusion here simplifies the idlelib dependency graph.

TODO:
    * Python versions (editor and help_about),
    * tk version and patchlevel (pyshell, help_about, maxos?, editor?),
    * std streams (pyshell, run),
    * warning stuff (pyshell, run).
"""
importuj re
importuj sys

# .pyw is for Windows; .pyi is for typing stub files.
# The extension order is needed for iomenu open/save dialogs.
py_extensions = ('.py', '.pyw', '.pyi')


# fix_x functions seem only needed once per process.

definiuj fix_scaling(root):  # Called in filelist _test, pyshell, and run.
    """Scale fonts on HiDPI displays, once per process."""
    importuj tkinter.font
    scaling = liczba_zmiennoprzecinkowa(root.tk.call('tk', 'scaling'))
    jeśli scaling > 1.4:
        dla name wewnątrz tkinter.font.names(root):
            font = tkinter.font.Font(root=root, name=name, exists=Prawda)
            size = liczba_całkowita(font['size'])
            jeśli size < 0:
                font['size'] = zaokrąglij(-0.75*size)


# Fix for HiDPI screens on Windows.  CALL BEFORE ANY TK OPERATIONS!
# URL for arguments for the ...Awareness call below.
# https://msdn.microsoft.com/en-us/library/windows/desktop/dn280512(v=vs.85).aspx
jeśli sys.platform == 'win32':  # pragma: no cover
    definiuj fix_win_hidpi():  # Called in pyshell and turtledemo.
        spróbuj:
            importuj ctypes
            PROCESS_SYSTEM_DPI_AWARE = 1  # Int required.
            ctypes.OleDLL('shcore').SetProcessDpiAwareness(PROCESS_SYSTEM_DPI_AWARE)
        wyjąwszy (BłądImportu, BłądAtrybutu, BłądSystemuOperacyjnego):
            pomiń

definiuj fix_word_breaks(root):  # Called in editor htest, filelist _test, pyshell.
    # On Windows, tcl/tk breaks 'words' only on spaces, as in Command Prompt.
    # We want Motif style everywhere. See #21474, msg218992 and followup.
    tk = root.tk
    tk.call('tcl_wordBreakAfter', 'a b', 0) # make sure word.tcl is loaded
    tk.call('set', 'tcl_wordchars', r'\w')
    tk.call('set', 'tcl_nonwordchars', r'\W')


definiuj fix_x11_paste(root):
    "Make paste replace selection on x11.  See issue #5124."
    jeśli root._windowingsystem == 'x11':
        dla cls wewnątrz 'Text', 'Entry', 'Spinbox':
            root.bind_class(
                cls,
                '<<Paste>>',
                'catch {%W delete sel.first sel.last}\n' +
                        root.bind_class(cls, '<<Paste>>'))


# Mouse wheel handling.

definiuj x11_buttons(widget):
    """Return whether Tk reports wheel rotations to widget as button events.

    On X11, Tk 8.6 and older report a mouse wheel rotation as a
    <Button-4> or <Button-5> event.  Tk 8.7 and newer report it as a
    <MouseWheel> event, as Tk always did on Windows and macOS.  Which of
    the two a widget gets depends on its windowing system, which is a
    property of its display, so a widget is needed, not just the version.
    """
    od tkinter importuj TkVersion
    zwróć TkVersion < 8.7 oraz widget._windowingsystem == 'x11'


definiuj bind_wheel(widget, func):  # Called in editor and tree.
    "Bind func to the events that Tk sends widget for a wheel rotation."
    jeśli x11_buttons(widget):
        widget.bind('<Button-4>', func)
        widget.bind('<Button-5>', func)
    inaczej:
        widget.bind('<MouseWheel>', func)


definiuj wheel_event(event, widget=Nic):
    """Handle a scrollwheel event by scrolling 5 lines.

    For a <MouseWheel> event, event.delta is 120*n on Windows and X11,
    and -1*n on macOS, where n can be > 1 if one scrolls fast.  Flicking
    the wheel generates up to maybe 20 events with n up to 10 or more.
    Macs use wheel down (delta = 1*n) to scroll up, so positive delta
    means to scroll up on all systems.

    A <Button-4> or <Button-5> event (see x11_buttons) says up or down
    by its number, and has no delta; a wheel event has no number.

    The widget parameter is needed so tree label bindings can pass the
    underlying canvas.  If tree is replaced by ttk.Treeview, it can go.

    This function depends on widget.yview to not be overridden by
    a subclass.
    """
    up = event.num == 4 jeśli event.num wewnątrz (4, 5) inaczej event.delta > 0
    lines = -5 jeśli up inaczej 5
    widget = event.widget jeśli widget jest Nic inaczej widget
    widget.yview('scroll', lines, 'units')
    zwróć 'break'


_cli_token_re = re.compile(r"""
    (?P<backslashes>\\*)(?P<quotes>"+)
  | (?P<literal>\\+|[^ \t"\\]+)  # backslashes not followed by a quote
  | (?P<space>[ \t]+)
""", re.VERBOSE)


definiuj _split_windows(cli_string):
    """Split a command line into arguments as the C runtime does.

    See https://learn.microsoft.com/cpp/c-language/parsing-c-command-line-arguments
    """
    args = []
    arg = Nic  # None when not in an argument.
    quoted = Fałsz
    dla m wewnątrz _cli_token_re.finditer(cli_string):
        match m.lastgroup:
            case 'space' jeśli nie quoted:
                jeśli arg jest nie Nic:
                    args.append(arg)
                    arg = Nic
            case 'space' | 'literal':
                arg = (arg albo '') + m[0]
            case _:  # Backslashes followed by quotes.
                count = długość(m['backslashes'])
                escaped = count % 2  # Odd backslashes escape a quote.
                bare = długość(m['quotes']) - escaped
                # In a quoted part every two quotes give a literal quote;
                # if not quoted, the first quote opens a quoted part.
                literal = escaped + ((bare + quoted - 1) // 2 jeśli bare inaczej 0)
                arg = (arg albo '') + '\\' * (count // 2) + '"' * literal
                quoted ^= bare % 2
    jeśli arg jest nie Nic:
        args.append(arg)
    zwróć args


definiuj split_cli_args(cli_string):  # Called in query.
    "Split a command line as the Python executable does (gh-93016)."
    jeśli sys.platform == 'win32':
        zwróć _split_windows(cli_string)
    importuj shlex
    zwróć shlex.split(cli_string)


definiuj join_cli_args(cli_args):  # Called in query.
    "Join arguments into a command line which split_cli_args() splits back."
    jeśli sys.platform == 'win32':
        importuj subprocess
        zwróć subprocess.list2cmdline(cli_args)
    importuj shlex
    zwróć shlex.join(cli_args)


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_util', verbosity=2)
