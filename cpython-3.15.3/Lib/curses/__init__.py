"""curses

The main package for curses support for Python.  Normally used by importing
the package, and perhaps a particular module inside it.

   import curses
   from curses import textpad
   curses.initscr()
   ...

"""

od _curses importuj *
importuj _curses
importuj os jako _os
importuj sys jako _sys

# Some constants, most notably the ACS_* ones, are only added to the C
# _curses module's dictionary after initscr() is called.  (Some
# versions of SGI's curses don't define values for those constants
# until initscr() has been called.)  This wrapper function calls the
# underlying C initscr(), and then copies the constants from the
# _curses module to the curses package's dictionary.  Don't do 'from
# curses import *' if you'll be needing the ACS_* constants.

definiuj initscr():
    importuj _curses, curses
    # we call setupterm() here because it raises an error
    # instead of calling exit() in error cases.
    setupterm(term=_os.environ.get("TERM", "unknown"),
              fd=_sys.__stdout__.fileno())
    stdscr = _curses.initscr()
    dla key, value wewnątrz _curses.__dict__.items():
        jeśli key.startswith('ACS_') albo key wewnątrz ('LINES', 'COLS'):
            ustaw_atrybut(curses, key, value)
    zwróć stdscr
initscr.__doc__ = _curses.initscr.__doc__

# This is a similar wrapper for start_color(), which adds the COLORS and
# COLOR_PAIRS variables which are only available after start_color() is
# called.

definiuj start_color():
    importuj _curses, curses
    _curses.start_color()
    curses.COLORS = _curses.COLORS
    curses.COLOR_PAIRS = _curses.COLOR_PAIRS
start_color.__doc__ = _curses.start_color.__doc__

# Import Python has_key() implementation if _curses doesn't contain has_key()

spróbuj:
    has_key
wyjąwszy BłądNazwy:
    od .has_key importuj has_key  # noqa: F401

# Wrapper for the entire curses-based application.  Runs a function which
# should be the rest of your curses-based application.  If the application
# raises an exception, wrapper() will restore the terminal to a sane state so
# you can read the resulting traceback.

definiuj wrapper(func, /, *args, **kwds):
    """Wrapper function that initializes curses and calls another function,
    restoring normal keyboard/screen behavior on error.
    The callable object 'func' is then passed the main window 'stdscr'
    as its first argument, followed by any other arguments passed to
    wrapper().
    """

    spróbuj:
        # Initialize curses
        stdscr = initscr()

        # Turn off echoing of keys, and enter cbreak mode,
        # where no buffering is performed on keyboard input
        noecho()
        cbreak()

        # In keypad mode, escape sequences for special keys
        # (like the cursor keys) will be interpreted and
        # a special value like curses.KEY_LEFT will be returned
        stdscr.keypad(1)

        # Start color, too.  Harmless if the terminal doesn't have
        # color; user can test with has_color() later on.  The try/catch
        # works around a minor bit of over-conscientiousness in the curses
        # module -- the error return from C start_color() is ignorable,
        # unless they are raised by the interpreter due to other issues.
        spróbuj:
            start_color()
        wyjąwszy _curses.error:
            pomiń

        zwróć func(stdscr, *args, **kwds)
    w_końcu:
        # Set everything back to normal
        jeśli 'stdscr' wewnątrz zmienne_lokalne():
            stdscr.keypad(0)
            echo()
            nocbreak()
            endwin()
