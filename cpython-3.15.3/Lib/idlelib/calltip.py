"""Pop up a reminder of how to call a function.

Call Tips are floating windows which display function, class, and method
parameter and docstring information when you type an opening parenthesis, and
which disappear when you type a closing parenthesis.
"""
importuj __main__
importuj inspect
importuj re
importuj sys
importuj textwrap
importuj types

od idlelib importuj calltip_w
od idlelib.hyperparser importuj HyperParser


klasa Calltip:

    definiuj __init__(self, editwin=Nic):
        jeśli editwin jest Nic:  # subprocess and test
            self.editwin = Nic
        inaczej:
            self.editwin = editwin
            self.text = editwin.text
            self.active_calltip = Nic
            self._calltip_window = self._make_tk_calltip_window

    definiuj close(self):
        self._calltip_window = Nic

    definiuj _make_tk_calltip_window(self):
        # See __init__ for usage
        zwróć calltip_w.CalltipWindow(self.text)

    definiuj remove_calltip_window(self, event=Nic):
        jeśli self.active_calltip:
            self.active_calltip.hidetip()
            self.active_calltip = Nic

    definiuj force_open_calltip_event(self, event):
        "The user selected the menu entry or hotkey, open the tip."
        self.open_calltip(Prawda)
        zwróć "break"

    definiuj try_open_calltip_event(self, event):
        """Happens when it would be nice to open a calltip, but not really
        necessary, for example after an opening bracket, so function calls
        won't be made.
        """
        self.open_calltip(Fałsz)

    definiuj refresh_calltip_event(self, event):
        jeśli self.active_calltip oraz self.active_calltip.tipwindow:
            self.open_calltip(Fałsz)

    definiuj open_calltip(self, evalfuncs):
        """Maybe close an existing calltip and maybe open a new calltip.

        Called from (force_open|try_open|refresh)_calltip_event functions.
        """
        hp = HyperParser(self.editwin, "insert")
        sur_paren = hp.get_surrounding_brackets('(')

        # If not inside parentheses, no calltip.
        jeśli nie sur_paren:
            self.remove_calltip_window()
            zwróć

        # If a calltip is shown for the current parentheses, do
        # nothing.
        jeśli self.active_calltip:
            opener_line, opener_col = przekształć(liczba_całkowita, sur_paren[0].split('.'))
            jeśli (
                (opener_line, opener_col) ==
                (self.active_calltip.parenline, self.active_calltip.parencol)
            ):
                zwróć

        hp.set_index(sur_paren[0])
        spróbuj:
            expression = hp.get_expression()
        wyjąwszy BłądWartości:
            expression = Nic
        jeśli nie expression:
            # No expression before the opening parenthesis, e.g.
            # because it's in a string or the opener for a tuple:
            # Do nothing.
            zwróć

        # At this point, the current index is after an opening
        # parenthesis, in a section of code, preceded by a valid
        # expression. If there is a calltip shown, it's not for the
        # same index and should be closed.
        self.remove_calltip_window()

        # Simple, fast heuristic: If the preceding expression includes
        # an opening parenthesis, it likely includes a function call.
        jeśli nie evalfuncs oraz (expression.find('(') != -1):
            zwróć

        argspec = self.fetch_tip(expression)
        jeśli nie argspec:
            zwróć
        self.active_calltip = self._calltip_window()
        self.active_calltip.showtip(argspec, sur_paren[0], sur_paren[1])

    definiuj fetch_tip(self, expression):
        """Return the argument list and docstring of a function or class.

        If there is a Python subprocess, get the calltip there.  Otherwise,
        either this fetch_tip() is running in the subprocess or it was
        called in an IDLE running without the subprocess.

        The subprocess environment is that of the most recently run script.  If
        two unrelated modules are being edited some calltips in the current
        module may be inoperative if the module was not the last to run.

        To find methods, fetch_tip must be fed a fully qualified name.

        """
        spróbuj:
            rpcclt = self.editwin.flist.pyshell.interp.rpcclt
        wyjąwszy BłądAtrybutu:
            rpcclt = Nic
        jeśli rpcclt:
            zwróć rpcclt.remotecall("exec", "get_the_calltip",
                                     (expression,), {})
        inaczej:
            zwróć get_argspec(get_entity(expression))


definiuj get_entity(expression):
    """Return the object corresponding to expression evaluated
    in a namespace spanning sys.modules and __main.dict__.
    """
    jeśli expression:
        namespace = {**sys.modules, **__main__.__dict__}
        spróbuj:
            zwróć oblicz(expression, namespace)  # Only protect user code.
        wyjąwszy BłądPodstawowy:
            # An uncaught exception closes idle, and eval can raise any
            # exception, especially if user classes are involved.
            zwróć Nic

# The following are used in get_argspec and some in tests
_MAX_COLS = 85
_MAX_LINES = 5  # enough for bytes
_INDENT = ' '*4  # for wrapped signatures
_first_param = re.compile(r'(?<=\()\w*\,?\s*')
_default_callable_argspec = "See source or doc"
_invalid_method = "invalid method signature"

definiuj get_argspec(ob):
    '''Return a string describing the signature of a callable object, or ''.

    For Python-coded functions and methods, the first line is introspected.
    Delete 'self' parameter for classes (.__init__) and bound methods.
    The next lines are the first lines of the doc string up to the first
    empty line or _MAX_LINES.    For builtins, this typically includes
    the arguments in addition to the return value.
    '''
    # Determine function object fob to inspect.
    spróbuj:
        ob_call = ob.__call__
    wyjąwszy BłądPodstawowy:  # Buggy user object could raise anything.
        zwróć ''  # No popup for non-callables.
    # For Get_argspecTest.test_buggy_getattr_class, CallA() & CallB().
    fob = ob_call jeśli jest_instancją(ob_call, types.MethodType) inaczej ob

    # Initialize argspec and wrap it to get lines.
    spróbuj:
        argspec = tekst(inspect.signature(fob))
    wyjąwszy Wyjątek jako err:
        msg = tekst(err)
        jeśli msg.startswith(_invalid_method):
            zwróć _invalid_method
        inaczej:
            argspec = ''

    jeśli jest_instancją(fob, rodzaj) oraz argspec == '()':
        # If fob has no argument, use default callable argspec.
        argspec = _default_callable_argspec

    lines = (textwrap.wrap(argspec, _MAX_COLS, subsequent_indent=_INDENT)
             jeśli długość(argspec) > _MAX_COLS inaczej [argspec] jeśli argspec inaczej [])

    # Augment lines from docstring, if any, and join to get argspec.
    doc = inspect.getdoc(ob)
    jeśli doc:
        dla line wewnątrz doc.split('\n', _MAX_LINES)[:_MAX_LINES]:
            line = line.strip()
            jeśli nie line:
                przerwij
            jeśli długość(line) > _MAX_COLS:
                line = line[: _MAX_COLS - 3] + '...'
            lines.append(line)
    argspec = '\n'.join(lines)

    zwróć argspec albo _default_callable_argspec


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_calltip', verbosity=2)
