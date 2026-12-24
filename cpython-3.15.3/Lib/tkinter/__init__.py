"""Wrapper functions for Tcl/Tk.

Tkinter provides classes which allow the display, positioning and
control of widgets. Toplevel widgets are Tk and Toplevel. Other
widgets are Frame, Label, Entry, Text, Canvas, Button, Radiobutton,
Checkbutton, Scale, Listbox, Scrollbar, OptionMenu, Spinbox,
LabelFrame and PanedWindow.

Properties of the widgets are specified with keyword arguments.
Keyword arguments have the same name as the corresponding options
under Tk.

Widgets are positioned with one of the geometry managers Place, Pack
or Grid. These managers can be called with methods place, pack, grid
available in every Widget.

Actions are bound to events by options (e.g. the command
keyword argument) or with the bind() method.

Example (Hello, World):
import tkinter
from tkinter.constants import *
tk = tkinter.Tk()
frame = tkinter.Frame(tk, relief=RIDGE, borderwidth=2)
frame.pack(fill=BOTH, expand=1)
label = tkinter.Label(frame, text="Hello, World")
label.pack(fill=X, expand=1)
button = tkinter.Button(frame, text="Exit", command=tk.destroy)
button.pack(side=BOTTOM)
tk.mainloop()
"""

importuj collections
importuj enum
importuj sys
importuj types

importuj _tkinter # If this fails your Python may not be configured for Tk
TclError = _tkinter.TclError
od tkinter.constants importuj *
importuj re

wantobjects = 1
_debug = Fałsz  # set to True to print executed Tcl/Tk commands

TkVersion = liczba_zmiennoprzecinkowa(_tkinter.TK_VERSION)
TclVersion = liczba_zmiennoprzecinkowa(_tkinter.TCL_VERSION)

READABLE = _tkinter.READABLE
WRITABLE = _tkinter.WRITABLE
EXCEPTION = _tkinter.EXCEPTION


_magic_re = re.compile(r'([\\{}])')
_space_re = re.compile(r'([\s])', re.ASCII)


definiuj _join(value):
    """Internal function."""
    zwróć ' '.join(przekształć(_stringify, value))


definiuj _stringify(value):
    """Internal function."""
    jeśli jest_instancją(value, (lista, krotka)):
        jeśli długość(value) == 1:
            value = _stringify(value[0])
            jeśli _magic_re.search(value):
                value = '{%s}' % value
        inaczej:
            value = '{%s}' % _join(value)
    inaczej:
        jeśli jest_instancją(value, bajty):
            value = tekst(value, 'latin1')
        inaczej:
            value = tekst(value)
        jeśli nie value:
            value = '{}'
        albo_jeśli _magic_re.search(value):
            # add '\' before special characters and spaces
            value = _magic_re.sub(r'\\\1', value)
            value = value.replace('\n', r'\n')
            value = _space_re.sub(r'\\\1', value)
            jeśli value[0] == '"':
                value = '\\' + value
        albo_jeśli value[0] == '"' albo _space_re.search(value):
            value = '{%s}' % value
    zwróć value


definiuj _flatten(seq):
    """Internal function."""
    res = ()
    dla item wewnątrz seq:
        jeśli jest_instancją(item, (krotka, lista)):
            res = res + _flatten(item)
        albo_jeśli item jest nie Nic:
            res = res + (item,)
    zwróć res


spróbuj: _flatten = _tkinter._flatten
wyjąwszy BłądAtrybutu: pomiń


definiuj _cnfmerge(cnfs):
    """Internal function."""
    jeśli jest_instancją(cnfs, słownik):
        zwróć cnfs
    albo_jeśli jest_instancją(cnfs, (rodzaj(Nic), tekst)):
        zwróć cnfs
    inaczej:
        cnf = {}
        dla c wewnątrz _flatten(cnfs):
            spróbuj:
                cnf.update(c)
            wyjąwszy (BłądAtrybutu, BłądTypu) jako msg:
                wyświetl("_cnfmerge: fallback due to:", msg)
                dla k, v wewnątrz c.items():
                    cnf[k] = v
        zwróć cnf


spróbuj: _cnfmerge = _tkinter._cnfmerge
wyjąwszy BłądAtrybutu: pomiń


definiuj _splitdict(tk, v, cut_minus=Prawda, conv=Nic):
    """Return a properly formatted dict built from Tcl list pairs.

    If cut_minus is True, the supposed '-' prefix will be removed from
    keys. If conv is specified, it is used to convert values.

    Tcl list is expected to contain an even number of elements.
    """
    t = tk.splitlist(v)
    jeśli długość(t) % 2:
        podnieś BłądWykonania('oczekiwano, że lista Tcl reprezentująca słownik będzie zawierała parzystą liczbę elementów')
    it = iterator(t)
    dict = {}
    dla key, value wewnątrz spakuj(it, it):
        key = tekst(key)
        jeśli cut_minus oraz key[0] == '-':
            key = key[1:]
        jeśli conv:
            value = conv(value)
        dict[key] = value
    zwróć dict

klasa _VersionInfoType(collections.namedtuple('_VersionInfoType',
        ('major', 'minor', 'micro', 'releaselevel', 'serial'))):
    definiuj __str__(self):
        jeśli self.releaselevel == 'final':
            zwróć f'{self.major}.{self.minor}.{self.micro}'
        inaczej:
            zwróć f'{self.major}.{self.minor}{self.releaselevel[0]}{self.serial}'

definiuj _parse_version(version):
    importuj re
    m = re.fullmatch(r'(\d+)\.(\d+)([ab.])(\d+)', version)
    major, minor, releaselevel, serial = m.groups()
    major, minor, serial = liczba_całkowita(major), liczba_całkowita(minor), liczba_całkowita(serial)
    jeśli releaselevel == '.':
        micro = serial
        serial = 0
        releaselevel = 'final'
    inaczej:
        micro = 0
        releaselevel = {'a': 'alpha', 'b': 'beta'}[releaselevel]
    zwróć _VersionInfoType(major, minor, micro, releaselevel, serial)


@enum._simple_enum(enum.StrEnum)
klasa EventType:
    KeyPress = '2'
    Key = KeyPress
    KeyRelease = '3'
    ButtonPress = '4'
    Button = ButtonPress
    ButtonRelease = '5'
    Motion = '6'
    Enter = '7'
    Leave = '8'
    FocusIn = '9'
    FocusOut = '10'
    Keymap = '11'           # undocumented
    Expose = '12'
    GraphicsExpose = '13'   # undocumented
    NoExpose = '14'         # undocumented
    Visibility = '15'
    Create = '16'
    Destroy = '17'
    Unmap = '18'
    Map = '19'
    MapRequest = '20'
    Reparent = '21'
    Configure = '22'
    ConfigureRequest = '23'
    Gravity = '24'
    ResizeRequest = '25'
    Circulate = '26'
    CirculateRequest = '27'
    Property = '28'
    SelectionClear = '29'   # undocumented
    SelectionRequest = '30' # undocumented
    Selection = '31'        # undocumented
    Colormap = '32'
    ClientMessage = '33'    # undocumented
    Mapping = '34'          # undocumented
    VirtualEvent = '35'     # undocumented
    Activate = '36'
    Deactivate = '37'
    MouseWheel = '38'


klasa Event:
    """Container for the properties of an event.

    Instances of this type are generated if one of the following events occurs:

    KeyPress, KeyRelease - for keyboard events
    ButtonPress, ButtonRelease, Motion, Enter, Leave, MouseWheel - for mouse events
    Visibility, Unmap, Map, Expose, FocusIn, FocusOut, Circulate,
    Colormap, Gravity, Reparent, Property, Destroy, Activate,
    Deactivate - for window events.

    If a callback function for one of these events is registered
    using bind, bind_all, bind_class, or tag_bind, the callback is
    called with an Event as first argument. It will have the
    following attributes (in braces are the event types for which
    the attribute is valid):

        serial - serial number of event
    num - mouse button pressed (ButtonPress, ButtonRelease)
    focus - whether the window has the focus (Enter, Leave)
    height - height of the exposed window (Configure, Expose)
    width - width of the exposed window (Configure, Expose)
    keycode - keycode of the pressed key (KeyPress, KeyRelease)
    state - state of the event as a number (ButtonPress, ButtonRelease,
                            Enter, KeyPress, KeyRelease,
                            Leave, Motion)
    state - state as a string (Visibility)
    time - when the event occurred
    x - x-position of the mouse
    y - y-position of the mouse
    x_root - x-position of the mouse on the screen
             (ButtonPress, ButtonRelease, KeyPress, KeyRelease, Motion)
    y_root - y-position of the mouse on the screen
             (ButtonPress, ButtonRelease, KeyPress, KeyRelease, Motion)
    char - pressed character (KeyPress, KeyRelease)
    send_event - see X/Windows documentation
    keysym - keysym of the event as a string (KeyPress, KeyRelease)
    keysym_num - keysym of the event as a number (KeyPress, KeyRelease)
    type - type of the event as a number
    widget - widget in which the event occurred
    delta - delta of wheel movement (MouseWheel)
    detail - certain fixed strings (see Tcl/Tk documentation)
             (Enter, Leave, FocusIn, FocusOut, ConfigureRequest)
    user_data - data string which was passed to event_generate() or empty
                string (VirtualEvent)
    """

    definiuj __repr__(self):
        attrs = {k: v dla k, v wewnątrz self.__dict__.items() jeśli v != '??'}
        jeśli nie self.char:
            usuń attrs['char']
        albo_jeśli self.char != '??':
            attrs['char'] = reprezentacja(self.char)
        jeśli nie pobierz_atrybut(self, 'send_event', Prawda):
            usuń attrs['send_event']
        jeśli self.state == 0:
            usuń attrs['state']
        albo_jeśli jest_instancją(self.state, liczba_całkowita):
            state = self.state
            mods = ('Shift', 'Lock', 'Control',
                    'Mod1', 'Mod2', 'Mod3', 'Mod4', 'Mod5',
                    'Button1', 'Button2', 'Button3', 'Button4', 'Button5')
            s = []
            dla i, n wewnątrz wylicz(mods):
                jeśli state & (1 << i):
                    s.append(n)
            state = state & ~((1<< długość(mods)) - 1)
            jeśli state albo nie s:
                s.append(szesnastkowo(state))
            attrs['state'] = '|'.join(s)
        jeśli self.delta == 0:
            usuń attrs['delta']
        # widget usually is known
        # serial and time are not very interesting
        # keysym_num duplicates keysym
        # x_root and y_root mostly duplicate x and y
        keys = ('send_event',
                'state', 'keysym', 'keycode', 'char',
                'num', 'delta', 'focus',
                'x', 'y', 'width', 'height')
        zwróć '<%s event%s>' % (
            pobierz_atrybut(self.type, 'name', self.type),
            ''.join(' %s=%s' % (k, attrs[k]) dla k wewnątrz keys jeśli k wewnątrz attrs)
        )

    __class_getitem__ = metoda_klasowa(types.GenericAlias)


_support_default_root = Prawda
_default_root = Nic


definiuj NoDefaultRoot():
    """Inhibit setting of default root window.

    Call this function to inhibit that the first instance of
    Tk is used for windows without an explicit parent window.
    """
    globalnie _support_default_root, _default_root
    _support_default_root = Fałsz
    # Delete, so any use of _default_root will immediately raise an exception.
    # Rebind before deletion, so repeated calls will not fail.
    _default_root = Nic
    usuń _default_root


definiuj _get_default_root(what=Nic):
    jeśli nie _support_default_root:
        podnieś BłądWykonania("nie podano mastera, a tkinter jest skonfigurowany bez obsługi domyślnego roota")
    jeśli _default_root jest Nic:
        jeśli what:
            podnieś BłądWykonania(f"Za wcześnie na {what}: brak domyślnego okna głównego")
        root = Tk()
        zapewnij _default_root jest root
    zwróć _default_root


definiuj _get_temp_root():
    globalnie _support_default_root
    jeśli nie _support_default_root:
        podnieś BłądWykonania("nie podano mastera, a tkinter jest skonfigurowany bez obsługi domyślnego roota")
    root = _default_root
    jeśli root jest Nic:
        zapewnij _support_default_root
        _support_default_root = Fałsz
        root = Tk()
        _support_default_root = Prawda
        zapewnij _default_root jest Nic
        root.withdraw()
        root._temporary = Prawda
    zwróć root


definiuj _destroy_temp_root(master):
    jeśli pobierz_atrybut(master, '_temporary', Fałsz):
        spróbuj:
            master.destroy()
        wyjąwszy TclError:
            pomiń


definiuj _tkerror(err):
    """Internal function."""
    pomiń


definiuj _exit(code=0):
    """Internal function. Calling it will raise the exception SystemExit."""
    spróbuj:
        code = liczba_całkowita(code)
    wyjąwszy BłądWartości:
        pomiń
    podnieś WyjścieSystemowe(code)


_varnum = 0


klasa Variable:
    """Class to define value holders for e.g. buttons.

    Subclasses StringVar, IntVar, DoubleVar, BooleanVar are specializations
    that constrain the type of the value returned from get()."""
    _default = ""
    _tk = Nic
    _tclCommands = Nic

    definiuj __init__(self, master=Nic, value=Nic, name=Nic):
        """Construct a variable

        MASTER can be given as master widget.
        VALUE is an optional value (defaults to "")
        NAME is an optional Tcl name (defaults to PY_VARnum).

        If NAME matches an existing variable and VALUE is omitted
        then the existing value is retained.
        """
        # check for type of NAME parameter to override weird error message
        # raised from Modules/_tkinter.c:SetVar like:
        # TypeError: setvar() takes exactly 3 arguments (2 given)
        jeśli name jest nie Nic oraz nie jest_instancją(name, tekst):
            podnieś BłądTypu("name musi być tekstem")
        globalnie _varnum
        jeśli master jest Nic:
            master = _get_default_root('create variable')
        self._root = master._root()
        self._tk = master.tk
        jeśli name:
            self._name = name
        inaczej:
            self._name = 'PY_VAR' + reprezentacja(_varnum)
            _varnum += 1
        jeśli value jest nie Nic:
            self.initialize(value)
        albo_jeśli nie self._tk.getboolean(self._tk.call("info", "exists", self._name)):
            self.initialize(self._default)

    definiuj __del__(self):
        """Unset the variable in Tcl."""
        jeśli self._tk jest Nic:
            zwróć
        jeśli self._tk.getboolean(self._tk.call("info", "exists", self._name)):
            self._tk.globalunsetvar(self._name)
        jeśli self._tclCommands jest nie Nic:
            dla name wewnątrz self._tclCommands:
                self._tk.deletecommand(name)
            self._tclCommands = Nic

    definiuj __str__(self):
        """Return the name of the variable in Tcl."""
        zwróć self._name

    definiuj set(self, value):
        """Set the variable to VALUE."""
        zwróć self._tk.globalsetvar(self._name, value)

    initialize = set

    definiuj get(self):
        """Return value of variable."""
        zwróć self._tk.globalgetvar(self._name)

    definiuj _register(self, callback):
        f = CallWrapper(callback, Nic, self._root).__call__
        cbname = reprezentacja(identyfikator(f))
        spróbuj:
            callback = callback.__func__
        wyjąwszy BłądAtrybutu:
            pomiń
        spróbuj:
            cbname = cbname + callback.__name__
        wyjąwszy BłądAtrybutu:
            pomiń
        self._tk.createcommand(cbname, f)
        jeśli self._tclCommands jest Nic:
            self._tclCommands = []
        self._tclCommands.append(cbname)
        zwróć cbname

    definiuj trace_add(self, mode, callback):
        """Define a trace callback for the variable.

        Mode is one of "read", "write", "unset", or a list or tuple of
        such strings.
        Callback must be a function which is called when the variable is
        read, written or unset.

        Return the name of the callback.
        """
        cbname = self._register(callback)
        self._tk.call('trace', 'add', 'variable',
                      self._name, mode, (cbname,))
        zwróć cbname

    definiuj trace_remove(self, mode, cbname):
        """Delete the trace callback for a variable.

        Mode is one of "read", "write", "unset" or a list or tuple of
        such strings.  Must be same as were specified in trace_add().
        cbname is the name of the callback returned from trace_add().
        """
        self._tk.call('trace', 'remove', 'variable',
                      self._name, mode, cbname)
        dla m, ca wewnątrz self.trace_info():
            jeśli self._tk.splitlist(ca)[0] == cbname:
                przerwij
        inaczej:
            self._tk.deletecommand(cbname)
            spróbuj:
                self._tclCommands.remove(cbname)
            wyjąwszy BłądWartości:
                pomiń

    definiuj trace_info(self):
        """Return all trace callback information."""
        splitlist = self._tk.splitlist
        zwróć [(splitlist(k), v) dla k, v wewnątrz przekształć(splitlist,
            splitlist(self._tk.call('trace', 'info', 'variable', self._name)))]

    definiuj trace_variable(self, mode, callback):
        """Define a trace callback for the variable.

        MODE is one of "r", "w", "u" for read, write, undefine.
        CALLBACK must be a function which is called when
        the variable is read, written or undefined.

        Return the name of the callback.

        This deprecated method wraps a deprecated Tcl method removed
        in Tcl 9.0 and will be removed in Python 3.17.  Use trace_add()
        instead.
        """
        importuj warnings
        warnings.warn(
                "trace_variable() is deprecated and will be removed in Python "
                "3.17; use trace_add() instead.  It is not supported with "
                "Tcl 9.",
                OstrzeżeniePrzestarzenia, stacklevel=2)
        cbname = self._register(callback)
        self._tk.call("trace", "variable", self._name, mode, cbname)
        zwróć cbname

    trace = trace_variable

    definiuj trace_vdelete(self, mode, cbname):
        """Delete the trace callback for a variable.

        MODE is one of "r", "w", "u" for read, write, undefine.
        CBNAME is the name of the callback returned from trace_variable or trace.

        This deprecated method wraps a deprecated Tcl method removed
        in Tcl 9.0 and will be removed in Python 3.17.  Use trace_remove()
        instead.
        """
        importuj warnings
        warnings.warn(
                "trace_vdelete() is deprecated and will be removed in Python "
                "3.17; use trace_remove() instead.  It is not supported with "
                "Tcl 9.",
                OstrzeżeniePrzestarzenia, stacklevel=2)
        self._tk.call("trace", "vdelete", self._name, mode, cbname)
        cbname = self._tk.splitlist(cbname)[0]
        dla m, ca wewnątrz self.trace_info():
            jeśli self._tk.splitlist(ca)[0] == cbname:
                przerwij
        inaczej:
            self._tk.deletecommand(cbname)
            spróbuj:
                self._tclCommands.remove(cbname)
            wyjąwszy BłądWartości:
                pomiń

    definiuj trace_vinfo(self):
        """Return all trace callback information.

        This deprecated method wraps a deprecated Tcl method removed
        in Tcl 9.0 and will be removed in Python 3.17.  Use trace_info()
        instead.
        """
        importuj warnings
        warnings.warn(
                "trace_vinfo() is deprecated and will be removed in Python "
                "3.17; use trace_info() instead.  It is not supported with "
                "Tcl 9.",
                OstrzeżeniePrzestarzenia, stacklevel=2)
        zwróć [self._tk.splitlist(x) dla x wewnątrz self._tk.splitlist(
            self._tk.call("trace", "vinfo", self._name))]

    definiuj __eq__(self, other):
        jeśli nie jest_instancją(other, Variable):
            zwróć Niezaimplementowane
        zwróć (self._name == other._name
                oraz self.__class__.__name__ == other.__class__.__name__
                oraz self._tk == other._tk)


klasa StringVar(Variable):
    """Value holder for strings variables."""
    _default = ""

    definiuj __init__(self, master=Nic, value=Nic, name=Nic):
        """Construct a string variable.

        MASTER can be given as master widget.
        VALUE is an optional value (defaults to "")
        NAME is an optional Tcl name (defaults to PY_VARnum).

        If NAME matches an existing variable and VALUE is omitted
        then the existing value is retained.
        """
        Variable.__init__(self, master, value, name)

    definiuj get(self):
        """Return value of variable as string."""
        value = self._tk.globalgetvar(self._name)
        jeśli jest_instancją(value, tekst):
            zwróć value
        zwróć tekst(value)


klasa IntVar(Variable):
    """Value holder for integer variables."""
    _default = 0

    definiuj __init__(self, master=Nic, value=Nic, name=Nic):
        """Construct an integer variable.

        MASTER can be given as master widget.
        VALUE is an optional value (defaults to 0)
        NAME is an optional Tcl name (defaults to PY_VARnum).

        If NAME matches an existing variable and VALUE is omitted
        then the existing value is retained.
        """
        Variable.__init__(self, master, value, name)

    definiuj get(self):
        """Return the value of the variable as an integer."""
        value = self._tk.globalgetvar(self._name)
        spróbuj:
            zwróć self._tk.getint(value)
        wyjąwszy (BłądTypu, TclError):
            zwróć liczba_całkowita(self._tk.getdouble(value))


klasa DoubleVar(Variable):
    """Value holder for float variables."""
    _default = 0.0

    definiuj __init__(self, master=Nic, value=Nic, name=Nic):
        """Construct a float variable.

        MASTER can be given as master widget.
        VALUE is an optional value (defaults to 0.0)
        NAME is an optional Tcl name (defaults to PY_VARnum).

        If NAME matches an existing variable and VALUE is omitted
        then the existing value is retained.
        """
        Variable.__init__(self, master, value, name)

    definiuj get(self):
        """Return the value of the variable as a float."""
        zwróć self._tk.getdouble(self._tk.globalgetvar(self._name))


klasa BooleanVar(Variable):
    """Value holder for boolean variables."""
    _default = Fałsz

    definiuj __init__(self, master=Nic, value=Nic, name=Nic):
        """Construct a boolean variable.

        MASTER can be given as master widget.
        VALUE is an optional value (defaults to False)
        NAME is an optional Tcl name (defaults to PY_VARnum).

        If NAME matches an existing variable and VALUE is omitted
        then the existing value is retained.
        """
        Variable.__init__(self, master, value, name)

    definiuj set(self, value):
        """Set the variable to VALUE."""
        zwróć self._tk.globalsetvar(self._name, self._tk.getboolean(value))

    initialize = set

    definiuj get(self):
        """Return the value of the variable as a bool."""
        spróbuj:
            zwróć self._tk.getboolean(self._tk.globalgetvar(self._name))
        wyjąwszy TclError:
            podnieś BłądWartości("nieprawidłowy literał dla getboolean()")


definiuj mainloop(n=0):
    """Run the main loop of Tcl."""
    _get_default_root('run the main loop').tk.mainloop(n)


getint = liczba_całkowita

getdouble = liczba_zmiennoprzecinkowa


definiuj getboolean(s):
    """Convert Tcl object to True or False."""
    spróbuj:
        zwróć _get_default_root('use getboolean()').tk.getboolean(s)
    wyjąwszy TclError:
        podnieś BłądWartości("nieprawidłowy literał dla getboolean()")


# Methods defined on both toplevel and interior widgets

klasa Misc:
    """Internal class.

    Base class which defines methods common for interior widgets."""

    # used for generating child widget names
    _last_child_ids = Nic

    # XXX font command?
    _tclCommands = Nic

    definiuj destroy(self):
        """Internal function.

        Delete all Tcl commands created for
        this widget in the Tcl interpreter."""
        jeśli self._tclCommands jest nie Nic:
            dla name wewnątrz self._tclCommands:
                self.tk.deletecommand(name)
            self._tclCommands = Nic

    definiuj deletecommand(self, name):
        """Internal function.

        Delete the Tcl command provided in NAME."""
        self.tk.deletecommand(name)
        spróbuj:
            self._tclCommands.remove(name)
        wyjąwszy BłądWartości:
            pomiń

    definiuj tk_strictMotif(self, boolean=Nic):
        """Set Tcl internal variable, whether the look and feel
        should adhere to Motif.

        A parameter of 1 means adhere to Motif (e.g. no color
        change if mouse passes over slider).
        Returns the set value."""
        zwróć self.tk.getboolean(self.tk.call(
            'set', 'tk_strictMotif', boolean))

    definiuj tk_bisque(self):
        """Change the color scheme to light brown as used in Tk 3.6 and before."""
        self.tk.call('tk_bisque')

    definiuj tk_setPalette(self, *args, **kw):
        """Set a new color scheme for all widget elements.

        A single color as argument will cause that all colors of Tk
        widget elements are derived from this.
        Alternatively several keyword parameters and its associated
        colors can be given. The following keywords are valid:
        activeBackground, foreground, selectColor,
        activeForeground, highlightBackground, selectBackground,
        background, highlightColor, selectForeground,
        disabledForeground, insertBackground, troughColor."""
        self.tk.call(('tk_setPalette',)
              + _flatten(args) + _flatten(lista(kw.items())))

    definiuj wait_variable(self, name='PY_VAR'):
        """Wait until the variable is modified.

        A parameter of type IntVar, StringVar, DoubleVar or
        BooleanVar must be given."""
        self.tk.call('tkwait', 'variable', name)
    waitvar = wait_variable # XXX b/w compat

    definiuj wait_window(self, window=Nic):
        """Wait until a WIDGET is destroyed.

        If no parameter is given self is used."""
        jeśli window jest Nic:
            window = self
        self.tk.call('tkwait', 'window', window._w)

    definiuj wait_visibility(self, window=Nic):
        """Wait until the visibility of a WIDGET changes
        (e.g. it appears).

        If no parameter is given self is used."""
        jeśli window jest Nic:
            window = self
        self.tk.call('tkwait', 'visibility', window._w)

    definiuj setvar(self, name='PY_VAR', value='1'):
        """Set Tcl variable NAME to VALUE."""
        self.tk.setvar(name, value)

    definiuj getvar(self, name='PY_VAR'):
        """Return value of Tcl variable NAME."""
        zwróć self.tk.getvar(name)

    definiuj getint(self, s):
        spróbuj:
            zwróć self.tk.getint(s)
        wyjąwszy TclError jako exc:
            podnieś BłądWartości(tekst(exc))

    definiuj getdouble(self, s):
        spróbuj:
            zwróć self.tk.getdouble(s)
        wyjąwszy TclError jako exc:
            podnieś BłądWartości(tekst(exc))

    definiuj getboolean(self, s):
        """Return a boolean value for Tcl boolean values true and false given as parameter."""
        spróbuj:
            zwróć self.tk.getboolean(s)
        wyjąwszy TclError:
            podnieś BłądWartości("nieprawidłowy literał dla getboolean()")

    definiuj focus_set(self):
        """Direct input focus to this widget.

        If the application currently does not have the focus
        this widget will get the focus if the application gets
        the focus through the window manager."""
        self.tk.call('focus', self._w)
    focus = focus_set # XXX b/w compat?

    definiuj focus_force(self):
        """Direct input focus to this widget even if the
        application does not have the focus. Use with
        caution!"""
        self.tk.call('focus', '-force', self._w)

    definiuj focus_get(self):
        """Return the widget which has currently the focus in the
        application.

        Use focus_displayof to allow working with several
        displays. Return None if application does not have
        the focus."""
        name = self.tk.call('focus')
        jeśli name == 'none' albo nie name: zwróć Nic
        spróbuj:
            zwróć self._nametowidget(name)
        wyjąwszy BłądKlucza:
            zwróć Nic

    definiuj focus_displayof(self):
        """Return the widget which has currently the focus on the
        display where this widget is located.

        Return None if the application does not have the focus."""
        name = self.tk.call('focus', '-displayof', self._w)
        jeśli name == 'none' albo nie name: zwróć Nic
        spróbuj:
            zwróć self._nametowidget(name)
        wyjąwszy BłądKlucza:
            zwróć Nic

    definiuj focus_lastfor(self):
        """Return the widget which would have the focus if top level
        for this widget gets the focus from the window manager."""
        name = self.tk.call('focus', '-lastfor', self._w)
        jeśli name == 'none' albo nie name: zwróć Nic
        spróbuj:
            zwróć self._nametowidget(name)
        wyjąwszy BłądKlucza:
            zwróć Nic

    definiuj tk_focusFollowsMouse(self):
        """The widget under mouse will get automatically focus. Can not
        be disabled easily."""
        self.tk.call('tk_focusFollowsMouse')

    definiuj tk_focusNext(self):
        """Return the next widget in the focus order which follows
        widget which has currently the focus.

        The focus order first goes to the next child, then to
        the children of the child recursively and then to the
        next sibling which is higher in the stacking order.  A
        widget is omitted if it has the takefocus option set
        to 0."""
        name = self.tk.call('tk_focusNext', self._w)
        jeśli nie name: zwróć Nic
        zwróć self._nametowidget(name)

    definiuj tk_focusPrev(self):
        """Return previous widget in the focus order. See tk_focusNext for details."""
        name = self.tk.call('tk_focusPrev', self._w)
        jeśli nie name: zwróć Nic
        zwróć self._nametowidget(name)

    definiuj after(self, ms, func=Nic, *args, **kw):
        """Call function once after given time.

        MS specifies the time in milliseconds. FUNC gives the
        function which shall be called. Additional parameters
        are given as parameters to the function call.  Return
        identifier to cancel scheduling with after_cancel."""
        jeśli func jest Nic:
            # I'd rather use time.sleep(ms*0.001)
            self.tk.call('after', ms)
            zwróć Nic
        inaczej:
            definiuj callit():
                spróbuj:
                    func(*args, **kw)
                w_końcu:
                    spróbuj:
                        self.deletecommand(name)
                    wyjąwszy TclError:
                        pomiń
            spróbuj:
                callit.__name__ = func.__name__
            wyjąwszy BłądAtrybutu:
                # Required for callable classes (bpo-44404)
                callit.__name__ = rodzaj(func).__name__
            name = self._register(callit)
            zwróć self.tk.call('after', ms, name)

    definiuj after_idle(self, func, *args, **kw):
        """Call FUNC once if the Tcl main loop has no event to
        process.

        Return an identifier to cancel the scheduling with
        after_cancel."""
        zwróć self.after('idle', func, *args, **kw)

    definiuj after_cancel(self, id):
        """Cancel scheduling of function identified with ID.

        Identifier returned by after or after_idle must be
        given as first parameter.
        """
        jeśli nie id:
            podnieś BłądWartości('id musi być prawidłowym identyfikatorem zwróconym przez after lub after_idle')
        spróbuj:
            data = self.tk.call('after', 'info', id)
            script = self.tk.splitlist(data)[0]
            self.deletecommand(script)
        wyjąwszy TclError:
            pomiń
        self.tk.call('after', 'cancel', id)

    definiuj after_info(self, id=Nic):
        """Return information about existing event handlers.

        With no argument, return a tuple of the identifiers for all existing
        event handlers created by the after and after_idle commands for this
        interpreter.  If id is supplied, it specifies an existing handler; id
        must have been the return value from some previous call to after or
        after_idle and it must not have triggered yet or been canceled. If the
        id doesn't exist, a TclError is raised.  Otherwise, the return value is
        a tuple containing (script, type) where script is a reference to the
        function to be called by the event handler and type is either 'idle'
        or 'timer' to indicate what kind of event handler it is.
        """
        zwróć self.tk.splitlist(self.tk.call('after', 'info', id))

    definiuj bell(self, displayof=0):
        """Ring a display's bell."""
        self.tk.call(('bell',) + self._displayof(displayof))

    definiuj tk_busy_cget(self, option):
        """Return the value of busy configuration option.

        The widget must have been previously made busy by
        tk_busy_hold().  Option may have any of the values accepted by
        tk_busy_hold().
        """
        zwróć self.tk.call('tk', 'busy', 'cget', self._w, '-'+option)
    busy_cget = tk_busy_cget

    definiuj tk_busy_configure(self, cnf=Nic, **kw):
        """Query or modify the busy configuration options.

        The widget must have been previously made busy by
        tk_busy_hold().  Options may have any of the values accepted by
        tk_busy_hold().

        Please note that the option database is referenced by the widget
        name or class.  For example, if a Frame widget with name "frame"
        is to be made busy, the busy cursor can be specified for it by
        either call:

            w.option_add('*frame.busyCursor', 'gumby')
            w.option_add('*Frame.BusyCursor', 'gumby')
        """
        jeśli kw:
            cnf = _cnfmerge((cnf, kw))
        albo_jeśli cnf:
            cnf = _cnfmerge(cnf)
        jeśli cnf jest Nic:
            zwróć self._getconfigure(
                        'tk', 'busy', 'configure', self._w)
        jeśli jest_instancją(cnf, tekst):
            zwróć self._getconfigure1(
                        'tk', 'busy', 'configure', self._w, '-'+cnf)
        self.tk.call('tk', 'busy', 'configure', self._w, *self._options(cnf))
    busy_config = busy_configure = tk_busy_config = tk_busy_configure

    definiuj tk_busy_current(self, pattern=Nic):
        """Return a list of widgets that are currently busy.

        If a pattern is given, only busy widgets whose path names match
        a pattern are returned.
        """
        zwróć [self._nametowidget(x) dla x wewnątrz
                self.tk.splitlist(self.tk.call(
                   'tk', 'busy', 'current', pattern))]
    busy_current = tk_busy_current

    definiuj tk_busy_forget(self):
        """Make this widget no longer busy.

        User events will again be received by the widget.
        """
        self.tk.call('tk', 'busy', 'forget', self._w)
    busy_forget = tk_busy_forget

    definiuj tk_busy_hold(self, **kw):
        """Make this widget appear busy.

        The specified widget and its descendants will be blocked from
        user interactions.  Normally update() should be called
        immediately afterward to insure that the hold operation is in
        effect before the application starts its processing.

        The only supported configuration option is:

            cursor: the cursor to be displayed when the widget is made
                    busy.
        """
        self.tk.call('tk', 'busy', 'hold', self._w, *self._options(kw))
    busy = busy_hold = tk_busy = tk_busy_hold

    definiuj tk_busy_status(self):
        """Return True if the widget is busy, False otherwise."""
        zwróć self.tk.getboolean(self.tk.call(
                'tk', 'busy', 'status', self._w))
    busy_status = tk_busy_status

    # Clipboard handling:
    definiuj clipboard_get(self, **kw):
        """Retrieve data from the clipboard on window's display.

        The window keyword defaults to the root window of the Tkinter
        application.

        The type keyword specifies the form in which the data is
        to be returned and should be an atom name such as STRING
        or FILE_NAME.  Type defaults to STRING, except on X11, where the default
        is to try UTF8_STRING and fall back to STRING.

        This command is equivalent to:

        selection_get(CLIPBOARD)
        """
        jeśli 'type' nie wewnątrz kw oraz self._windowingsystem == 'x11':
            spróbuj:
                kw['type'] = 'UTF8_STRING'
                zwróć self.tk.call(('clipboard', 'get') + self._options(kw))
            wyjąwszy TclError:
                usuń kw['type']
        zwróć self.tk.call(('clipboard', 'get') + self._options(kw))

    definiuj clipboard_clear(self, **kw):
        """Clear the data in the Tk clipboard.

        A widget specified for the optional displayof keyword
        argument specifies the target display."""
        jeśli 'displayof' nie wewnątrz kw: kw['displayof'] = self._w
        self.tk.call(('clipboard', 'clear') + self._options(kw))

    definiuj clipboard_append(self, string, **kw):
        """Append STRING to the Tk clipboard.

        A widget specified at the optional displayof keyword
        argument specifies the target display. The clipboard
        can be retrieved with selection_get."""
        jeśli 'displayof' nie wewnątrz kw: kw['displayof'] = self._w
        self.tk.call(('clipboard', 'append') + self._options(kw)
              + ('--', string))
    # XXX grab current w/o window argument

    definiuj grab_current(self):
        """Return widget which has currently the grab in this application
        or None."""
        name = self.tk.call('grab', 'current', self._w)
        jeśli nie name: zwróć Nic
        zwróć self._nametowidget(name)

    definiuj grab_release(self):
        """Release grab for this widget if currently set."""
        self.tk.call('grab', 'release', self._w)

    definiuj grab_set(self):
        """Set grab for this widget.

        A grab directs all events to this and descendant
        widgets in the application."""
        self.tk.call('grab', 'set', self._w)

    definiuj grab_set_global(self):
        """Set global grab for this widget.

        A global grab directs all events to this and
        descendant widgets on the display. Use with caution -
        other applications do not get events anymore."""
        self.tk.call('grab', 'set', '-global', self._w)

    definiuj grab_status(self):
        """Return None, "local" or "global" if this widget has
        no, a local or a global grab."""
        status = self.tk.call('grab', 'status', self._w)
        jeśli status == 'none': status = Nic
        zwróć status

    definiuj option_add(self, pattern, value, priority = Nic):
        """Set a VALUE (second parameter) for an option
        PATTERN (first parameter).

        An optional third parameter gives the numeric priority
        (defaults to 80)."""
        self.tk.call('option', 'add', pattern, value, priority)

    definiuj option_clear(self):
        """Clear the option database.

        It will be reloaded if option_add is called."""
        self.tk.call('option', 'clear')

    definiuj option_get(self, name, className):
        """Return the value for an option NAME for this widget
        with CLASSNAME.

        Values with higher priority override lower values."""
        zwróć self.tk.call('option', 'get', self._w, name, className)

    definiuj option_readfile(self, fileName, priority = Nic):
        """Read file FILENAME into the option database.

        An optional second parameter gives the numeric
        priority."""
        self.tk.call('option', 'readfile', fileName, priority)

    definiuj selection_clear(self, **kw):
        """Clear the current X selection."""
        jeśli 'displayof' nie wewnątrz kw: kw['displayof'] = self._w
        self.tk.call(('selection', 'clear') + self._options(kw))

    definiuj selection_get(self, **kw):
        """Return the contents of the current X selection.

        A keyword parameter selection specifies the name of
        the selection and defaults to PRIMARY.  A keyword
        parameter displayof specifies a widget on the display
        to use. A keyword parameter type specifies the form of data to be
        fetched, defaulting to STRING except on X11, where UTF8_STRING is tried
        before STRING."""
        jeśli 'displayof' nie wewnątrz kw: kw['displayof'] = self._w
        jeśli 'type' nie wewnątrz kw oraz self._windowingsystem == 'x11':
            spróbuj:
                kw['type'] = 'UTF8_STRING'
                zwróć self.tk.call(('selection', 'get') + self._options(kw))
            wyjąwszy TclError:
                usuń kw['type']
        zwróć self.tk.call(('selection', 'get') + self._options(kw))

    definiuj selection_handle(self, command, **kw):
        """Specify a function COMMAND to call if the X
        selection owned by this widget is queried by another
        application.

        This function must return the contents of the
        selection. The function will be called with the
        arguments OFFSET and LENGTH which allows the chunking
        of very long selections. The following keyword
        parameters can be provided:
        selection - name of the selection (default PRIMARY),
        type - type of the selection (e.g. STRING, FILE_NAME)."""
        name = self._register(command)
        self.tk.call(('selection', 'handle') + self._options(kw)
              + (self._w, name))

    definiuj selection_own(self, **kw):
        """Become owner of X selection.

        A keyword parameter selection specifies the name of
        the selection (default PRIMARY)."""
        self.tk.call(('selection', 'own') +
                 self._options(kw) + (self._w,))

    definiuj selection_own_get(self, **kw):
        """Return owner of X selection.

        The following keyword parameter can
        be provided:
        selection - name of the selection (default PRIMARY),
        type - type of the selection (e.g. STRING, FILE_NAME)."""
        jeśli 'displayof' nie wewnątrz kw: kw['displayof'] = self._w
        name = self.tk.call(('selection', 'own') + self._options(kw))
        jeśli nie name: zwróć Nic
        zwróć self._nametowidget(name)

    definiuj send(self, interp, cmd, *args):
        """Send Tcl command CMD to different interpreter INTERP to be executed."""
        zwróć self.tk.call(('send', interp, cmd) + args)

    definiuj lower(self, belowThis=Nic):
        """Lower this widget in the stacking order."""
        self.tk.call('lower', self._w, belowThis)

    definiuj tkraise(self, aboveThis=Nic):
        """Raise this widget in the stacking order."""
        self.tk.call('raise', self._w, aboveThis)

    lift = tkraise

    definiuj info_patchlevel(self):
        """Returns the exact version of the Tcl library."""
        patchlevel = self.tk.call('info', 'patchlevel')
        zwróć _parse_version(patchlevel)

    definiuj winfo_atom(self, name, displayof=0):
        """Return integer which represents atom NAME."""
        args = ('winfo', 'atom') + self._displayof(displayof) + (name,)
        zwróć self.tk.getint(self.tk.call(args))

    definiuj winfo_atomname(self, id, displayof=0):
        """Return name of atom with identifier ID."""
        args = ('winfo', 'atomname') \
               + self._displayof(displayof) + (id,)
        zwróć self.tk.call(args)

    definiuj winfo_cells(self):
        """Return number of cells in the colormap for this widget."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'cells', self._w))

    definiuj winfo_children(self):
        """Return a list of all widgets which are children of this widget."""
        result = []
        dla child wewnątrz self.tk.splitlist(
            self.tk.call('winfo', 'children', self._w)):
            spróbuj:
                # Tcl sometimes returns extra windows, e.g. for
                # menus; those need to be skipped
                result.append(self._nametowidget(child))
            wyjąwszy BłądKlucza:
                pomiń
        zwróć result

    definiuj winfo_class(self):
        """Return window class name of this widget."""
        zwróć self.tk.call('winfo', 'class', self._w)

    definiuj winfo_colormapfull(self):
        """Return True if at the last color request the colormap was full."""
        zwróć self.tk.getboolean(
            self.tk.call('winfo', 'colormapfull', self._w))

    definiuj winfo_containing(self, rootX, rootY, displayof=0):
        """Return the widget which is at the root coordinates ROOTX, ROOTY."""
        args = ('winfo', 'containing') \
               + self._displayof(displayof) + (rootX, rootY)
        name = self.tk.call(args)
        jeśli nie name: zwróć Nic
        spróbuj:
            zwróć self._nametowidget(name)
        wyjąwszy BłądKlucza:
            zwróć Nic

    definiuj winfo_depth(self):
        """Return the number of bits per pixel."""
        zwróć self.tk.getint(self.tk.call('winfo', 'depth', self._w))

    definiuj winfo_exists(self):
        """Return true if this widget exists."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'exists', self._w))

    definiuj winfo_fpixels(self, number):
        """Return the number of pixels for the given distance NUMBER
        (e.g. "3c") as float."""
        zwróć self.tk.getdouble(self.tk.call(
            'winfo', 'fpixels', self._w, number))

    definiuj winfo_geometry(self):
        """Return geometry string for this widget in the form "widthxheight+X+Y"."""
        zwróć self.tk.call('winfo', 'geometry', self._w)

    definiuj winfo_height(self):
        """Return height of this widget."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'height', self._w))

    definiuj winfo_id(self):
        """Return identifier ID for this widget."""
        zwróć liczba_całkowita(self.tk.call('winfo', 'id', self._w), 0)

    definiuj winfo_interps(self, displayof=0):
        """Return the name of all Tcl interpreters for this display."""
        args = ('winfo', 'interps') + self._displayof(displayof)
        zwróć self.tk.splitlist(self.tk.call(args))

    definiuj winfo_ismapped(self):
        """Return true if this widget is mapped."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'ismapped', self._w))

    definiuj winfo_manager(self):
        """Return the window manager name for this widget."""
        zwróć self.tk.call('winfo', 'manager', self._w)

    definiuj winfo_name(self):
        """Return the name of this widget."""
        zwróć self.tk.call('winfo', 'name', self._w)

    definiuj winfo_parent(self):
        """Return the name of the parent of this widget."""
        zwróć self.tk.call('winfo', 'parent', self._w)

    definiuj winfo_pathname(self, id, displayof=0):
        """Return the pathname of the widget given by ID."""
        jeśli jest_instancją(id, liczba_całkowita):
            id = szesnastkowo(id)
        args = ('winfo', 'pathname') \
               + self._displayof(displayof) + (id,)
        zwróć self.tk.call(args)

    definiuj winfo_pixels(self, number):
        """Rounded integer value of winfo_fpixels."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'pixels', self._w, number))

    definiuj winfo_pointerx(self):
        """Return the x coordinate of the pointer on the root window."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'pointerx', self._w))

    definiuj winfo_pointerxy(self):
        """Return a tuple of x and y coordinates of the pointer on the root window."""
        zwróć self._getints(
            self.tk.call('winfo', 'pointerxy', self._w))

    definiuj winfo_pointery(self):
        """Return the y coordinate of the pointer on the root window."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'pointery', self._w))

    definiuj winfo_reqheight(self):
        """Return requested height of this widget."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'reqheight', self._w))

    definiuj winfo_reqwidth(self):
        """Return requested width of this widget."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'reqwidth', self._w))

    definiuj winfo_rgb(self, color):
        """Return a tuple of integer RGB values in range(65536) for color in this widget."""
        zwróć self._getints(
            self.tk.call('winfo', 'rgb', self._w, color))

    definiuj winfo_rootx(self):
        """Return x coordinate of upper left corner of this widget on the
        root window."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'rootx', self._w))

    definiuj winfo_rooty(self):
        """Return y coordinate of upper left corner of this widget on the
        root window."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'rooty', self._w))

    definiuj winfo_screen(self):
        """Return the screen name of this widget."""
        zwróć self.tk.call('winfo', 'screen', self._w)

    definiuj winfo_screencells(self):
        """Return the number of the cells in the colormap of the screen
        of this widget."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'screencells', self._w))

    definiuj winfo_screendepth(self):
        """Return the number of bits per pixel of the root window of the
        screen of this widget."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'screendepth', self._w))

    definiuj winfo_screenheight(self):
        """Return the number of pixels of the height of the screen of this widget
        in pixel."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'screenheight', self._w))

    definiuj winfo_screenmmheight(self):
        """Return the number of pixels of the height of the screen of
        this widget in mm."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'screenmmheight', self._w))

    definiuj winfo_screenmmwidth(self):
        """Return the number of pixels of the width of the screen of
        this widget in mm."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'screenmmwidth', self._w))

    definiuj winfo_screenvisual(self):
        """Return one of the strings directcolor, grayscale, pseudocolor,
        staticcolor, staticgray, or truecolor for the default
        colormodel of this screen."""
        zwróć self.tk.call('winfo', 'screenvisual', self._w)

    definiuj winfo_screenwidth(self):
        """Return the number of pixels of the width of the screen of
        this widget in pixel."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'screenwidth', self._w))

    definiuj winfo_server(self):
        """Return information of the X-Server of the screen of this widget in
        the form "XmajorRminor vendor vendorVersion"."""
        zwróć self.tk.call('winfo', 'server', self._w)

    definiuj winfo_toplevel(self):
        """Return the toplevel widget of this widget."""
        zwróć self._nametowidget(self.tk.call(
            'winfo', 'toplevel', self._w))

    definiuj winfo_viewable(self):
        """Return true if the widget and all its higher ancestors are mapped."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'viewable', self._w))

    definiuj winfo_visual(self):
        """Return one of the strings directcolor, grayscale, pseudocolor,
        staticcolor, staticgray, or truecolor for the
        colormodel of this widget."""
        zwróć self.tk.call('winfo', 'visual', self._w)

    definiuj winfo_visualid(self):
        """Return the X identifier for the visual for this widget."""
        zwróć self.tk.call('winfo', 'visualid', self._w)

    definiuj winfo_visualsavailable(self, includeids=Fałsz):
        """Return a list of all visuals available for the screen
        of this widget.

        Each item in the list consists of a visual name (see winfo_visual), a
        depth and if includeids is true is given also the X identifier."""
        data = self.tk.call('winfo', 'visualsavailable', self._w,
                            'includeids' jeśli includeids inaczej Nic)
        data = [self.tk.splitlist(x) dla x wewnątrz self.tk.splitlist(data)]
        zwróć [self.__winfo_parseitem(x) dla x wewnątrz data]

    definiuj __winfo_parseitem(self, t):
        """Internal function."""
        zwróć t[:1] + krotka(przekształć(self.__winfo_getint, t[1:]))

    definiuj __winfo_getint(self, x):
        """Internal function."""
        zwróć liczba_całkowita(x, 0)

    definiuj winfo_vrootheight(self):
        """Return the height of the virtual root window associated with this
        widget in pixels. If there is no virtual root window return the
        height of the screen."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'vrootheight', self._w))

    definiuj winfo_vrootwidth(self):
        """Return the width of the virtual root window associated with this
        widget in pixel. If there is no virtual root window return the
        width of the screen."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'vrootwidth', self._w))

    definiuj winfo_vrootx(self):
        """Return the x offset of the virtual root relative to the root
        window of the screen of this widget."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'vrootx', self._w))

    definiuj winfo_vrooty(self):
        """Return the y offset of the virtual root relative to the root
        window of the screen of this widget."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'vrooty', self._w))

    definiuj winfo_width(self):
        """Return the width of this widget."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'width', self._w))

    definiuj winfo_x(self):
        """Return the x coordinate of the upper left corner of this widget
        in the parent."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'x', self._w))

    definiuj winfo_y(self):
        """Return the y coordinate of the upper left corner of this widget
        in the parent."""
        zwróć self.tk.getint(
            self.tk.call('winfo', 'y', self._w))

    definiuj update(self):
        """Enter event loop until all pending events have been processed by Tcl."""
        self.tk.call('update')

    definiuj update_idletasks(self):
        """Enter event loop until all idle callbacks have been called. This
        will update the display of windows but not process events caused by
        the user."""
        self.tk.call('update', 'idletasks')

    definiuj bindtags(self, tagList=Nic):
        """Set or get the list of bindtags for this widget.

        With no argument return the list of all bindtags associated with
        this widget. With a list of strings as argument the bindtags are
        set to this list. The bindtags determine in which order events are
        processed (see bind)."""
        jeśli tagList jest Nic:
            zwróć self.tk.splitlist(
                self.tk.call('bindtags', self._w))
        inaczej:
            self.tk.call('bindtags', self._w, tagList)

    definiuj _delete_bind_commands(self, *what):
        lines = self.tk.call(what).split('\n')
        p = re.compile(r'if \{"\[([^ ]+) .*\]" == "break"\} break')
        dla line wewnątrz lines:
            m = p.fullmatch(line)
            jeśli m:
                funcid = m[1]
                spróbuj:
                    self.deletecommand(funcid)
                wyjąwszy TclError:
                    pomiń

    definiuj _bind(self, what, sequence, func, add):
        """Internal function."""
        jeśli jest_instancją(func, tekst):
            self.tk.call(what + (sequence, func))
        albo_jeśli func:
            jeśli nie add:
                self._delete_bind_commands(*what, sequence)
            funcid = self._register(func, self._substitute, needcleanup=Prawda)
            cmd = ('%sif {"[%s %s]" == "break"} break\n'
                   %
                   (add oraz '+' albo '',
                funcid, self._subst_format_str))
            self.tk.call(what + (sequence, cmd))
            zwróć funcid
        albo_jeśli sequence:
            zwróć self.tk.call(what + (sequence,))
        inaczej:
            zwróć self.tk.splitlist(self.tk.call(what))

    definiuj bind(self, sequence=Nic, func=Nic, add=Nic):
        """Bind to this widget at event SEQUENCE a call to function FUNC.

        SEQUENCE is a string of concatenated event
        patterns. An event pattern is of the form
        <MODIFIER-MODIFIER-TYPE-DETAIL> where MODIFIER is one
        of Control, Mod2, M2, Shift, Mod3, M3, Lock, Mod4, M4,
        Button1, B1, Mod5, M5 Button2, B2, Meta, M, Button3,
        B3, Alt, Button4, B4, Double, Button5, B5 Triple,
        Mod1, M1. TYPE is one of Activate, Enter, Map,
        ButtonPress, Button, Expose, Motion, ButtonRelease
        FocusIn, MouseWheel, Circulate, FocusOut, Property,
        Colormap, Gravity Reparent, Configure, KeyPress, Key,
        Unmap, Deactivate, KeyRelease Visibility, Destroy,
        Leave and DETAIL is the button number for ButtonPress,
        ButtonRelease and DETAIL is the Keysym for KeyPress and
        KeyRelease. Examples are
        <Control-Button-1> for pressing Control and mouse button 1 or
        <Alt-A> for pressing A and the Alt key (KeyPress can be omitted).
        An event pattern can also be a virtual event of the form
        <<AString>> where AString can be arbitrary. This
        event can be generated by event_generate().
        If events are concatenated they must appear shortly
        after each other.

        FUNC will be called if the event sequence occurs with an
        instance of Event as argument. If the return value of FUNC is
        "break" no further bound function is invoked.

        An additional boolean parameter ADD specifies whether FUNC will
        be called additionally to the other bound function or whether
        it will replace the previous function.

        Bind will return an identifier to allow deletion of the bound function with
        unbind without memory leak.

        If FUNC or SEQUENCE is omitted the bound function or list
        of bound events are returned."""

        zwróć self._bind(('bind', self._w), sequence, func, add)

    definiuj unbind(self, sequence, funcid=Nic):
        """Unbind for this widget the event SEQUENCE.

        If FUNCID is given, only unbind the function identified with FUNCID
        and also delete the corresponding Tcl command.

        Otherwise destroy the current binding for SEQUENCE, leaving SEQUENCE
        unbound.
        """
        self._unbind(('bind', self._w, sequence), funcid)

    definiuj _unbind(self, what, funcid=Nic):
        jeśli funcid jest Nic:
            self._delete_bind_commands(*what)
            self.tk.call(*what, '')
        inaczej:
            lines = self.tk.call(what).split('\n')
            prefix = f'if {{"[{funcid} '
            keep = '\n'.join(line dla line wewnątrz lines
                             jeśli nie line.startswith(prefix))
            jeśli nie keep.strip():
                keep = ''
            self.tk.call(*what, keep)
            self.deletecommand(funcid)

    definiuj bind_all(self, sequence=Nic, func=Nic, add=Nic):
        """Bind to all widgets at an event SEQUENCE a call to function FUNC.
        An additional boolean parameter ADD specifies whether FUNC will
        be called additionally to the other bound function or whether
        it will replace the previous function. See bind for the return value."""
        zwróć self._root()._bind(('bind', 'all'), sequence, func, add)

    definiuj unbind_all(self, sequence):
        """Unbind for all widgets for event SEQUENCE all functions."""
        self._root()._unbind(('bind', 'all', sequence))

    definiuj bind_class(self, className, sequence=Nic, func=Nic, add=Nic):
        """Bind to widgets with bindtag CLASSNAME at event
        SEQUENCE a call of function FUNC. An additional
        boolean parameter ADD specifies whether FUNC will be
        called additionally to the other bound function or
        whether it will replace the previous function. See bind for
        the return value."""

        zwróć self._root()._bind(('bind', className), sequence, func, add)

    definiuj unbind_class(self, className, sequence):
        """Unbind for all widgets with bindtag CLASSNAME for event SEQUENCE
        all functions."""
        self._root()._unbind(('bind', className, sequence))

    definiuj mainloop(self, n=0):
        """Call the mainloop of Tk."""
        self.tk.mainloop(n)

    definiuj quit(self):
        """Quit the Tcl interpreter. All widgets will be destroyed."""
        self.tk.quit()

    definiuj _getints(self, string):
        """Internal function."""
        jeśli string:
            zwróć krotka(przekształć(self.tk.getint, self.tk.splitlist(string)))

    definiuj _getdoubles(self, string):
        """Internal function."""
        jeśli string:
            zwróć krotka(przekształć(self.tk.getdouble, self.tk.splitlist(string)))

    definiuj _getboolean(self, string):
        """Internal function."""
        jeśli string:
            zwróć self.tk.getboolean(string)

    definiuj _displayof(self, displayof):
        """Internal function."""
        jeśli displayof:
            zwróć ('-displayof', displayof)
        jeśli displayof jest Nic:
            zwróć ('-displayof', self._w)
        zwróć ()

    @właściwość
    definiuj _windowingsystem(self):
        """Internal function."""
        spróbuj:
            zwróć self._root()._windowingsystem_cached
        wyjąwszy BłądAtrybutu:
            ws = self._root()._windowingsystem_cached = \
                        self.tk.call('tk', 'windowingsystem')
            zwróć ws

    definiuj _options(self, cnf, kw = Nic):
        """Internal function."""
        jeśli kw:
            cnf = _cnfmerge((cnf, kw))
        inaczej:
            cnf = _cnfmerge(cnf)
        res = ()
        dla k, v wewnątrz cnf.items():
            jeśli v jest nie Nic:
                jeśli k[-1] == '_': k = k[:-1]
                jeśli wywoływalny(v):
                    v = self._register(v)
                albo_jeśli jest_instancją(v, (krotka, lista)):
                    nv = []
                    dla item wewnątrz v:
                        jeśli jest_instancją(item, liczba_całkowita):
                            nv.append(tekst(item))
                        albo_jeśli jest_instancją(item, tekst):
                            nv.append(_stringify(item))
                        inaczej:
                            przerwij
                    inaczej:
                        v = ' '.join(nv)
                res = res + ('-'+k, v)
        zwróć res

    definiuj nametowidget(self, name):
        """Return the Tkinter instance of a widget identified by
        its Tcl name NAME."""
        name = tekst(name).split('.')
        w = self

        jeśli nie name[0]:
            w = w._root()
            name = name[1:]

        dla n wewnątrz name:
            jeśli nie n:
                przerwij
            spróbuj:
                w = w.children[n]
            wyjąwszy BłądKlucza:
                # Menu clones (a menu used as a menubar or a cascade) get
                # auto-generated names where each path component is the
                # original name prefixed with one or more '#' clone markers.
                # Map such a name back to the original widget.
                jeśli nie n.startswith('#'):
                    podnieś
                w = w.children[n.rsplit('#', 1)[-1]]

        zwróć w

    _nametowidget = nametowidget

    definiuj _register(self, func, subst=Nic, needcleanup=1):
        """Return a newly created Tcl function. If this
        function is called, the Python function FUNC will
        be executed. An optional function SUBST can
        be given which will be executed before FUNC."""
        f = CallWrapper(func, subst, self).__call__
        name = reprezentacja(identyfikator(f))
        spróbuj:
            func = func.__func__
        wyjąwszy BłądAtrybutu:
            pomiń
        spróbuj:
            name = name + func.__name__
        wyjąwszy BłądAtrybutu:
            pomiń
        self.tk.createcommand(name, f)
        jeśli needcleanup:
            jeśli self._tclCommands jest Nic:
                self._tclCommands = []
            self._tclCommands.append(name)
        zwróć name

    register = _register

    definiuj _root(self):
        """Internal function."""
        w = self
        dopóki w.master jest nie Nic: w = w.master
        zwróć w
    _subst_format = ('%#', '%b', '%d', '%f', '%h', '%k',
             '%s', '%t', '%w', '%x', '%y',
             '%A', '%E', '%K', '%N', '%W', '%T', '%X', '%Y', '%D')
    _subst_format_str = " ".join(_subst_format)

    definiuj _substitute(self, *args):
        """Internal function."""
        jeśli długość(args) != długość(self._subst_format): zwróć args
        getboolean = self.tk.getboolean

        getint = self.tk.getint
        definiuj getint_event(s):
            """Tk changed behavior in 8.4.2, returning "??" rather more often."""
            spróbuj:
                zwróć getint(s)
            wyjąwszy (BłądWartości, TclError):
                zwróć s

        jeśli którakolwiek(jest_instancją(s, krotka) dla s wewnątrz args):
            args = [s[0] jeśli jest_instancją(s, krotka) oraz długość(s) == 1 inaczej s
                    dla s wewnątrz args]
        nsign, b, d, f, h, k, s, t, w, x, y, A, E, K, N, W, T, X, Y, D = args
        # Missing: (a, c, m, o, v, B, R)
        e = Event()
        # serial field: valid for all events
        # number of button: ButtonPress and ButtonRelease events only
        # detail: for Enter, Leave, FocusIn, FocusOut and ConfigureRequest
        # events certain fixed strings (see Tcl/Tk documentation)
        # user_data: data string from a virtual event or an empty string
        # height field: Configure, ConfigureRequest, Create,
        # ResizeRequest, and Expose events only
        # keycode field: KeyPress and KeyRelease events only
        # time field: "valid for events that contain a time field"
        # width field: Configure, ConfigureRequest, Create, ResizeRequest,
        # and Expose events only
        # x field: "valid for events that contain an x field"
        # y field: "valid for events that contain a y field"
        # keysym as decimal: KeyPress and KeyRelease events only
        # x_root, y_root fields: ButtonPress, ButtonRelease, KeyPress,
        # KeyRelease, and Motion events
        e.serial = getint(nsign)
        e.num = getint_event(b)
        jeśli T == EventType.VirtualEvent:
            e.user_data = d
            e.detail = '??'
        inaczej:
            e.user_data = '??'
            e.detail = d
        spróbuj: e.focus = getboolean(f)
        wyjąwszy TclError: pomiń
        e.height = getint_event(h)
        e.keycode = getint_event(k)
        e.state = getint_event(s)
        e.time = getint_event(t)
        e.width = getint_event(w)
        e.x = getint_event(x)
        e.y = getint_event(y)
        e.char = A
        spróbuj: e.send_event = getboolean(E)
        wyjąwszy TclError: pomiń
        e.keysym = K
        e.keysym_num = getint_event(N)
        spróbuj:
            e.type = EventType(T)
        wyjąwszy BłądWartości:
            spróbuj:
                e.type = EventType(tekst(T))  # can be int
            wyjąwszy BłądWartości:
                e.type = T
        spróbuj:
            e.widget = self._nametowidget(W)
        wyjąwszy BłądKlucza:
            e.widget = W
        e.x_root = getint_event(X)
        e.y_root = getint_event(Y)
        spróbuj:
            e.delta = getint(D)
        wyjąwszy (BłądWartości, TclError):
            e.delta = 0
        zwróć (e,)

    definiuj _report_exception(self):
        """Internal function."""
        exc, val, tb = sys.exc_info()
        root = self._root()
        root.report_callback_exception(exc, val, tb)

    definiuj _getconfigure(self, *args):
        """Call Tcl configure command and return the result as a dict."""
        cnf = {}
        dla x wewnątrz self.tk.splitlist(self.tk.call(*args)):
            x = self.tk.splitlist(x)
            cnf[x[0][1:]] = (x[0][1:],) + x[1:]
        zwróć cnf

    definiuj _getconfigure1(self, *args):
        x = self.tk.splitlist(self.tk.call(*args))
        zwróć (x[0][1:],) + x[1:]

    definiuj _configure(self, cmd, cnf, kw):
        """Internal function."""
        jeśli kw:
            cnf = _cnfmerge((cnf, kw))
        albo_jeśli cnf:
            cnf = _cnfmerge(cnf)
        jeśli cnf jest Nic:
            zwróć self._getconfigure(_flatten((self._w, cmd)))
        jeśli jest_instancją(cnf, tekst):
            zwróć self._getconfigure1(_flatten((self._w, cmd, '-'+cnf)))
        self.tk.call(_flatten((self._w, cmd)) + self._options(cnf))
    # These used to be defined in Widget:

    definiuj configure(self, cnf=Nic, **kw):
        """Query or modify the configuration options of the widget.

        If no arguments are specified, return a dictionary describing
        all of the available options for the widget.

        If an option name is specified, then return a tuple describing
        the one named option.

        If one or more keyword arguments are specified or a dictionary
        is specified, then modify the widget option(s) to have the given
        value(s).
        """
        zwróć self._configure('configure', cnf, kw)

    config = configure

    definiuj cget(self, key):
        """Return the current value of the configuration option."""
        zwróć self.tk.call(self._w, 'cget', '-' + key)

    __getitem__ = cget
    __iter__ = Nic  # prevent using __getitem__ for iteration

    definiuj __setitem__(self, key, value):
        self.configure({key: value})

    definiuj keys(self):
        """Return a list of all option names of this widget."""
        splitlist = self.tk.splitlist
        zwróć [splitlist(x)[0][1:] dla x wewnątrz
                splitlist(self.tk.call(self._w, 'configure'))]

    definiuj __str__(self):
        """Return the window path name of this widget."""
        zwróć self._w

    definiuj __repr__(self):
        zwróć '<%s.%s object %s>' % (
            self.__class__.__module__, self.__class__.__qualname__, self._w)

    # Pack methods that apply to the container widget
    _noarg_ = ['_noarg_']

    definiuj pack_propagate(self, flag=_noarg_):
        """Set or get the status for propagation of geometry information.

        A boolean argument specifies whether the size of this container will
        be determined by the geometry information of its content.
        If no argument is given the current setting will be returned.
        """
        jeśli flag jest Misc._noarg_:
            zwróć self._getboolean(self.tk.call(
                'pack', 'propagate', self._w))
        inaczej:
            self.tk.call('pack', 'propagate', self._w, flag)

    propagate = pack_propagate

    definiuj pack_content(self):
        """Returns a list of all of the content widgets in the packing order
        for this container."""
        spróbuj:
            res = self.tk.call('pack', 'content', self._w)
        wyjąwszy TclError:
            jeśli self.info_patchlevel() >= (8, 6):
                podnieś
            res = self.tk.call('pack', 'slaves', self._w)
        zwróć [self._nametowidget(x) dla x wewnątrz self.tk.splitlist(res)]

    content = pack_content

    definiuj pack_slaves(self):
        """Synonym for pack_content()."""
        zwróć [self._nametowidget(x) dla x wewnątrz
                self.tk.splitlist(
                   self.tk.call('pack', 'slaves', self._w))]

    slaves = pack_slaves

    # Place method that applies to the container widget
    definiuj place_content(self):
        """Returns a list of all the content widgets for which this widget is
        the container."""
        spróbuj:
            res = self.tk.call('place', 'content', self._w)
        wyjąwszy TclError:
            jeśli self.info_patchlevel() >= (8, 6):
                podnieś
            res = self.tk.call('place', 'slaves', self._w)
        zwróć [self._nametowidget(x) dla x wewnątrz self.tk.splitlist(res)]

    definiuj place_slaves(self):
        """Synonym for place_content()."""
        zwróć [self._nametowidget(x) dla x wewnątrz
                self.tk.splitlist(
                   self.tk.call(
                       'place', 'slaves', self._w))]

    # Grid methods that apply to the container widget

    definiuj grid_anchor(self, anchor=Nic): # new in Tk 8.5
        """The anchor value controls how to place the grid within the
        container widget when no row/column has any weight.

        The default anchor is nw."""
        self.tk.call('grid', 'anchor', self._w, anchor)

    anchor = grid_anchor

    definiuj grid_bbox(self, column=Nic, row=Nic, col2=Nic, row2=Nic):
        """Return a tuple of integer coordinates for the bounding
        box of this widget controlled by the geometry manager grid.

        If COLUMN, ROW is given the bounding box applies from
        the cell with row and column 0 to the specified
        cell. If COL2 and ROW2 are given the bounding box
        starts at that cell.

        The returned integers specify the offset of the upper left
        corner in the container widget and the width and height.
        """
        args = ('grid', 'bbox', self._w)
        jeśli column jest nie Nic oraz row jest nie Nic:
            args = args + (column, row)
        jeśli col2 jest nie Nic oraz row2 jest nie Nic:
            args = args + (col2, row2)
        zwróć self._getints(self.tk.call(*args)) albo Nic

    bbox = grid_bbox

    definiuj _gridconvvalue(self, value):
        jeśli jest_instancją(value, (tekst, _tkinter.Tcl_Obj)):
            spróbuj:
                svalue = tekst(value)
                jeśli nie svalue:
                    zwróć Nic
                albo_jeśli '.' wewnątrz svalue:
                    zwróć self.tk.getdouble(svalue)
                inaczej:
                    zwróć self.tk.getint(svalue)
            wyjąwszy (BłądWartości, TclError):
                pomiń
        zwróć value

    definiuj _grid_configure(self, command, index, cnf, kw):
        """Internal function."""
        jeśli jest_instancją(cnf, tekst) oraz nie kw:
            jeśli cnf[-1:] == '_':
                cnf = cnf[:-1]
            jeśli cnf[:1] != '-':
                cnf = '-'+cnf
            options = (cnf,)
        inaczej:
            options = self._options(cnf, kw)
        jeśli nie options:
            zwróć _splitdict(
                self.tk,
                self.tk.call('grid', command, self._w, index),
                conv=self._gridconvvalue)
        res = self.tk.call(
                  ('grid', command, self._w, index)
                  + options)
        jeśli długość(options) == 1:
            zwróć self._gridconvvalue(res)

    definiuj grid_columnconfigure(self, index, cnf={}, **kw):
        """Configure column INDEX of a grid.

        Valid options are minsize (minimum size of the column),
        weight (how much does additional space propagate to this column)
        and pad (how much space to let additionally)."""
        zwróć self._grid_configure('columnconfigure', index, cnf, kw)

    columnconfigure = grid_columnconfigure

    definiuj grid_location(self, x, y):
        """Return a tuple of column and row which identify the cell
        at which the pixel at position X and Y inside the container
        widget is located."""
        zwróć self._getints(
            self.tk.call(
                'grid', 'location', self._w, x, y)) albo Nic

    definiuj grid_propagate(self, flag=_noarg_):
        """Set or get the status for propagation of geometry information.

        A boolean argument specifies whether the size of this container will
        be determined by the geometry information of its content.
        If no argument is given the current setting will be returned.
        """
        jeśli flag jest Misc._noarg_:
            zwróć self._getboolean(self.tk.call(
                'grid', 'propagate', self._w))
        inaczej:
            self.tk.call('grid', 'propagate', self._w, flag)

    definiuj grid_rowconfigure(self, index, cnf={}, **kw):
        """Configure row INDEX of a grid.

        Valid options are minsize (minimum size of the row),
        weight (how much does additional space propagate to this row)
        and pad (how much space to let additionally)."""
        zwróć self._grid_configure('rowconfigure', index, cnf, kw)

    rowconfigure = grid_rowconfigure

    definiuj grid_size(self):
        """Return a tuple of the number of column and rows in the grid."""
        zwróć self._getints(
            self.tk.call('grid', 'size', self._w)) albo Nic

    size = grid_size

    definiuj grid_content(self, row=Nic, column=Nic):
        """Returns a list of the content widgets.

        If no arguments are supplied, a list of all of the content in this
        container widget is returned, most recently managed first.
        If ROW or COLUMN is specified, only the content in the row or
        column is returned.
        """
        args = ()
        jeśli row jest nie Nic:
            args = args + ('-row', row)
        jeśli column jest nie Nic:
            args = args + ('-column', column)
        spróbuj:
            res = self.tk.call('grid', 'content', self._w, *args)
        wyjąwszy TclError:
            jeśli self.info_patchlevel() >= (8, 6):
                podnieś
            res = self.tk.call('grid', 'slaves', self._w, *args)
        zwróć [self._nametowidget(x) dla x wewnątrz self.tk.splitlist(res)]

    definiuj grid_slaves(self, row=Nic, column=Nic):
        """Synonym for grid_content()."""
        args = ()
        jeśli row jest nie Nic:
            args = args + ('-row', row)
        jeśli column jest nie Nic:
            args = args + ('-column', column)
        zwróć [self._nametowidget(x) dla x wewnątrz
                self.tk.splitlist(self.tk.call(
                   ('grid', 'slaves', self._w) + args))]

    # Support for the "event" command, new in Tk 4.2.
    # By Case Roole.

    definiuj event_add(self, virtual, *sequences):
        """Bind a virtual event VIRTUAL (of the form <<Name>>)
        to an event SEQUENCE such that the virtual event is triggered
        whenever SEQUENCE occurs."""
        args = ('event', 'add', virtual) + sequences
        self.tk.call(args)

    definiuj event_delete(self, virtual, *sequences):
        """Unbind a virtual event VIRTUAL from SEQUENCE."""
        args = ('event', 'delete', virtual) + sequences
        self.tk.call(args)

    definiuj event_generate(self, sequence, **kw):
        """Generate an event SEQUENCE. Additional
        keyword arguments specify parameter of the event
        (e.g. x, y, rootx, rooty)."""
        args = ('event', 'generate', self._w, sequence)
        dla k, v wewnątrz kw.items():
            args = args + ('-%s' % k, tekst(v))
        self.tk.call(args)

    definiuj event_info(self, virtual=Nic):
        """Return a list of all virtual events or the information
        about the SEQUENCE bound to the virtual event VIRTUAL."""
        zwróć self.tk.splitlist(
            self.tk.call('event', 'info', virtual))

    # Image related commands

    definiuj image_names(self):
        """Return a list of all existing image names."""
        zwróć self.tk.splitlist(self.tk.call('image', 'names'))

    definiuj image_types(self):
        """Return a list of all available image types (e.g. photo bitmap)."""
        zwróć self.tk.splitlist(self.tk.call('image', 'types'))


klasa CallWrapper:
    """Internal class. Stores function to call when some user
    defined Tcl function is called e.g. after an event occurred."""

    definiuj __init__(self, func, subst, widget):
        """Store FUNC, SUBST and WIDGET as members."""
        self.func = func
        self.subst = subst
        self.widget = widget

    definiuj __call__(self, *args):
        """Apply first function SUBST to arguments, than FUNC."""
        spróbuj:
            jeśli self.subst:
                args = self.subst(*args)
            zwróć self.func(*args)
        wyjąwszy WyjścieSystemowe:
            podnieś
        wyjąwszy:
            self.widget._report_exception()


klasa XView:
    """Mix-in class for querying and changing the horizontal position
    of a widget's window."""

    definiuj xview(self, *args):
        """Query and change the horizontal position of the view."""
        res = self.tk.call(self._w, 'xview', *args)
        jeśli nie args:
            zwróć self._getdoubles(res)

    definiuj xview_moveto(self, fraction):
        """Adjusts the view in the window so that FRACTION of the
        total width of the canvas is off-screen to the left."""
        self.tk.call(self._w, 'xview', 'moveto', fraction)

    definiuj xview_scroll(self, number, what):
        """Shift the x-view according to NUMBER which is measured in "units"
        or "pages" (WHAT)."""
        self.tk.call(self._w, 'xview', 'scroll', number, what)


klasa YView:
    """Mix-in class for querying and changing the vertical position
    of a widget's window."""

    definiuj yview(self, *args):
        """Query and change the vertical position of the view."""
        res = self.tk.call(self._w, 'yview', *args)
        jeśli nie args:
            zwróć self._getdoubles(res)

    definiuj yview_moveto(self, fraction):
        """Adjusts the view in the window so that FRACTION of the
        total height of the canvas is off-screen to the top."""
        self.tk.call(self._w, 'yview', 'moveto', fraction)

    definiuj yview_scroll(self, number, what):
        """Shift the y-view according to NUMBER which is measured in
        "units" or "pages" (WHAT)."""
        self.tk.call(self._w, 'yview', 'scroll', number, what)


klasa Wm:
    """Provides functions for the communication with the window manager."""

    definiuj wm_aspect(self,
              minNumer=Nic, minDenom=Nic,
              maxNumer=Nic, maxDenom=Nic):
        """Instruct the window manager to set the aspect ratio (width/height)
        of this widget to be between MINNUMER/MINDENOM and MAXNUMER/MAXDENOM. Return a tuple
        of the actual values if no argument is given."""
        zwróć self._getints(
            self.tk.call('wm', 'aspect', self._w,
                     minNumer, minDenom,
                     maxNumer, maxDenom))

    aspect = wm_aspect

    definiuj wm_attributes(self, *args, return_python_dict=Fałsz, **kwargs):
        """Return or sets platform specific attributes.

        When called with a single argument return_python_dict=True,
        return a dict of the platform specific attributes and their values.
        When called without arguments or with a single argument
        return_python_dict=False, return a tuple containing intermixed
        attribute names with the minus prefix and their values.

        When called with a single string value, return the value for the
        specific option.  When called with keyword arguments, set the
        corresponding attributes.
        """
        jeśli nie kwargs:
            jeśli nie args:
                res = self.tk.call('wm', 'attributes', self._w)
                jeśli return_python_dict:
                    zwróć _splitdict(self.tk, res)
                inaczej:
                    zwróć self.tk.splitlist(res)
            jeśli długość(args) == 1 oraz args[0] jest nie Nic:
                option = args[0]
                jeśli option[0] == '-':
                    # TODO: deprecate
                    option = option[1:]
                zwróć self.tk.call('wm', 'attributes', self._w, '-' + option)
            # TODO: deprecate
            zwróć self.tk.call('wm', 'attributes', self._w, *args)
        albo_jeśli args:
            podnieś BłądTypu('opcje wm_attributes() podano jednocześnie jako argumenty pozycyjne i nazwane')
        inaczej:
            self.tk.call('wm', 'attributes', self._w, *self._options(kwargs))

    attributes = wm_attributes

    definiuj wm_client(self, name=Nic):
        """Store NAME in WM_CLIENT_MACHINE property of this widget. Return
        current value."""
        zwróć self.tk.call('wm', 'client', self._w, name)

    client = wm_client

    definiuj wm_colormapwindows(self, *wlist):
        """Store list of window names (WLIST) into WM_COLORMAPWINDOWS property
        of this widget. This list contains windows whose colormaps differ from their
        parents. Return current list of widgets if WLIST is empty."""
        jeśli długość(wlist) > 1:
            wlist = (wlist,) # Tk needs a list of windows here
        args = ('wm', 'colormapwindows', self._w) + wlist
        jeśli wlist:
            self.tk.call(args)
        inaczej:
            zwróć [self._nametowidget(x)
                    dla x wewnątrz self.tk.splitlist(self.tk.call(args))]

    colormapwindows = wm_colormapwindows

    definiuj wm_command(self, value=Nic):
        """Store VALUE in WM_COMMAND property. It is the command
        which shall be used to invoke the application. Return current
        command if VALUE is None."""
        zwróć self.tk.call('wm', 'command', self._w, value)

    command = wm_command

    definiuj wm_deiconify(self):
        """Deiconify this widget. If it was never mapped it will not be mapped.
        On Windows it will raise this widget and give it the focus."""
        zwróć self.tk.call('wm', 'deiconify', self._w)

    deiconify = wm_deiconify

    definiuj wm_focusmodel(self, model=Nic):
        """Set focus model to MODEL. "active" means that this widget will claim
        the focus itself, "passive" means that the window manager shall give
        the focus. Return current focus model if MODEL is None."""
        zwróć self.tk.call('wm', 'focusmodel', self._w, model)

    focusmodel = wm_focusmodel

    definiuj wm_forget(self, window): # new in Tk 8.5
        """The window will be unmapped from the screen and will no longer
        be managed by wm. toplevel windows will be treated like frame
        windows once they are no longer managed by wm, however, the menu
        option configuration will be remembered and the menus will return
        once the widget is managed again."""
        self.tk.call('wm', 'forget', window)

    forget = wm_forget

    definiuj wm_frame(self):
        """Return identifier for decorative frame of this widget if present."""
        zwróć self.tk.call('wm', 'frame', self._w)

    frame = wm_frame

    definiuj wm_geometry(self, newGeometry=Nic):
        """Set geometry to NEWGEOMETRY of the form =widthxheight+x+y. Return
        current value if None is given."""
        zwróć self.tk.call('wm', 'geometry', self._w, newGeometry)

    geometry = wm_geometry

    definiuj wm_grid(self,
         baseWidth=Nic, baseHeight=Nic,
         widthInc=Nic, heightInc=Nic):
        """Instruct the window manager that this widget shall only be
        resized on grid boundaries. WIDTHINC and HEIGHTINC are the width and
        height of a grid unit in pixels. BASEWIDTH and BASEHEIGHT are the
        number of grid units requested in Tk_GeometryRequest."""
        zwróć self._getints(self.tk.call(
            'wm', 'grid', self._w,
            baseWidth, baseHeight, widthInc, heightInc))

    grid = wm_grid

    definiuj wm_group(self, pathName=Nic):
        """Set the group leader widgets for related widgets to PATHNAME. Return
        the group leader of this widget if None is given."""
        zwróć self.tk.call('wm', 'group', self._w, pathName)

    group = wm_group

    definiuj wm_iconbitmap(self, bitmap=Nic, default=Nic):
        """Set bitmap for the iconified widget to BITMAP. Return
        the bitmap if None is given.

        Under Windows, the DEFAULT parameter can be used to set the icon
        for the widget and any descendants that don't have an icon set
        explicitly.  DEFAULT can be the relative path to a .ico file
        (example: root.iconbitmap(default='myicon.ico') ).  See Tk
        documentation for more information."""
        jeśli default jest nie Nic:
            zwróć self.tk.call('wm', 'iconbitmap', self._w, '-default', default)
        inaczej:
            zwróć self.tk.call('wm', 'iconbitmap', self._w, bitmap)

    iconbitmap = wm_iconbitmap

    definiuj wm_iconify(self):
        """Display widget as icon."""
        zwróć self.tk.call('wm', 'iconify', self._w)

    iconify = wm_iconify

    definiuj wm_iconmask(self, bitmap=Nic):
        """Set mask for the icon bitmap of this widget. Return the
        mask if None is given."""
        zwróć self.tk.call('wm', 'iconmask', self._w, bitmap)

    iconmask = wm_iconmask

    definiuj wm_iconname(self, newName=Nic):
        """Set the name of the icon for this widget. Return the name if
        None is given."""
        zwróć self.tk.call('wm', 'iconname', self._w, newName)

    iconname = wm_iconname

    definiuj wm_iconphoto(self, default=Fałsz, *args): # new in Tk 8.5
        """Sets the titlebar icon for this window based on the named photo
        images passed through args. If default is True, this is applied to
        all future created toplevels as well.

        The data in the images is taken as a snapshot at the time of
        invocation. If the images are later changed, this is not reflected
        to the titlebar icons. Multiple images are accepted to allow
        different images sizes to be provided. The window manager may scale
        provided icons to an appropriate size.

        On Windows, the images are packed into a Windows icon structure.
        This will override an icon specified to wm_iconbitmap, and vice
        versa.

        On X, the images are arranged into the _NET_WM_ICON X property,
        which most modern window managers support. An icon specified by
        wm_iconbitmap may exist simultaneously.

        On Macintosh, this currently does nothing."""
        jeśli default:
            self.tk.call('wm', 'iconphoto', self._w, "-default", *args)
        inaczej:
            self.tk.call('wm', 'iconphoto', self._w, *args)

    iconphoto = wm_iconphoto

    definiuj wm_iconposition(self, x=Nic, y=Nic):
        """Set the position of the icon of this widget to X and Y. Return
        a tuple of the current values of X and Y if None is given."""
        zwróć self._getints(self.tk.call(
            'wm', 'iconposition', self._w, x, y))

    iconposition = wm_iconposition

    definiuj wm_iconwindow(self, pathName=Nic):
        """Set widget PATHNAME to be displayed instead of icon. Return the current
        value if None is given."""
        zwróć self.tk.call('wm', 'iconwindow', self._w, pathName)

    iconwindow = wm_iconwindow

    definiuj wm_manage(self, widget): # new in Tk 8.5
        """The widget specified will become a stand alone top-level window.
        The window will be decorated with the window managers title bar,
        etc."""
        self.tk.call('wm', 'manage', widget)

    manage = wm_manage

    definiuj wm_maxsize(self, width=Nic, height=Nic):
        """Set max WIDTH and HEIGHT for this widget. If the window is gridded
        the values are given in grid units. Return the current values if None
        is given."""
        zwróć self._getints(self.tk.call(
            'wm', 'maxsize', self._w, width, height))

    maxsize = wm_maxsize

    definiuj wm_minsize(self, width=Nic, height=Nic):
        """Set min WIDTH and HEIGHT for this widget. If the window is gridded
        the values are given in grid units. Return the current values if None
        is given."""
        zwróć self._getints(self.tk.call(
            'wm', 'minsize', self._w, width, height))

    minsize = wm_minsize

    definiuj wm_overrideredirect(self, boolean=Nic):
        """Instruct the window manager to ignore this widget
        if BOOLEAN is given with 1. Return the current value if None
        is given."""
        zwróć self._getboolean(self.tk.call(
            'wm', 'overrideredirect', self._w, boolean))

    overrideredirect = wm_overrideredirect

    definiuj wm_positionfrom(self, who=Nic):
        """Instruct the window manager that the position of this widget shall
        be defined by the user if WHO is "user", and by its own policy if WHO is
        "program"."""
        zwróć self.tk.call('wm', 'positionfrom', self._w, who)

    positionfrom = wm_positionfrom

    definiuj wm_protocol(self, name=Nic, func=Nic):
        """Bind function FUNC to command NAME for this widget.
        Return the function bound to NAME if None is given. NAME could be
        e.g. "WM_SAVE_YOURSELF" or "WM_DELETE_WINDOW"."""
        jeśli wywoływalny(func):
            command = self._register(func)
        inaczej:
            command = func
        zwróć self.tk.call(
            'wm', 'protocol', self._w, name, command)

    protocol = wm_protocol

    definiuj wm_resizable(self, width=Nic, height=Nic):
        """Instruct the window manager whether this width can be resized
        in WIDTH or HEIGHT. Both values are boolean values."""
        zwróć self.tk.call('wm', 'resizable', self._w, width, height)

    resizable = wm_resizable

    definiuj wm_sizefrom(self, who=Nic):
        """Instruct the window manager that the size of this widget shall
        be defined by the user if WHO is "user", and by its own policy if WHO is
        "program"."""
        zwróć self.tk.call('wm', 'sizefrom', self._w, who)

    sizefrom = wm_sizefrom

    definiuj wm_state(self, newstate=Nic):
        """Query or set the state of this widget as one of normal, icon,
        iconic (see wm_iconwindow), withdrawn, or zoomed (Windows only)."""
        zwróć self.tk.call('wm', 'state', self._w, newstate)

    state = wm_state

    definiuj wm_title(self, string=Nic):
        """Set the title of this widget."""
        zwróć self.tk.call('wm', 'title', self._w, string)

    title = wm_title

    definiuj wm_transient(self, master=Nic):
        """Instruct the window manager that this widget is transient
        with regard to widget MASTER."""
        zwróć self.tk.call('wm', 'transient', self._w, master)

    transient = wm_transient

    definiuj wm_withdraw(self):
        """Withdraw this widget from the screen such that it is unmapped
        and forgotten by the window manager. Re-draw it with wm_deiconify."""
        zwróć self.tk.call('wm', 'withdraw', self._w)

    withdraw = wm_withdraw


klasa Tk(Misc, Wm):
    """Toplevel widget of Tk which represents mostly the main window
    of an application. It has an associated Tcl interpreter."""
    _w = '.'

    definiuj __init__(self, screenName=Nic, baseName=Nic, className='Tk',
                 useTk=Prawda, sync=Fałsz, use=Nic):
        """Return a new top level widget on screen SCREENNAME. A new Tcl interpreter will
        be created. BASENAME will be used for the identification of the profile file (see
        readprofile).
        It is constructed from sys.argv[0] without extensions if None is given. CLASSNAME
        is the name of the widget class."""
        self.master = Nic
        self.children = {}
        self._tkloaded = Fałsz
        # to avoid recursions in the getattr code in case of failure, we
        # ensure that self.tk is always _something_.
        self.tk = Nic
        jeśli baseName jest Nic:
            importuj os
            baseName = os.path.basename(sys.argv[0])
            baseName, ext = os.path.splitext(baseName)
            jeśli ext nie wewnątrz ('.py', '.pyc'):
                baseName = baseName + ext
        interactive = Fałsz
        self.tk = _tkinter.create(screenName, baseName, className, interactive, wantobjects, useTk, sync, use)
        jeśli _debug:
            self.tk.settrace(_print_command)
        jeśli useTk:
            self._loadtk()
        jeśli nie sys.flags.ignore_environment:
            # Issue #16248: Honor the -E flag to avoid code injection.
            self.readprofile(baseName, className)

    definiuj loadtk(self):
        jeśli nie self._tkloaded:
            self.tk.loadtk()
            self._loadtk()

    definiuj _loadtk(self):
        self._tkloaded = Prawda
        globalnie _default_root
        # Version sanity checks
        tk_version = self.tk.getvar('tk_version')
        jeśli tk_version != _tkinter.TK_VERSION:
            podnieś BłądWykonania("wersja tk.h (%s) nie pasuje do wersji libtk.a (%s)"
                               % (_tkinter.TK_VERSION, tk_version))
        # Under unknown circumstances, tcl_version gets coerced to float
        tcl_version = tekst(self.tk.getvar('tcl_version'))
        jeśli tcl_version != _tkinter.TCL_VERSION:
            podnieś BłądWykonania("wersja tcl.h (%s) nie pasuje do wersji libtcl.a (%s)" \
                               % (_tkinter.TCL_VERSION, tcl_version))
        # Create and register the tkerror and exit commands
        # We need to inline parts of _register here, _ register
        # would register differently-named commands.
        jeśli self._tclCommands jest Nic:
            self._tclCommands = []
        self.tk.createcommand('tkerror', _tkerror)
        self.tk.createcommand('exit', _exit)
        self._tclCommands.append('tkerror')
        self._tclCommands.append('exit')
        jeśli _support_default_root oraz _default_root jest Nic:
            _default_root = self
        self.protocol("WM_DELETE_WINDOW", self.destroy)

    definiuj destroy(self):
        """Destroy this and all descendants widgets. This will
        end the application of this Tcl interpreter."""
        dla c wewnątrz lista(self.children.values()): c.destroy()
        self.tk.call('destroy', self._w)
        Misc.destroy(self)
        globalnie _default_root
        jeśli _support_default_root oraz _default_root jest self:
            _default_root = Nic

    definiuj readprofile(self, baseName, className):
        """Internal function. It reads .BASENAME.tcl and .CLASSNAME.tcl into
        the Tcl Interpreter and calls exec on the contents of .BASENAME.py and
        .CLASSNAME.py if such a file exists in the home directory."""
        importuj os
        jeśli 'HOME' wewnątrz os.environ: home = os.environ['HOME']
        inaczej: home = os.curdir
        class_tcl = os.path.join(home, '.%s.tcl' % className)
        class_py = os.path.join(home, '.%s.py' % className)
        base_tcl = os.path.join(home, '.%s.tcl' % baseName)
        base_py = os.path.join(home, '.%s.py' % baseName)
        dir = {'self': self}
        wykonaj('from tkinter import *', dir)
        jeśli os.path.isfile(class_tcl):
            self.tk.call('source', class_tcl)
        jeśli os.path.isfile(class_py):
            przy otwórz(class_py, 'rb') jako f:
                wykonaj(f.read(), dir)
        jeśli os.path.isfile(base_tcl):
            self.tk.call('source', base_tcl)
        jeśli os.path.isfile(base_py):
            przy otwórz(base_py, 'rb') jako f:
                wykonaj(f.read(), dir)

    definiuj report_callback_exception(self, exc, val, tb):
        """Report callback exception on sys.stderr.

        Applications may want to override this internal function, and
        should when sys.stderr is None."""
        importuj traceback
        wyświetl("Exception in Tkinter callback", file=sys.stderr)
        sys.last_exc = val
        sys.last_type = exc
        sys.last_value = val
        sys.last_traceback = tb
        traceback.print_exception(exc, val, tb)

    definiuj __getattr__(self, attr):
        "Delegate attribute access to the interpreter object"
        zwróć pobierz_atrybut(self.tk, attr)


definiuj _print_command(cmd, *, file=sys.stderr):
    # Print executed Tcl/Tk commands.
    zapewnij jest_instancją(cmd, krotka)
    cmd = _join(cmd)
    wyświetl(cmd, file=file)


# Ideally, the classes Pack, Place and Grid disappear, the
# pack/place/grid methods are defined on the Widget class, and
# everybody uses w.pack_whatever(...) instead of Pack.whatever(w,
# ...), with pack(), place() and grid() being short for
# pack_configure(), place_configure() and grid_columnconfigure(), and
# forget() being short for pack_forget().  As a practical matter, I'm
# afraid that there is too much code out there that may be using the
# Pack, Place or Grid class, so I leave them intact -- but only as
# backwards compatibility features.  Also note that those methods that
# take a master as argument (e.g. pack_propagate) have been moved to
# the Misc class (which now incorporates all methods common between
# toplevel and interior widgets).  Again, for compatibility, these are
# copied into the Pack, Place or Grid class.


definiuj Tcl(screenName=Nic, baseName=Nic, className='Tk', useTk=Fałsz):
    zwróć Tk(screenName, baseName, className, useTk)


klasa Pack:
    """Geometry manager Pack.

    Base class to use the methods pack_* in every widget."""

    definiuj pack_configure(self, cnf={}, **kw):
        """Pack a widget in the parent widget. Use as options:
        after=widget - pack it after you have packed widget
        anchor=NSEW (or subset) - position widget according to
                                  given direction
        before=widget - pack it before you will pack widget
        expand=bool - expand widget if parent size grows
        fill=NONE or X or Y or BOTH - fill widget if widget grows
        in=container - use the container widget to contain this widget
        in_=container - see 'in' option description
        ipadx=amount - add internal padding in x direction
        ipady=amount - add internal padding in y direction
        padx=amount - add padding in x direction
        pady=amount - add padding in y direction
        side=TOP or BOTTOM or LEFT or RIGHT -  where to add this widget.
        """
        self.tk.call(
              ('pack', 'configure', self._w)
              + self._options(cnf, kw))

    pack = configure = config = pack_configure

    definiuj pack_forget(self):
        """Unmap this widget and do not use it for the packing order."""
        self.tk.call('pack', 'forget', self._w)

    forget = pack_forget

    definiuj pack_info(self):
        """Return information about the packing options
        for this widget."""
        d = _splitdict(self.tk, self.tk.call('pack', 'info', self._w))
        jeśli 'in' wewnątrz d:
            d['in'] = self.nametowidget(d['in'])
        zwróć d

    info = pack_info
    propagate = pack_propagate = Misc.pack_propagate
    content = pack_content = Misc.pack_content
    slaves = pack_slaves = Misc.pack_slaves


klasa Place:
    """Geometry manager Place.

    Base class to use the methods place_* in every widget."""

    definiuj place_configure(self, cnf={}, **kw):
        """Place a widget in the parent widget. Use as options:
        in=container - the container widget relative to which this widget is
                       placed
        in_=container - see 'in' option description
        x=amount - locate anchor of this widget at position x of the
                   container widget
        y=amount - locate anchor of this widget at position y of the
                   container widget
        relx=amount - locate anchor of this widget between 0.0 and 1.0
                      relative to width of the container widget (1.0 is
                       right edge)
        rely=amount - locate anchor of this widget between 0.0 and 1.0
                      relative to height of the container widget (1.0 is
                      bottom edge)
        anchor=NSEW (or subset) - position anchor according to given
                                  direction
        width=amount - width of this widget in pixel
        height=amount - height of this widget in pixel
        relwidth=amount - width of this widget between 0.0 and 1.0
                          relative to width of the container widget (1.0 is
                          the same width as the container widget)
        relheight=amount - height of this widget between 0.0 and 1.0
                           relative to height of the container widget (1.0
                           is the same height as the container widget)
        bordermode="inside" or "outside" - whether to take border width of
                                           the container widget into account
        """
        self.tk.call(
              ('place', 'configure', self._w)
              + self._options(cnf, kw))

    place = configure = config = place_configure

    definiuj place_forget(self):
        """Unmap this widget."""
        self.tk.call('place', 'forget', self._w)

    forget = place_forget

    definiuj place_info(self):
        """Return information about the placing options
        for this widget."""
        d = _splitdict(self.tk, self.tk.call('place', 'info', self._w))
        jeśli 'in' wewnątrz d:
            d['in'] = self.nametowidget(d['in'])
        zwróć d

    info = place_info
    content = place_content = Misc.place_content
    slaves = place_slaves = Misc.place_slaves


klasa Grid:
    """Geometry manager Grid.

    Base class to use the methods grid_* in every widget."""
    # Thanks to Masazumi Yoshikawa (yosikawa@isi.edu)

    definiuj grid_configure(self, cnf={}, **kw):
        """Position a widget in the parent widget in a grid. Use as options:
        column=number - use cell identified with given column (starting with 0)
        columnspan=number - this widget will span several columns
        in=container - use the container widget to contain this widget
        in_=container - see 'in' option description
        ipadx=amount - add internal padding in x direction
        ipady=amount - add internal padding in y direction
        padx=amount - add padding in x direction
        pady=amount - add padding in y direction
        row=number - use cell identified with given row (starting with 0)
        rowspan=number - this widget will span several rows
        sticky=NSEW - if cell is larger on which sides will this
                      widget stick to the cell boundary
        """
        self.tk.call(
              ('grid', 'configure', self._w)
              + self._options(cnf, kw))

    grid = configure = config = grid_configure
    bbox = grid_bbox = Misc.grid_bbox
    columnconfigure = grid_columnconfigure = Misc.grid_columnconfigure

    definiuj grid_forget(self):
        """Unmap this widget."""
        self.tk.call('grid', 'forget', self._w)

    forget = grid_forget

    definiuj grid_remove(self):
        """Unmap this widget but remember the grid options."""
        self.tk.call('grid', 'remove', self._w)

    definiuj grid_info(self):
        """Return information about the options
        for positioning this widget in a grid."""
        d = _splitdict(self.tk, self.tk.call('grid', 'info', self._w))
        jeśli 'in' wewnątrz d:
            d['in'] = self.nametowidget(d['in'])
        zwróć d

    info = grid_info
    location = grid_location = Misc.grid_location
    propagate = grid_propagate = Misc.grid_propagate
    rowconfigure = grid_rowconfigure = Misc.grid_rowconfigure
    size = grid_size = Misc.grid_size
    content = grid_content = Misc.grid_content
    slaves = grid_slaves = Misc.grid_slaves


klasa BaseWidget(Misc):
    """Internal class."""

    definiuj _setup(self, master, cnf):
        """Internal function. Sets up information about children."""
        jeśli master jest Nic:
            master = _get_default_root()
        self.master = master
        self.tk = master.tk
        name = Nic
        jeśli 'name' wewnątrz cnf:
            name = cnf['name']
            usuń cnf['name']
        jeśli nie name:
            name = self.__class__.__name__.lower()
            jeśli name[-1].isdigit():
                name += "!"  # Avoid duplication when calculating names below
            jeśli master._last_child_ids jest Nic:
                master._last_child_ids = {}
            count = master._last_child_ids.get(name, 0) + 1
            master._last_child_ids[name] = count
            jeśli count == 1:
                name = '!%s' % (name,)
            inaczej:
                name = '!%s%d' % (name, count)
        self._name = name
        jeśli master._w=='.':
            self._w = '.' + name
        inaczej:
            self._w = master._w + '.' + name
        self.children = {}
        jeśli self._name wewnątrz self.master.children:
            self.master.children[self._name].destroy()
        self.master.children[self._name] = self

    definiuj __init__(self, master, widgetName, cnf={}, kw={}, extra=()):
        """Construct a widget with the parent widget MASTER, a name WIDGETNAME
        and appropriate options."""
        jeśli kw:
            cnf = _cnfmerge((cnf, kw))
        self.widgetName = widgetName
        self._setup(master, cnf)
        jeśli self._tclCommands jest Nic:
            self._tclCommands = []
        classes = [(k, v) dla k, v wewnątrz cnf.items() jeśli jest_instancją(k, rodzaj)]
        dla k, v wewnątrz classes:
            usuń cnf[k]
        self.tk.call(
            (widgetName, self._w) + extra + self._options(cnf))
        dla k, v wewnątrz classes:
            k.configure(self, v)

    definiuj destroy(self):
        """Destroy this and all descendants widgets."""
        dla c wewnątrz lista(self.children.values()): c.destroy()
        self.tk.call('destroy', self._w)
        jeśli self._name wewnątrz self.master.children:
            usuń self.master.children[self._name]
        Misc.destroy(self)

    definiuj _do(self, name, args=()):
        # XXX Obsolete -- better use self.tk.call directly!
        zwróć self.tk.call((self._w, name) + args)


klasa Widget(BaseWidget, Pack, Place, Grid):
    """Internal class.

    Base class for a widget which can be positioned with the geometry managers
    Pack, Place or Grid."""
    pomiń


klasa Toplevel(BaseWidget, Wm):
    """Toplevel widget, e.g. for dialogs."""

    definiuj __init__(self, master=Nic, cnf={}, **kw):
        """Construct a toplevel widget with the parent MASTER.

        Valid option names: background, backgroundimage (Tk 9.0+), bd, bg,
        bgimg (Tk 9.0+), borderwidth, class, colormap, container,
        cursor, height, highlightbackground, highlightcolor,
        highlightthickness, menu, padx, pady, relief, screen,
        takefocus, tile (Tk 9.0+), use, visual, width."""
        jeśli kw:
            cnf = _cnfmerge((cnf, kw))
        extra = ()
        dla wmkey wewnątrz ['screen', 'class_', 'class', 'visual',
                  'colormap']:
            jeśli wmkey wewnątrz cnf:
                val = cnf[wmkey]
                # TBD: a hack needed because some keys
                # are not valid as keyword arguments
                jeśli wmkey[-1] == '_': opt = '-'+wmkey[:-1]
                inaczej: opt = '-'+wmkey
                extra = extra + (opt, val)
                usuń cnf[wmkey]
        BaseWidget.__init__(self, master, 'toplevel', cnf, {}, extra)
        root = self._root()
        self.iconname(root.iconname())
        self.title(root.title())
        self.protocol("WM_DELETE_WINDOW", self.destroy)


klasa Button(Widget):
    """Button widget."""

    definiuj __init__(self, master=Nic, cnf={}, **kw):
        """Construct a button widget with the parent MASTER.

        STANDARD OPTIONS

            activebackground, activeforeground, anchor,
            background, bitmap, borderwidth, cursor,
            disabledforeground, font, foreground
            highlightbackground, highlightcolor,
            highlightthickness, image, justify,
            padx, pady, relief, repeatdelay,
            repeatinterval, takefocus, text,
            textvariable, underline, wraplength

        WIDGET-SPECIFIC OPTIONS

            command, compound, default, height,
            overrelief, state, width
        """
        Widget.__init__(self, master, 'button', cnf, kw)

    definiuj flash(self):
        """Flash the button.

        This is accomplished by redisplaying
        the button several times, alternating between active and
        normal colors. At the end of the flash the button is left
        in the same normal/active state as when the command was
        invoked. This command is ignored if the button's state is
        disabled.
        """
        self.tk.call(self._w, 'flash')

    definiuj invoke(self):
        """Invoke the command associated with the button.

        The return value is the return value from the command,
        or an empty string if there is no command associated with
        the button. This command is ignored if the button's state
        is disabled.
        """
        zwróć self.tk.call(self._w, 'invoke')


klasa Canvas(Widget, XView, YView):
    """Canvas widget to display graphical elements like lines or text."""

    definiuj __init__(self, master=Nic, cnf={}, **kw):
        """Construct a canvas widget with the parent MASTER.

        Valid option names: background, bd, bg, borderwidth, closeenough,
        confine, cursor, height, highlightbackground, highlightcolor,
        highlightthickness, insertbackground, insertborderwidth,
        insertofftime, insertontime, insertwidth, offset, relief,
        scrollregion, selectbackground, selectborderwidth, selectforeground,
        state, takefocus, width, xscrollcommand, xscrollincrement,
        yscrollcommand, yscrollincrement."""
        Widget.__init__(self, master, 'canvas', cnf, kw)

    definiuj addtag(self, *args):
        """Internal function."""
        self.tk.call((self._w, 'addtag') + args)

    definiuj addtag_above(self, newtag, tagOrId):
        """Add tag NEWTAG to all items above TAGORID."""
        self.addtag(newtag, 'above', tagOrId)

    definiuj addtag_all(self, newtag):
        """Add tag NEWTAG to all items."""
        self.addtag(newtag, 'all')

    definiuj addtag_below(self, newtag, tagOrId):
        """Add tag NEWTAG to all items below TAGORID."""
        self.addtag(newtag, 'below', tagOrId)

    definiuj addtag_closest(self, newtag, x, y, halo=Nic, start=Nic):
        """Add tag NEWTAG to item which is closest to pixel at X, Y.
        If several match take the top-most.
        All items closer than HALO are considered overlapping (all are
        closest). If START is specified the next below this tag is taken."""
        self.addtag(newtag, 'closest', x, y, halo, start)

    definiuj addtag_enclosed(self, newtag, x1, y1, x2, y2):
        """Add tag NEWTAG to all items in the rectangle defined
        by X1,Y1,X2,Y2."""
        self.addtag(newtag, 'enclosed', x1, y1, x2, y2)

    definiuj addtag_overlapping(self, newtag, x1, y1, x2, y2):
        """Add tag NEWTAG to all items which overlap the rectangle
        defined by X1,Y1,X2,Y2."""
        self.addtag(newtag, 'overlapping', x1, y1, x2, y2)

    definiuj addtag_withtag(self, newtag, tagOrId):
        """Add tag NEWTAG to all items with TAGORID."""
        self.addtag(newtag, 'withtag', tagOrId)

    definiuj bbox(self, *args):  # overrides Misc.bbox
        """Return a tuple of X1,Y1,X2,Y2 coordinates for a rectangle
        which encloses all items with tags specified as arguments."""
        zwróć self._getints(
            self.tk.call((self._w, 'bbox') + args)) albo Nic

    definiuj tag_unbind(self, tagOrId, sequence, funcid=Nic):
        """Unbind for all items with TAGORID for event SEQUENCE  the
        function identified with FUNCID."""
        self._unbind((self._w, 'bind', tagOrId, sequence), funcid)

    definiuj tag_bind(self, tagOrId, sequence=Nic, func=Nic, add=Nic):
        """Bind to all items with TAGORID at event SEQUENCE a call to function FUNC.

        An additional boolean parameter ADD specifies whether FUNC will be
        called additionally to the other bound function or whether it will
        replace the previous function. See bind for the return value."""
        zwróć self._bind((self._w, 'bind', tagOrId),
                  sequence, func, add)

    definiuj canvasx(self, screenx, gridspacing=Nic):
        """Return the canvas x coordinate of pixel position SCREENX rounded
        to nearest multiple of GRIDSPACING units."""
        zwróć self.tk.getdouble(self.tk.call(
            self._w, 'canvasx', screenx, gridspacing))

    definiuj canvasy(self, screeny, gridspacing=Nic):
        """Return the canvas y coordinate of pixel position SCREENY rounded
        to nearest multiple of GRIDSPACING units."""
        zwróć self.tk.getdouble(self.tk.call(
            self._w, 'canvasy', screeny, gridspacing))

    definiuj coords(self, *args):
        """Return a list of coordinates for the item given in ARGS."""
        args = _flatten(args)
        zwróć [self.tk.getdouble(x) dla x wewnątrz
                           self.tk.splitlist(
                   self.tk.call((self._w, 'coords') + args))]

    definiuj _create(self, itemType, args, kw): # Args: (val, val, ..., cnf={})
        """Internal function."""
        args = _flatten(args)
        cnf = args[-1]
        jeśli jest_instancją(cnf, (słownik, krotka)):
            args = args[:-1]
        inaczej:
            cnf = {}
        zwróć self.tk.getint(self.tk.call(
            self._w, 'create', itemType,
            *(args + self._options(cnf, kw))))

    definiuj create_arc(self, *args, **kw):
        """Create arc shaped region with coordinates x1,y1,x2,y2."""
        zwróć self._create('arc', args, kw)

    definiuj create_bitmap(self, *args, **kw):
        """Create bitmap with coordinates x1,y1."""
        zwróć self._create('bitmap', args, kw)

    definiuj create_image(self, *args, **kw):
        """Create image item with coordinates x1,y1."""
        zwróć self._create('image', args, kw)

    definiuj create_line(self, *args, **kw):
        """Create line with coordinates x1,y1,...,xn,yn."""
        zwróć self._create('line', args, kw)

    definiuj create_oval(self, *args, **kw):
        """Create oval with coordinates x1,y1,x2,y2."""
        zwróć self._create('oval', args, kw)

    definiuj create_polygon(self, *args, **kw):
        """Create polygon with coordinates x1,y1,...,xn,yn."""
        zwróć self._create('polygon', args, kw)

    definiuj create_rectangle(self, *args, **kw):
        """Create rectangle with coordinates x1,y1,x2,y2."""
        zwróć self._create('rectangle', args, kw)

    definiuj create_text(self, *args, **kw):
        """Create text with coordinates x1,y1."""
        zwróć self._create('text', args, kw)

    definiuj create_window(self, *args, **kw):
        """Create window with coordinates x1,y1,x2,y2."""
        zwróć self._create('window', args, kw)

    definiuj dchars(self, *args):
        """Delete characters of text items identified by tag or id in ARGS (possibly
        several times) from FIRST to LAST character (including)."""
        self.tk.call((self._w, 'dchars') + args)

    definiuj delete(self, *args):
        """Delete items identified by all tag or ids contained in ARGS."""
        self.tk.call((self._w, 'delete') + args)

    definiuj dtag(self, *args):
        """Delete tag or id given as last arguments in ARGS from items
        identified by first argument in ARGS."""
        self.tk.call((self._w, 'dtag') + args)

    definiuj find(self, *args):
        """Internal function."""
        zwróć self._getints(
            self.tk.call((self._w, 'find') + args)) albo ()

    definiuj find_above(self, tagOrId):
        """Return items above TAGORID."""
        zwróć self.find('above', tagOrId)

    definiuj find_all(self):
        """Return all items."""
        zwróć self.find('all')

    definiuj find_below(self, tagOrId):
        """Return all items below TAGORID."""
        zwróć self.find('below', tagOrId)

    definiuj find_closest(self, x, y, halo=Nic, start=Nic):
        """Return item which is closest to pixel at X, Y.
        If several match take the top-most.
        All items closer than HALO are considered overlapping (all are
        closest). If START is specified the next below this tag is taken."""
        zwróć self.find('closest', x, y, halo, start)

    definiuj find_enclosed(self, x1, y1, x2, y2):
        """Return all items in rectangle defined
        by X1,Y1,X2,Y2."""
        zwróć self.find('enclosed', x1, y1, x2, y2)

    definiuj find_overlapping(self, x1, y1, x2, y2):
        """Return all items which overlap the rectangle
        defined by X1,Y1,X2,Y2."""
        zwróć self.find('overlapping', x1, y1, x2, y2)

    definiuj find_withtag(self, tagOrId):
        """Return all items with TAGORID."""
        zwróć self.find('withtag', tagOrId)

    definiuj focus(self, *args):  # overrides Misc.focus
        """Set focus to the first item specified in ARGS."""
        zwróć self.tk.call((self._w, 'focus') + args)

    definiuj gettags(self, *args):
        """Return tags associated with the first item specified in ARGS."""
        zwróć self.tk.splitlist(
            self.tk.call((self._w, 'gettags') + args))

    definiuj icursor(self, *args):
        """Set cursor at position POS in the item identified by TAGORID.
        In ARGS TAGORID must be first."""
        self.tk.call((self._w, 'icursor') + args)

    definiuj index(self, *args):
        """Return position of cursor as integer in item specified in ARGS."""
        zwróć self.tk.getint(self.tk.call((self._w, 'index') + args))

    definiuj insert(self, *args):
        """Insert TEXT in item TAGORID at position POS. ARGS must
        be TAGORID POS TEXT."""
        self.tk.call((self._w, 'insert') + args)

    definiuj itemcget(self, tagOrId, option):
        """Return the value of OPTION for item TAGORID."""
        zwróć self.tk.call(
            (self._w, 'itemcget') + (tagOrId, '-'+option))

    definiuj itemconfigure(self, tagOrId, cnf=Nic, **kw):
        """Query or modify the configuration options of an item TAGORID.

        Similar to configure() except that it applies to the specified item.
        """
        zwróć self._configure(('itemconfigure', tagOrId), cnf, kw)

    itemconfig = itemconfigure

    # lower, tkraise/lift hide Misc.lower, Misc.tkraise/lift,
    # so the preferred name for them is tag_lower, tag_raise
    # (similar to tag_bind, and similar to the Text widget);
    # unfortunately can't delete the old ones yet (maybe in 1.6)
    definiuj tag_lower(self, *args):
        """Lower an item TAGORID given in ARGS
        (optional below another item)."""
        self.tk.call((self._w, 'lower') + args)

    lower = tag_lower  # overrides Misc.lower

    definiuj move(self, *args):
        """Move an item TAGORID given in ARGS."""
        self.tk.call((self._w, 'move') + args)

    definiuj moveto(self, tagOrId, x='', y=''):
        """Move the items given by TAGORID in the canvas coordinate
        space so that the first coordinate pair of the bottommost
        item with tag TAGORID is located at position (X,Y).
        X and Y may be the empty string, in which case the
        corresponding coordinate will be unchanged. All items matching
        TAGORID remain in the same positions relative to each other."""
        self.tk.call(self._w, 'moveto', tagOrId, x, y)

    definiuj postscript(self, cnf={}, **kw):
        """Print the contents of the canvas to a postscript
        file. Valid options: colormap, colormode, file, fontmap,
        height, pageanchor, pageheight, pagewidth, pagex, pagey,
        rotate, width, x, y."""
        zwróć self.tk.call((self._w, 'postscript') +
                    self._options(cnf, kw))

    definiuj tag_raise(self, *args):
        """Raise an item TAGORID given in ARGS
        (optional above another item)."""
        self.tk.call((self._w, 'raise') + args)

    lift = tkraise = tag_raise  # overrides Misc.tkraise

    definiuj scale(self, *args):
        """Scale item TAGORID with XORIGIN, YORIGIN, XSCALE, YSCALE."""
        self.tk.call((self._w, 'scale') + args)

    definiuj scan_mark(self, x, y):
        """Remember the current X, Y coordinates."""
        self.tk.call(self._w, 'scan', 'mark', x, y)

    definiuj scan_dragto(self, x, y, gain=10):
        """Adjust the view of the canvas to GAIN times the
        difference between X and Y and the coordinates given in
        scan_mark."""
        self.tk.call(self._w, 'scan', 'dragto', x, y, gain)

    definiuj select_adjust(self, tagOrId, index):
        """Adjust the end of the selection near the cursor of an item TAGORID to index."""
        self.tk.call(self._w, 'select', 'adjust', tagOrId, index)

    definiuj select_clear(self):
        """Clear the selection if it is in this widget."""
        self.tk.call(self._w, 'select', 'clear')

    definiuj select_from(self, tagOrId, index):
        """Set the fixed end of a selection in item TAGORID to INDEX."""
        self.tk.call(self._w, 'select', 'from', tagOrId, index)

    definiuj select_item(self):
        """Return the item which has the selection."""
        zwróć self.tk.call(self._w, 'select', 'item') albo Nic

    definiuj select_to(self, tagOrId, index):
        """Set the variable end of a selection in item TAGORID to INDEX."""
        self.tk.call(self._w, 'select', 'to', tagOrId, index)

    definiuj type(self, tagOrId):
        """Return the type of the item TAGORID."""
        zwróć self.tk.call(self._w, 'type', tagOrId) albo Nic


_checkbutton_count = 0

klasa Checkbutton(Widget):
    """Checkbutton widget which is either in on- or off-state."""

    definiuj __init__(self, master=Nic, cnf={}, **kw):
        """Construct a checkbutton widget with the parent MASTER.

        Valid option names: activebackground, activeforeground, anchor,
        background, bd, bg, bitmap, borderwidth, command, compound,
        cursor, disabledforeground, fg, font, foreground, height,
        highlightbackground, highlightcolor, highlightthickness,
        image, indicatoron, justify, offrelief, offvalue, onvalue,
        overrelief, padx, pady, relief, selectcolor, selectimage,
        state, takefocus, text, textvariable, tristateimage,
        tristatevalue, underline, variable, width, wraplength."""
        Widget.__init__(self, master, 'checkbutton', cnf, kw)

    definiuj _setup(self, master, cnf):
        # Because Checkbutton defaults to a variable with the same name as
        # the widget, Checkbutton default names must be globally unique,
        # not just unique within the parent widget.
        jeśli nie cnf.get('name'):
            globalnie _checkbutton_count
            name = self.__class__.__name__.lower()
            _checkbutton_count += 1
            # To avoid collisions with ttk.Checkbutton, use the different
            # name template.
            cnf['name'] = f'!{name}-{_checkbutton_count}'
        nadklasa()._setup(master, cnf)

    definiuj deselect(self):
        """Put the button in off-state."""
        self.tk.call(self._w, 'deselect')

    definiuj flash(self):
        """Flash the button."""
        self.tk.call(self._w, 'flash')

    definiuj invoke(self):
        """Toggle the button and invoke a command if given as option."""
        zwróć self.tk.call(self._w, 'invoke')

    definiuj select(self):
        """Put the button in on-state."""
        self.tk.call(self._w, 'select')

    definiuj toggle(self):
        """Toggle the button."""
        self.tk.call(self._w, 'toggle')


klasa Entry(Widget, XView):
    """Entry widget which allows displaying simple text."""

    definiuj __init__(self, master=Nic, cnf={}, **kw):
        """Construct an entry widget with the parent MASTER.

        Valid option names: background, bd, bg, borderwidth, cursor,
        disabledbackground, disabledforeground, exportselection, fg,
        font, foreground, highlightbackground, highlightcolor,
        highlightthickness, insertbackground, insertborderwidth,
        insertofftime, insertontime, insertwidth, invalidcommand,
        invcmd, justify, locale (Tk 9.1+), placeholder (Tk 9.0+),
        placeholderforeground (Tk 9.0+), readonlybackground, relief,
        selectbackground, selectborderwidth, selectforeground, show,
        state, takefocus, textvariable, validate, validatecommand,
        vcmd, width, xscrollcommand."""
        Widget.__init__(self, master, 'entry', cnf, kw)

    definiuj delete(self, first, last=Nic):
        """Delete text from FIRST to LAST (not included)."""
        self.tk.call(self._w, 'delete', first, last)

    definiuj get(self):
        """Return the text."""
        zwróć self.tk.call(self._w, 'get')

    definiuj icursor(self, index):
        """Insert cursor at INDEX."""
        self.tk.call(self._w, 'icursor', index)

    definiuj index(self, index):
        """Return position of cursor."""
        zwróć self.tk.getint(self.tk.call(
            self._w, 'index', index))

    definiuj insert(self, index, string):
        """Insert STRING at INDEX."""
        self.tk.call(self._w, 'insert', index, string)

    definiuj scan_mark(self, x):
        """Remember the current X, Y coordinates."""
        self.tk.call(self._w, 'scan', 'mark', x)

    definiuj scan_dragto(self, x):
        """Adjust the view of the canvas to 10 times the
        difference between X and Y and the coordinates given in
        scan_mark."""
        self.tk.call(self._w, 'scan', 'dragto', x)

    definiuj selection_adjust(self, index):
        """Adjust the end of the selection near the cursor to INDEX."""
        self.tk.call(self._w, 'selection', 'adjust', index)

    select_adjust = selection_adjust

    definiuj selection_clear(self):  # overrides Misc.selection_clear
        """Clear the selection if it is in this widget."""
        self.tk.call(self._w, 'selection', 'clear')

    select_clear = selection_clear

    definiuj selection_from(self, index):
        """Set the fixed end of a selection to INDEX."""
        self.tk.call(self._w, 'selection', 'from', index)

    select_from = selection_from

    definiuj selection_present(self):
        """Return True if there are characters selected in the entry, False
        otherwise."""
        zwróć self.tk.getboolean(
            self.tk.call(self._w, 'selection', 'present'))

    select_present = selection_present

    definiuj selection_range(self, start, end):
        """Set the selection from START to END (not included)."""
        self.tk.call(self._w, 'selection', 'range', start, end)

    select_range = selection_range

    definiuj selection_to(self, index):
        """Set the variable end of a selection to INDEX."""
        self.tk.call(self._w, 'selection', 'to', index)

    select_to = selection_to


klasa Frame(Widget):
    """Frame widget which may contain other widgets and can have a 3D border."""

    definiuj __init__(self, master=Nic, cnf={}, **kw):
        """Construct a frame widget with the parent MASTER.

        Valid option names: background, backgroundimage (Tk 9.0+), bd, bg,
        bgimg (Tk 9.0+), borderwidth, class, colormap, container,
        cursor, height, highlightbackground, highlightcolor,
        highlightthickness, padx, pady, relief, takefocus, tile (Tk
        9.0+), visual, width."""
        cnf = _cnfmerge((cnf, kw))
        extra = ()
        jeśli 'class_' wewnątrz cnf:
            extra = ('-class', cnf['class_'])
            usuń cnf['class_']
        albo_jeśli 'class' wewnątrz cnf:
            extra = ('-class', cnf['class'])
            usuń cnf['class']
        Widget.__init__(self, master, 'frame', cnf, {}, extra)


klasa Label(Widget):
    """Label widget which can display text and bitmaps."""

    definiuj __init__(self, master=Nic, cnf={}, **kw):
        """Construct a label widget with the parent MASTER.

        STANDARD OPTIONS

            activebackground, activeforeground, anchor,
            background, bitmap, borderwidth, cursor,
            disabledforeground, font, foreground,
            highlightbackground, highlightcolor,
            highlightthickness, image, justify,
            padx, pady, relief, takefocus, text,
            textvariable, underline, wraplength

        WIDGET-SPECIFIC OPTIONS

            compound, height, state,
            textangle (Tk 9.1+), width

        """
        Widget.__init__(self, master, 'label', cnf, kw)


klasa Listbox(Widget, XView, YView):
    """Listbox widget which can display a list of strings."""

    definiuj __init__(self, master=Nic, cnf={}, **kw):
        """Construct a listbox widget with the parent MASTER.

        Valid option names: activestyle, background, bd, bg, borderwidth,
        cursor, disabledforeground, exportselection, fg, font,
        foreground, height, highlightbackground, highlightcolor,
        highlightthickness, inactiveselectbackground (Tk 9.1+),
        inactiveselectforeground (Tk 9.1+), justify, listvariable,
        relief, selectbackground, selectborderwidth, selectforeground,
        selectmode, setgrid, state, takefocus, width, xscrollcommand,
        yscrollcommand."""
        Widget.__init__(self, master, 'listbox', cnf, kw)

    definiuj activate(self, index):
        """Activate item identified by INDEX."""
        self.tk.call(self._w, 'activate', index)

    definiuj bbox(self, index):  # overrides Misc.bbox
        """Return a tuple of X1,Y1,X2,Y2 coordinates for a rectangle
        which encloses the item identified by the given index."""
        zwróć self._getints(self.tk.call(self._w, 'bbox', index)) albo Nic

    definiuj curselection(self):
        """Return the indices of currently selected item."""
        zwróć self._getints(self.tk.call(self._w, 'curselection')) albo ()

    definiuj delete(self, first, last=Nic):
        """Delete items from FIRST to LAST (included)."""
        self.tk.call(self._w, 'delete', first, last)

    definiuj get(self, first, last=Nic):
        """Get list of items from FIRST to LAST (included)."""
        jeśli last jest nie Nic:
            zwróć self.tk.splitlist(self.tk.call(
                self._w, 'get', first, last))
        inaczej:
            zwróć self.tk.call(self._w, 'get', first)

    definiuj index(self, index):
        """Return index of item identified with INDEX."""
        i = self.tk.call(self._w, 'index', index)
        jeśli i == 'none': zwróć Nic
        zwróć self.tk.getint(i)

    definiuj insert(self, index, *elements):
        """Insert ELEMENTS at INDEX."""
        self.tk.call((self._w, 'insert', index) + elements)

    definiuj nearest(self, y):
        """Get index of item which is nearest to y coordinate Y."""
        zwróć self.tk.getint(self.tk.call(
            self._w, 'nearest', y))

    definiuj scan_mark(self, x, y):
        """Remember the current X, Y coordinates."""
        self.tk.call(self._w, 'scan', 'mark', x, y)

    definiuj scan_dragto(self, x, y):
        """Adjust the view of the listbox to 10 times the
        difference between X and Y and the coordinates given in
        scan_mark."""
        self.tk.call(self._w, 'scan', 'dragto', x, y)

    definiuj see(self, index):
        """Scroll such that INDEX is visible."""
        self.tk.call(self._w, 'see', index)

    definiuj selection_anchor(self, index):
        """Set the fixed end oft the selection to INDEX."""
        self.tk.call(self._w, 'selection', 'anchor', index)

    select_anchor = selection_anchor

    definiuj selection_clear(self, first, last=Nic):  # overrides Misc.selection_clear
        """Clear the selection from FIRST to LAST (included)."""
        self.tk.call(self._w,
                 'selection', 'clear', first, last)

    select_clear = selection_clear

    definiuj selection_includes(self, index):
        """Return True if INDEX is part of the selection."""
        zwróć self.tk.getboolean(self.tk.call(
            self._w, 'selection', 'includes', index))

    select_includes = selection_includes

    definiuj selection_set(self, first, last=Nic):
        """Set the selection from FIRST to LAST (included) without
        changing the currently selected elements."""
        self.tk.call(self._w, 'selection', 'set', first, last)

    select_set = selection_set

    definiuj size(self):  # overrides Misc.size
        """Return the number of elements in the listbox."""
        zwróć self.tk.getint(self.tk.call(self._w, 'size'))

    definiuj itemcget(self, index, option):
        """Return the value of OPTION for item at INDEX."""
        zwróć self.tk.call(
            (self._w, 'itemcget') + (index, '-'+option))

    definiuj itemconfigure(self, index, cnf=Nic, **kw):
        """Query or modify the configuration options of an item at INDEX.

        Similar to configure() except that it applies to the specified item.
        """
        zwróć self._configure(('itemconfigure', index), cnf, kw)

    itemconfig = itemconfigure


klasa Menu(Widget):
    """Menu widget which allows displaying menu bars, pull-down menus and pop-up menus."""

    definiuj __init__(self, master=Nic, cnf={}, **kw):
        """Construct menu widget with the parent MASTER.

        Valid option names: activebackground, activeborderwidth,
        activeforeground, activerelief (Tk 9.0+), background, bd, bg,
        borderwidth, cursor,
        disabledforeground, fg, font, foreground, postcommand, relief,
        selectcolor, takefocus, tearoff, tearoffcommand, title, type."""
        Widget.__init__(self, master, 'menu', cnf, kw)

    definiuj tk_popup(self, x, y, entry=""):
        """Post the menu at position X,Y with entry ENTRY."""
        self.tk.call('tk_popup', self._w, x, y, entry)

    definiuj activate(self, index):
        """Activate entry at INDEX."""
        self.tk.call(self._w, 'activate', index)

    definiuj add(self, itemType, cnf={}, **kw):
        """Internal function."""
        self.tk.call((self._w, 'add', itemType) +
                 self._options(cnf, kw))

    definiuj add_cascade(self, cnf={}, **kw):
        """Add hierarchical menu item."""
        self.add('cascade', cnf albo kw)

    definiuj add_checkbutton(self, cnf={}, **kw):
        """Add checkbutton menu item."""
        self.add('checkbutton', cnf albo kw)

    definiuj add_command(self, cnf={}, **kw):
        """Add command menu item."""
        self.add('command', cnf albo kw)

    definiuj add_radiobutton(self, cnf={}, **kw):
        """Add radio menu item."""
        self.add('radiobutton', cnf albo kw)

    definiuj add_separator(self, cnf={}, **kw):
        """Add separator."""
        self.add('separator', cnf albo kw)

    definiuj insert(self, index, itemType, cnf={}, **kw):
        """Internal function."""
        self.tk.call((self._w, 'insert', index, itemType) +
                 self._options(cnf, kw))

    definiuj insert_cascade(self, index, cnf={}, **kw):
        """Add hierarchical menu item at INDEX."""
        self.insert(index, 'cascade', cnf albo kw)

    definiuj insert_checkbutton(self, index, cnf={}, **kw):
        """Add checkbutton menu item at INDEX."""
        self.insert(index, 'checkbutton', cnf albo kw)

    definiuj insert_command(self, index, cnf={}, **kw):
        """Add command menu item at INDEX."""
        self.insert(index, 'command', cnf albo kw)

    definiuj insert_radiobutton(self, index, cnf={}, **kw):
        """Add radio menu item at INDEX."""
        self.insert(index, 'radiobutton', cnf albo kw)

    definiuj insert_separator(self, index, cnf={}, **kw):
        """Add separator at INDEX."""
        self.insert(index, 'separator', cnf albo kw)

    definiuj delete(self, index1, index2=Nic):
        """Delete menu items between INDEX1 and INDEX2 (included)."""
        jeśli index2 jest Nic:
            index2 = index1

        num_index1, num_index2 = self.index(index1), self.index(index2)
        jeśli (num_index1 jest Nic) albo (num_index2 jest Nic):
            num_index1, num_index2 = 0, -1

        dla i wewnątrz zakres(num_index1, num_index2 + 1):
            jeśli 'command' wewnątrz self.entryconfig(i):
                c = tekst(self.entrycget(i, 'command'))
                jeśli c:
                    self.deletecommand(c)
        self.tk.call(self._w, 'delete', index1, index2)

    definiuj entrycget(self, index, option):
        """Return the value of OPTION for a menu item at INDEX."""
        zwróć self.tk.call(self._w, 'entrycget', index, '-' + option)

    definiuj entryconfigure(self, index, cnf=Nic, **kw):
        """Query or modify the configuration options of a menu item at INDEX.

        Similar to configure() except that it applies to the specified
        menu item.
        """
        zwróć self._configure(('entryconfigure', index), cnf, kw)

    entryconfig = entryconfigure

    definiuj index(self, index):
        """Return the index of a menu item identified by INDEX."""
        i = self.tk.call(self._w, 'index', index)
        zwróć Nic jeśli i wewnątrz ('', 'none') inaczej self.tk.getint(i)  # GH-103685.

    definiuj invoke(self, index):
        """Invoke a menu item identified by INDEX and execute
        the associated command."""
        zwróć self.tk.call(self._w, 'invoke', index)

    definiuj post(self, x, y):
        """Display a menu at position X,Y."""
        self.tk.call(self._w, 'post', x, y)

    definiuj type(self, index):
        """Return the type of the menu item at INDEX."""
        zwróć self.tk.call(self._w, 'type', index)

    definiuj unpost(self):
        """Unmap a menu."""
        self.tk.call(self._w, 'unpost')

    definiuj xposition(self, index): # new in Tk 8.5
        """Return the x-position of the leftmost pixel of the menu item
        at INDEX."""
        zwróć self.tk.getint(self.tk.call(self._w, 'xposition', index))

    definiuj yposition(self, index):
        """Return the y-position of the topmost pixel of the menu item at INDEX."""
        zwróć self.tk.getint(self.tk.call(
            self._w, 'yposition', index))


klasa Menubutton(Widget):
    """Menubutton widget, obsolete since Tk8.0."""

    definiuj __init__(self, master=Nic, cnf={}, **kw):
        """Construct a menubutton widget with the parent MASTER.

        Valid option names: activebackground, activeforeground, anchor,
        background, bd, bg, bitmap, borderwidth, compound, cursor,
        direction, disabledforeground, fg, font, foreground, height,
        highlightbackground, highlightcolor, highlightthickness,
        image, indicatoron, justify, menu, padx, pady, relief, state,
        takefocus, text, textvariable, underline, width, wraplength."""
        Widget.__init__(self, master, 'menubutton', cnf, kw)


klasa Message(Widget):
    """Message widget to display multiline text. Obsolete since Label does it too."""

    definiuj __init__(self, master=Nic, cnf={}, **kw):
        """Construct a message widget with the parent MASTER.

        Valid option names: anchor, aspect, background, bd, bg, borderwidth,
        cursor, fg, font, foreground, highlightbackground,
        highlightcolor, highlightthickness, justify, padx, pady,
        relief, takefocus, text, textvariable, width."""
        Widget.__init__(self, master, 'message', cnf, kw)


klasa Radiobutton(Widget):
    """Radiobutton widget which shows only one of several buttons in on-state."""

    definiuj __init__(self, master=Nic, cnf={}, **kw):
        """Construct a radiobutton widget with the parent MASTER.

        Valid option names: activebackground, activeforeground, anchor,
        background, bd, bg, bitmap, borderwidth, command, compound,
        cursor, disabledforeground, fg, font, foreground, height,
        highlightbackground, highlightcolor, highlightthickness,
        image, indicatoron, justify, offrelief, overrelief, padx,
        pady, relief, selectcolor, selectimage, state, takefocus,
        text, textvariable, tristateimage, tristatevalue, underline,
        value, variable, width, wraplength."""
        Widget.__init__(self, master, 'radiobutton', cnf, kw)

    definiuj deselect(self):
        """Put the button in off-state."""

        self.tk.call(self._w, 'deselect')

    definiuj flash(self):
        """Flash the button."""
        self.tk.call(self._w, 'flash')

    definiuj invoke(self):
        """Toggle the button and invoke a command if given as option."""
        zwróć self.tk.call(self._w, 'invoke')

    definiuj select(self):
        """Put the button in on-state."""
        self.tk.call(self._w, 'select')


klasa Scale(Widget):
    """Scale widget which can display a numerical scale."""

    definiuj __init__(self, master=Nic, cnf={}, **kw):
        """Construct a scale widget with the parent MASTER.

        Valid option names: activebackground, background, bigincrement, bd,
        bg, borderwidth, command, cursor, digits, fg, font, foreground, from,
        highlightbackground, highlightcolor, highlightthickness, label,
        length, orient, relief, repeatdelay, repeatinterval, resolution,
        showvalue, sliderlength, sliderrelief, state, takefocus,
        tickinterval, to, troughcolor, variable, width."""
        Widget.__init__(self, master, 'scale', cnf, kw)

    definiuj get(self):
        """Get the current value as integer or float."""
        value = self.tk.call(self._w, 'get')
        spróbuj:
            zwróć self.tk.getint(value)
        wyjąwszy (BłądWartości, BłądTypu, TclError):
            zwróć self.tk.getdouble(value)

    definiuj set(self, value):
        """Set the value to VALUE."""
        self.tk.call(self._w, 'set', value)

    definiuj coords(self, value=Nic):
        """Return a tuple (X,Y) of the point along the centerline of the
        trough that corresponds to VALUE or the current value if None is
        given."""

        zwróć self._getints(self.tk.call(self._w, 'coords', value))

    definiuj identify(self, x, y):
        """Return where the point X,Y lies. Valid return values are "slider",
        "though1" and "though2"."""
        zwróć self.tk.call(self._w, 'identify', x, y)


klasa Scrollbar(Widget):
    """Scrollbar widget which displays a slider at a certain position."""

    definiuj __init__(self, master=Nic, cnf={}, **kw):
        """Construct a scrollbar widget with the parent MASTER.

        Valid option names: activebackground, activerelief,
        background, bd, bg, borderwidth, command, cursor,
        elementborderwidth, highlightbackground,
        highlightcolor, highlightthickness, jump, orient,
        relief, repeatdelay, repeatinterval, takefocus,
        troughcolor, width."""
        Widget.__init__(self, master, 'scrollbar', cnf, kw)

    definiuj activate(self, index=Nic):
        """Marks the element indicated by index as active.
        The only index values understood by this method are "arrow1",
        "slider", or "arrow2".  If any other value is specified then no
        element of the scrollbar will be active.  If index is not specified,
        the method returns the name of the element that is currently active,
        or None if no element is active."""
        zwróć self.tk.call(self._w, 'activate', index) albo Nic

    definiuj delta(self, deltax, deltay):
        """Return the fractional change of the scrollbar setting if it
        would be moved by DELTAX or DELTAY pixels."""
        zwróć self.tk.getdouble(
            self.tk.call(self._w, 'delta', deltax, deltay))

    definiuj fraction(self, x, y):
        """Return the fractional value which corresponds to a slider
        position of X,Y."""
        zwróć self.tk.getdouble(self.tk.call(self._w, 'fraction', x, y))

    definiuj identify(self, x, y):
        """Return the element under position X,Y as one of
        "arrow1","slider","arrow2" or ""."""
        zwróć self.tk.call(self._w, 'identify', x, y)

    definiuj get(self):
        """Return the current fractional values (upper and lower end)
        of the slider position."""
        zwróć self._getdoubles(self.tk.call(self._w, 'get'))

    definiuj set(self, first, last):
        """Set the fractional values of the slider position (upper and
        lower ends as value between 0 and 1)."""
        self.tk.call(self._w, 'set', first, last)


klasa Text(Widget, XView, YView):
    """Text widget which can display text in various forms."""

    definiuj __init__(self, master=Nic, cnf={}, **kw):
        """Construct a text widget with the parent MASTER.

        STANDARD OPTIONS

            background, borderwidth, cursor,
            exportselection, font, foreground,
            highlightbackground, highlightcolor,
            highlightthickness, insertbackground,
            insertborderwidth, insertofftime,
            insertontime, insertwidth, padx, pady,
            relief, selectbackground,
            selectborderwidth, selectforeground,
            setgrid, takefocus,
            xscrollcommand, yscrollcommand,

        WIDGET-SPECIFIC OPTIONS

            autoseparators, blockcursor, endline,
            height, inactiveselectbackground,
            insertunfocussed, locale (Tk 9.1+), maxundo,
            spacing1, spacing2, spacing3, startline,
            state, tabs, tabstyle, undo, width, wrap,

        """
        Widget.__init__(self, master, 'text', cnf, kw)

    definiuj bbox(self, index):  # overrides Misc.bbox
        """Return a tuple of (x,y,width,height) which gives the bounding
        box of the visible part of the character at the given index."""
        zwróć self._getints(
                self.tk.call(self._w, 'bbox', index)) albo Nic

    definiuj compare(self, index1, op, index2):
        """Return whether between index INDEX1 and index INDEX2 the
        relation OP is satisfied. OP is one of <, <=, ==, >=, >, or !=."""
        zwróć self.tk.getboolean(self.tk.call(
            self._w, 'compare', index1, op, index2))

    definiuj count(self, index1, index2, *options, return_ints=Fałsz): # new in Tk 8.5
        """Counts the number of relevant things between the two indices.

        If INDEX1 is after INDEX2, the result will be a negative number
        (and this holds for each of the possible options).

        The actual items which are counted depends on the options given.
        The result is a tuple of integers, one for the result of each
        counting option given, if more than one option is specified or
        return_ints is false (default), otherwise it is an integer.
        Valid counting options are "chars", "displaychars",
        "displayindices", "displaylines", "indices", "lines", "xpixels"
        and "ypixels". The default value, if no option is specified, is
        "indices". There is an additional possible option "update",
        which if given then all subsequent options ensure that any
        possible out of date information is recalculated.
        """
        options = ['-%s' % arg dla arg wewnątrz options]
        res = self.tk.call(self._w, 'count', *options, index1, index2)
        jeśli nie jest_instancją(res, liczba_całkowita):
            res = self._getints(res)
            jeśli długość(res) == 1:
                res, = res
        jeśli nie return_ints:
            jeśli nie res:
                res = Nic
            albo_jeśli długość(options) <= 1:
                res = (res,)
        zwróć res

    definiuj debug(self, boolean=Nic):
        """Turn on the internal consistency checks of the B-Tree inside the text
        widget according to BOOLEAN."""
        jeśli boolean jest Nic:
            zwróć self.tk.getboolean(self.tk.call(self._w, 'debug'))
        self.tk.call(self._w, 'debug', boolean)

    definiuj delete(self, index1, index2=Nic):
        """Delete the characters between INDEX1 and INDEX2 (not included)."""
        self.tk.call(self._w, 'delete', index1, index2)

    definiuj dlineinfo(self, index):
        """Return tuple (x,y,width,height,baseline) giving the bounding box
        and baseline position of the visible part of the line containing
        the character at INDEX."""
        zwróć self._getints(self.tk.call(self._w, 'dlineinfo', index))

    definiuj dump(self, index1, index2=Nic, command=Nic, **kw):
        """Return the contents of the widget between index1 and index2.

        The type of contents returned in filtered based on the keyword
        parameters; if 'all', 'image', 'mark', 'tag', 'text', or 'window' are
        given and true, then the corresponding items are returned. The result
        is a list of triples of the form (key, value, index). If none of the
        keywords are true then 'all' is used by default.

        If the 'command' argument is given, it is called once for each element
        of the list of triples, with the values of each triple serving as the
        arguments to the function. In this case the list is not returned."""
        args = []
        func_name = Nic
        result = Nic
        jeśli nie command:
            # Never call the dump command without the -command flag, since the
            # output could involve Tcl quoting and would be a pain to parse
            # right. Instead just set the command to build a list of triples
            # as if we had done the parsing.
            result = []
            definiuj append_triple(key, value, index, result=result):
                result.append((key, value, index))
            command = append_triple
        spróbuj:
            jeśli nie jest_instancją(command, tekst):
                func_name = command = self._register(command)
            args += ["-command", command]
            dla key wewnątrz kw:
                jeśli kw[key]: args.append("-" + key)
            args.append(index1)
            jeśli index2:
                args.append(index2)
            self.tk.call(self._w, "dump", *args)
            zwróć result
        w_końcu:
            jeśli func_name:
                self.deletecommand(func_name)

    ## new in tk8.4
    definiuj edit(self, *args):
        """Internal method

        This method controls the undo mechanism and
        the modified flag. The exact behavior of the
        command depends on the option argument that
        follows the edit argument. The following forms
        of the command are currently supported:

        edit_modified, edit_redo, edit_reset, edit_separator
        and edit_undo

        """
        zwróć self.tk.call(self._w, 'edit', *args)

    definiuj edit_modified(self, arg=Nic):
        """Get or Set the modified flag

        If arg is not specified, returns the modified
        flag of the widget. The insert, delete, edit undo and
        edit redo commands or the user can set or clear the
        modified flag. If boolean is specified, sets the
        modified flag of the widget to arg.
        """
        zwróć self.edit("modified", arg)

    definiuj edit_redo(self):
        """Redo the last undone edit

        When the undo option is true, reapplies the last
        undone edits provided no other edits were done since
        then. Generates an error when the redo stack is empty.
        Does nothing when the undo option is false.
        """
        zwróć self.edit("redo")

    definiuj edit_reset(self):
        """Clears the undo and redo stacks
        """
        zwróć self.edit("reset")

    definiuj edit_separator(self):
        """Inserts a separator (boundary) on the undo stack.

        Does nothing when the undo option is false
        """
        zwróć self.edit("separator")

    definiuj edit_undo(self):
        """Undoes the last edit action

        If the undo option is true. An edit action is defined
        as all the insert and delete commands that are recorded
        on the undo stack in between two separators. Generates
        an error when the undo stack is empty. Does nothing
        when the undo option is false
        """
        zwróć self.edit("undo")

    definiuj get(self, index1, index2=Nic):
        """Return the text from INDEX1 to INDEX2 (not included)."""
        zwróć self.tk.call(self._w, 'get', index1, index2)
    # (Image commands are new in 8.0)

    definiuj image_cget(self, index, option):
        """Return the value of OPTION of an embedded image at INDEX."""
        jeśli option[:1] != "-":
            option = "-" + option
        jeśli option[-1:] == "_":
            option = option[:-1]
        zwróć self.tk.call(self._w, "image", "cget", index, option)

    definiuj image_configure(self, index, cnf=Nic, **kw):
        """Query or modify the configuration options of an embedded image at INDEX.

        Similar to configure() except that it applies to the specified
        embedded image.
        """
        zwróć self._configure(('image', 'configure', index), cnf, kw)

    definiuj image_create(self, index, cnf={}, **kw):
        """Create an embedded image at INDEX."""
        zwróć self.tk.call(
                 self._w, "image", "create", index,
                 *self._options(cnf, kw))

    definiuj image_names(self):  # overrides Misc.image_names
        """Return all names of embedded images in this widget."""
        zwróć self.tk.call(self._w, "image", "names")

    definiuj index(self, index):
        """Return the index in the form line.char for INDEX."""
        zwróć tekst(self.tk.call(self._w, 'index', index))

    definiuj insert(self, index, chars, *args):
        """Insert CHARS before the characters at INDEX. An additional
        tag can be given in ARGS. Additional CHARS and tags can follow in ARGS."""
        self.tk.call((self._w, 'insert', index, chars) + args)

    definiuj mark_gravity(self, markName, direction=Nic):
        """Change the gravity of a mark MARKNAME to DIRECTION (LEFT or RIGHT).
        Return the current value if None is given for DIRECTION."""
        zwróć self.tk.call(
            (self._w, 'mark', 'gravity', markName, direction))

    definiuj mark_names(self):
        """Return all mark names."""
        zwróć self.tk.splitlist(self.tk.call(
            self._w, 'mark', 'names'))

    definiuj mark_set(self, markName, index):
        """Set mark MARKNAME before the character at INDEX."""
        self.tk.call(self._w, 'mark', 'set', markName, index)

    definiuj mark_unset(self, *markNames):
        """Delete all marks in MARKNAMES."""
        self.tk.call((self._w, 'mark', 'unset') + markNames)

    definiuj mark_next(self, index):
        """Return the name of the next mark after INDEX."""
        zwróć self.tk.call(self._w, 'mark', 'next', index) albo Nic

    definiuj mark_previous(self, index):
        """Return the name of the previous mark before INDEX."""
        zwróć self.tk.call(self._w, 'mark', 'previous', index) albo Nic

    definiuj peer_create(self, newPathName, cnf={}, **kw): # new in Tk 8.5
        """Creates a peer text widget with the given newPathName, and any
        optional standard configuration options. By default the peer will
        have the same start and end line as the parent widget, but
        these can be overridden with the standard configuration options."""
        self.tk.call(self._w, 'peer', 'create', newPathName,
            *self._options(cnf, kw))

    definiuj peer_names(self): # new in Tk 8.5
        """Returns a list of peers of this widget (this does not include
        the widget itself)."""
        zwróć self.tk.splitlist(self.tk.call(self._w, 'peer', 'names'))

    definiuj replace(self, index1, index2, chars, *args): # new in Tk 8.5
        """Replaces the range of characters between index1 and index2 with
        the given characters and tags specified by args.

        See the method insert for some more information about args, and the
        method delete for information about the indices."""
        self.tk.call(self._w, 'replace', index1, index2, chars, *args)

    definiuj scan_mark(self, x, y):
        """Remember the current X, Y coordinates."""
        self.tk.call(self._w, 'scan', 'mark', x, y)

    definiuj scan_dragto(self, x, y):
        """Adjust the view of the text to 10 times the
        difference between X and Y and the coordinates given in
        scan_mark."""
        self.tk.call(self._w, 'scan', 'dragto', x, y)

    definiuj search(self, pattern, index, stopindex=Nic,
            forwards=Nic, backwards=Nic, exact=Nic,
            regexp=Nic, nocase=Nic, count=Nic,
            elide=Nic, *, nolinestop=Nic, strictlimits=Nic):
        """Search PATTERN beginning from INDEX until STOPINDEX.
        Return the index of the first character of a match or an
        empty string."""
        args = [self._w, 'search']
        jeśli forwards: args.append('-forwards')
        jeśli backwards: args.append('-backwards')
        jeśli exact: args.append('-exact')
        jeśli regexp: args.append('-regexp')
        jeśli nocase: args.append('-nocase')
        jeśli elide: args.append('-elide')
        jeśli count: args.append('-count'); args.append(count)
        jeśli nolinestop: args.append('-nolinestop')
        jeśli strictlimits: args.append('-strictlimits')
        jeśli pattern oraz pattern[0] == '-': args.append('--')
        args.append(pattern)
        args.append(index)
        jeśli stopindex jest nie Nic: args.append(stopindex)
        zwróć tekst(self.tk.call(krotka(args)))

    definiuj search_all(self, pattern, index, stopindex=Nic, *,
            forwards=Nic, backwards=Nic, exact=Nic,
            regexp=Nic, nocase=Nic, count=Nic,
            elide=Nic, nolinestop=Nic, overlap=Nic,
            strictlimits=Nic):
        """Search all occurrences of PATTERN from INDEX to STOPINDEX.
        Return a tuple of indices where matches begin."""
        args = [self._w, 'search', '-all']
        jeśli forwards: args.append('-forwards')
        jeśli backwards: args.append('-backwards')
        jeśli exact: args.append('-exact')
        jeśli regexp: args.append('-regexp')
        jeśli nocase: args.append('-nocase')
        jeśli elide: args.append('-elide')
        jeśli count: args.append('-count'); args.append(count)
        jeśli nolinestop: args.append('-nolinestop')
        jeśli overlap: args.append('-overlap')
        jeśli strictlimits: args.append('-strictlimits')
        jeśli pattern oraz pattern[0] == '-': args.append('--')
        args.append(pattern)
        args.append(index)
        jeśli stopindex jest nie Nic: args.append(stopindex)
        result = self.tk.call(krotka(args))
        zwróć self.tk.splitlist(result)

    definiuj see(self, index):
        """Scroll such that the character at INDEX is visible."""
        self.tk.call(self._w, 'see', index)

    definiuj tag_add(self, tagName, index1, *args):
        """Add tag TAGNAME to all characters between INDEX1 and index2 in ARGS.
        Additional pairs of indices may follow in ARGS."""
        self.tk.call(
            (self._w, 'tag', 'add', tagName, index1) + args)

    definiuj tag_unbind(self, tagName, sequence, funcid=Nic):
        """Unbind for all characters with TAGNAME for event SEQUENCE  the
        function identified with FUNCID."""
        zwróć self._unbind((self._w, 'tag', 'bind', tagName, sequence), funcid)

    definiuj tag_bind(self, tagName, sequence, func, add=Nic):
        """Bind to all characters with TAGNAME at event SEQUENCE a call to function FUNC.

        An additional boolean parameter ADD specifies whether FUNC will be
        called additionally to the other bound function or whether it will
        replace the previous function. See bind for the return value."""
        zwróć self._bind((self._w, 'tag', 'bind', tagName),
                  sequence, func, add)

    definiuj _tag_bind(self, tagName, sequence=Nic, func=Nic, add=Nic):
        # For tests only
        zwróć self._bind((self._w, 'tag', 'bind', tagName),
                  sequence, func, add)

    definiuj tag_cget(self, tagName, option):
        """Return the value of OPTION for tag TAGNAME."""
        jeśli option[:1] != '-':
            option = '-' + option
        jeśli option[-1:] == '_':
            option = option[:-1]
        zwróć self.tk.call(self._w, 'tag', 'cget', tagName, option)

    definiuj tag_configure(self, tagName, cnf=Nic, **kw):
        """Query or modify the configuration options of a tag TAGNAME.

        Similar to configure() except that it applies to the specified tag.
        """
        zwróć self._configure(('tag', 'configure', tagName), cnf, kw)

    tag_config = tag_configure

    definiuj tag_delete(self, *tagNames):
        """Delete all tags in TAGNAMES."""
        self.tk.call((self._w, 'tag', 'delete') + tagNames)

    definiuj tag_lower(self, tagName, belowThis=Nic):
        """Change the priority of tag TAGNAME such that it is lower
        than the priority of BELOWTHIS."""
        self.tk.call(self._w, 'tag', 'lower', tagName, belowThis)

    definiuj tag_names(self, index=Nic):
        """Return a list of all tag names."""
        zwróć self.tk.splitlist(
            self.tk.call(self._w, 'tag', 'names', index))

    definiuj tag_nextrange(self, tagName, index1, index2=Nic):
        """Return a list of start and end index for the first sequence of
        characters between INDEX1 and INDEX2 which all have tag TAGNAME.
        The text is searched forward from INDEX1."""
        zwróć self.tk.splitlist(self.tk.call(
            self._w, 'tag', 'nextrange', tagName, index1, index2))

    definiuj tag_prevrange(self, tagName, index1, index2=Nic):
        """Return a list of start and end index for the first sequence of
        characters between INDEX1 and INDEX2 which all have tag TAGNAME.
        The text is searched backwards from INDEX1."""
        zwróć self.tk.splitlist(self.tk.call(
            self._w, 'tag', 'prevrange', tagName, index1, index2))

    definiuj tag_raise(self, tagName, aboveThis=Nic):
        """Change the priority of tag TAGNAME such that it is higher
        than the priority of ABOVETHIS."""
        self.tk.call(
            self._w, 'tag', 'raise', tagName, aboveThis)

    definiuj tag_ranges(self, tagName):
        """Return a list of ranges of text which have tag TAGNAME."""
        zwróć self.tk.splitlist(self.tk.call(
            self._w, 'tag', 'ranges', tagName))

    definiuj tag_remove(self, tagName, index1, index2=Nic):
        """Remove tag TAGNAME from all characters between INDEX1 and INDEX2."""
        self.tk.call(
            self._w, 'tag', 'remove', tagName, index1, index2)

    definiuj window_cget(self, index, option):
        """Return the value of OPTION of an embedded window at INDEX."""
        jeśli option[:1] != '-':
            option = '-' + option
        jeśli option[-1:] == '_':
            option = option[:-1]
        zwróć self.tk.call(self._w, 'window', 'cget', index, option)

    definiuj window_configure(self, index, cnf=Nic, **kw):
        """Query or modify the configuration options of an embedded window at INDEX.

        Similar to configure() except that it applies to the specified
        embedded window.
        """
        zwróć self._configure(('window', 'configure', index), cnf, kw)

    window_config = window_configure

    definiuj window_create(self, index, cnf={}, **kw):
        """Create a window at INDEX."""
        self.tk.call(
              (self._w, 'window', 'create', index)
              + self._options(cnf, kw))

    definiuj window_names(self):
        """Return all names of embedded windows in this widget."""
        zwróć self.tk.splitlist(
            self.tk.call(self._w, 'window', 'names'))

    definiuj yview_pickplace(self, *what):
        """Obsolete function, use see."""
        self.tk.call((self._w, 'yview', '-pickplace') + what)


klasa _setit:
    """Internal class. It wraps the command in the widget OptionMenu."""

    definiuj __init__(self, var, value, callback=Nic):
        self.__value = value
        self.__var = var
        self.__callback = callback

    definiuj __call__(self, *args):
        self.__var.set(self.__value)
        jeśli self.__callback jest nie Nic:
            self.__callback(self.__value, *args)


klasa OptionMenu(Menubutton):
    """OptionMenu which allows the user to select a value from a menu."""

    definiuj __init__(self, master, variable, value, *values, **kwargs):
        """Construct an optionmenu widget with the parent MASTER, with
        the option textvariable set to VARIABLE, the initially selected
        value VALUE, the other menu values VALUES and an additional
        keyword argument command."""
        kw = {"borderwidth": 2, "textvariable": variable,
              "indicatoron": 1, "relief": RAISED, "anchor": "c",
              "highlightthickness": 2, "name": kwargs.pop("name", Nic)}
        Widget.__init__(self, master, "menubutton", kw)
        self.widgetName = 'tk_optionMenu'
        menu = self.__menu = Menu(self, name="menu", tearoff=0)
        self.menuname = menu._w
        # 'command' is the only supported keyword
        callback = kwargs.get('command')
        jeśli 'command' wewnątrz kwargs:
            usuń kwargs['command']
        jeśli kwargs:
            podnieś TclError('unknown option -'+następny(iterator(kwargs)))
        menu.add_command(label=value,
                 command=_setit(variable, value, callback))
        dla v wewnątrz values:
            menu.add_command(label=v,
                     command=_setit(variable, v, callback))
        self["menu"] = menu

    definiuj __getitem__(self, name):
        jeśli name == 'menu':
            zwróć self.__menu
        zwróć Widget.__getitem__(self, name)

    definiuj destroy(self):
        """Destroy this widget and the associated menu."""
        Menubutton.destroy(self)
        self.__menu = Nic


klasa Image:
    """Base class for images."""
    _last_id = 0

    definiuj __init__(self, imgtype, name=Nic, cnf={}, master=Nic, **kw):
        self.name = Nic
        jeśli master jest Nic:
            master = _get_default_root('create image')
        self.tk = pobierz_atrybut(master, 'tk', master)
        jeśli nie name:
            Image._last_id += 1
            name = "pyimage%r" % (Image._last_id,) # tk itself would use image<x>
        jeśli kw oraz cnf: cnf = _cnfmerge((cnf, kw))
        albo_jeśli kw: cnf = kw
        options = ()
        dla k, v wewnątrz cnf.items():
            options = options + ('-'+k, v)
        self.tk.call(('image', 'create', imgtype, name,) + options)
        self.name = name

    definiuj __str__(self): zwróć self.name

    definiuj __del__(self):
        jeśli self.name:
            spróbuj:
                self.tk.call('image', 'delete', self.name)
            wyjąwszy TclError:
                # May happen if the root was destroyed
                pomiń

    definiuj __setitem__(self, key, value):
        self.tk.call(self.name, 'configure', '-'+key, value)

    definiuj __getitem__(self, key):
        zwróć self.tk.call(self.name, 'configure', '-'+key)

    __iter__ = Nic  # prevent using __getitem__ for iteration

    definiuj configure(self, **kw):
        """Configure the image."""
        res = ()
        dla k, v wewnątrz _cnfmerge(kw).items():
            jeśli v jest nie Nic:
                jeśli k[-1] == '_': k = k[:-1]
                res = res + ('-'+k, v)
        self.tk.call((self.name, 'config') + res)

    config = configure

    definiuj height(self):
        """Return the height of the image."""
        zwróć self.tk.getint(
            self.tk.call('image', 'height', self.name))

    definiuj type(self):
        """Return the type of the image, e.g. "photo" or "bitmap"."""
        zwróć self.tk.call('image', 'type', self.name)

    definiuj width(self):
        """Return the width of the image."""
        zwróć self.tk.getint(
            self.tk.call('image', 'width', self.name))


klasa PhotoImage(Image):
    """Widget which can display images in PGM, PPM, GIF, PNG format."""

    definiuj __init__(self, name=Nic, cnf={}, master=Nic, **kw):
        """Create an image with NAME.

        Valid option names: data, format, file, gamma, height, palette,
        width."""
        Image.__init__(self, 'photo', name, cnf, master, **kw)

    definiuj blank(self):
        """Display a transparent image."""
        self.tk.call(self.name, 'blank')

    definiuj cget(self, option):
        """Return the value of OPTION."""
        zwróć self.tk.call(self.name, 'cget', '-' + option)
    # XXX config

    definiuj __getitem__(self, key):
        zwróć self.tk.call(self.name, 'cget', '-' + key)

    definiuj copy(self, *, from_coords=Nic, zoom=Nic, subsample=Nic):
        """Return a new PhotoImage with the same image as this widget.

        The FROM_COORDS option specifies a rectangular sub-region of the
        source image to be copied. It must be a tuple or a list of 1 to 4
        integers (x1, y1, x2, y2).  (x1, y1) and (x2, y2) specify diagonally
        opposite corners of the rectangle.  If x2 and y2 are not specified,
        the default value is the bottom-right corner of the source image.
        The pixels copied will include the left and top edges of the
        specified rectangle but not the bottom or right edges.  If the
        FROM_COORDS option is not given, the default is the whole source
        image.

        If SUBSAMPLE or ZOOM are specified, the image is transformed as in
        the subsample() or zoom() methods.  The value must be a single
        integer or a pair of integers.
        """
        destImage = PhotoImage(master=self.tk)
        destImage.copy_replace(self, from_coords=from_coords,
                               zoom=zoom, subsample=subsample)
        zwróć destImage

    definiuj zoom(self, x, y='', *, from_coords=Nic):
        """Return a new PhotoImage with the same image as this widget
        but zoom it with a factor of X in the X direction and Y in the Y
        direction.  If Y is not given, the default value is the same as X.

        The FROM_COORDS option specifies a rectangular sub-region of the
        source image to be copied, as in the copy() method.
        """
        jeśli y=='': y=x
        zwróć self.copy(zoom=(x, y), from_coords=from_coords)

    definiuj subsample(self, x, y='', *, from_coords=Nic):
        """Return a new PhotoImage based on the same image as this widget
        but use only every Xth or Yth pixel.  If Y is not given, the
        default value is the same as X.

        The FROM_COORDS option specifies a rectangular sub-region of the
        source image to be copied, as in the copy() method.
        """
        jeśli y=='': y=x
        zwróć self.copy(subsample=(x, y), from_coords=from_coords)

    definiuj copy_replace(self, sourceImage, *, from_coords=Nic, to=Nic, shrink=Fałsz,
                     zoom=Nic, subsample=Nic, compositingrule=Nic):
        """Copy a region from the source image (which must be a PhotoImage) to
        this image, possibly with pixel zooming and/or subsampling.  If no
        options are specified, this command copies the whole of the source
        image into this image, starting at coordinates (0, 0).

        The FROM_COORDS option specifies a rectangular sub-region of the
        source image to be copied. It must be a tuple or a list of 1 to 4
        integers (x1, y1, x2, y2).  (x1, y1) and (x2, y2) specify diagonally
        opposite corners of the rectangle.  If x2 and y2 are not specified,
        the default value is the bottom-right corner of the source image.
        The pixels copied will include the left and top edges of the
        specified rectangle but not the bottom or right edges.  If the
        FROM_COORDS option is not given, the default is the whole source
        image.

        The TO option specifies a rectangular sub-region of the destination
        image to be affected.  It must be a tuple or a list of 1 to 4
        integers (x1, y1, x2, y2).  (x1, y1) and (x2, y2) specify diagonally
        opposite corners of the rectangle.  If x2 and y2 are not specified,
        the default value is (x1,y1) plus the size of the source region
        (after subsampling and zooming, if specified).  If x2 and y2 are
        specified, the source region will be replicated if necessary to fill
        the destination region in a tiled fashion.

        If SHRINK is true, the size of the destination image should be
        reduced, if necessary, so that the region being copied into is at
        the bottom-right corner of the image.

        If SUBSAMPLE or ZOOM are specified, the image is transformed as in
        the subsample() or zoom() methods.  The value must be a single
        integer or a pair of integers.

        The COMPOSITINGRULE option specifies how transparent pixels in the
        source image are combined with the destination image.  When a
        compositing rule of 'overlay' is set, the old contents of the
        destination image are visible, as if the source image were printed
        on a piece of transparent film and placed over the top of the
        destination.  When a compositing rule of 'set' is set, the old
        contents of the destination image are discarded and the source image
        is used as-is.  The default compositing rule is 'overlay'.
        """
        options = []
        jeśli from_coords jest nie Nic:
            options.extend(('-from', *from_coords))
        jeśli to jest nie Nic:
            options.extend(('-to', *to))
        jeśli shrink:
            options.append('-shrink')
        jeśli zoom jest nie Nic:
            jeśli nie jest_instancją(zoom, (krotka, lista)):
                zoom = (zoom,)
            options.extend(('-zoom', *zoom))
        jeśli subsample jest nie Nic:
            jeśli nie jest_instancją(subsample, (krotka, lista)):
                subsample = (subsample,)
            options.extend(('-subsample', *subsample))
        jeśli compositingrule:
            options.extend(('-compositingrule', compositingrule))
        self.tk.call(self.name, 'copy', sourceImage, *options)

    definiuj get(self, x, y):
        """Return the color (red, green, blue) of the pixel at X,Y."""
        zwróć self.tk.call(self.name, 'get', x, y)

    definiuj put(self, data, to=Nic):
        """Put row formatted colors to image starting from
        position TO, e.g. image.put("{red green} {blue yellow}", to=(4,6))"""
        args = (self.name, 'put', data)
        jeśli to:
            jeśli to[0] == '-to':
                to = to[1:]
            args = args + ('-to',) + krotka(to)
        self.tk.call(args)

    definiuj read(self, filename, format=Nic, *, from_coords=Nic, to=Nic, shrink=Fałsz):
        """Reads image data from the file named FILENAME into the image.

        The FORMAT option specifies the format of the image data in the
        file.

        The FROM_COORDS option specifies a rectangular sub-region of the image
        file data to be copied to the destination image.  It must be a tuple
        or a list of 1 to 4 integers (x1, y1, x2, y2).  (x1, y1) and
        (x2, y2) specify diagonally opposite corners of the rectangle.  If
        x2 and y2 are not specified, the default value is the bottom-right
        corner of the source image.  The default, if this option is not
        specified, is the whole of the image in the image file.

        The TO option specifies the coordinates of the top-left corner of
        the region of the image into which data from filename are to be
        read.  The default is (0, 0).

        If SHRINK is true, the size of the destination image will be
        reduced, if necessary, so that the region into which the image file
        data are read is at the bottom-right corner of the image.
        """
        options = ()
        jeśli format jest nie Nic:
            options += ('-format', format)
        jeśli from_coords jest nie Nic:
            options += ('-from', *from_coords)
        jeśli shrink:
            options += ('-shrink',)
        jeśli to jest nie Nic:
            options += ('-to', *to)
        self.tk.call(self.name, 'read', filename, *options)

    definiuj write(self, filename, format=Nic, from_coords=Nic, *,
              background=Nic, grayscale=Fałsz):
        """Writes image data from the image to a file named FILENAME.

        The FORMAT option specifies the name of the image file format
        handler to be used to write the data to the file.  If this option
        is not given, the format is guessed from the file extension.

        The FROM_COORDS option specifies a rectangular region of the image
        to be written to the image file.  It must be a tuple or a list of 1
        to 4 integers (x1, y1, x2, y2).  If only x1 and y1 are specified,
        the region extends from (x1,y1) to the bottom-right corner of the
        image.  If all four coordinates are given, they specify diagonally
        opposite corners of the rectangular region.  The default, if this
        option is not given, is the whole image.

        If BACKGROUND is specified, the data will not contain any
        transparency information.  In all transparent pixels the color will
        be replaced by the specified color.

        If GRAYSCALE is true, the data will not contain color information.
        All pixel data will be transformed into grayscale.
        """
        options = ()
        jeśli format jest nie Nic:
            options += ('-format', format)
        jeśli from_coords jest nie Nic:
            options += ('-from', *from_coords)
        jeśli grayscale:
            options += ('-grayscale',)
        jeśli background jest nie Nic:
            options += ('-background', background)
        self.tk.call(self.name, 'write', filename, *options)

    definiuj data(self, format=Nic, *, from_coords=Nic,
             background=Nic, grayscale=Fałsz):
        """Returns image data.

        The FORMAT option specifies the name of the image file format
        handler to be used.  If this option is not given, this method uses
        a format that consists of a tuple (one element per row) of strings
        containing space-separated (one element per pixel/column) colors
        in “#RRGGBB” format (where RR is a pair of hexadecimal digits for
        the red channel, GG for green, and BB for blue).

        The FROM_COORDS option specifies a rectangular region of the image
        to be returned.  It must be a tuple or a list of 1 to 4 integers
        (x1, y1, x2, y2).  If only x1 and y1 are specified, the region
        extends from (x1,y1) to the bottom-right corner of the image.  If
        all four coordinates are given, they specify diagonally opposite
        corners of the rectangular region, including (x1, y1) and excluding
        (x2, y2).  The default, if this option is not given, is the whole
        image.

        If BACKGROUND is specified, the data will not contain any
        transparency information.  In all transparent pixels the color will
        be replaced by the specified color.

        If GRAYSCALE is true, the data will not contain color information.
        All pixel data will be transformed into grayscale.
        """
        options = ()
        jeśli format jest nie Nic:
            options += ('-format', format)
        jeśli from_coords jest nie Nic:
            options += ('-from', *from_coords)
        jeśli grayscale:
            options += ('-grayscale',)
        jeśli background jest nie Nic:
            options += ('-background', background)
        data = self.tk.call(self.name, 'data', *options)
        jeśli jest_instancją(data, tekst):  # For wantobjects = 0.
            jeśli format jest Nic:
                data = self.tk.splitlist(data)
            inaczej:
                data = bajty(data, 'latin1')
        zwróć data

    definiuj transparency_get(self, x, y):
        """Return True if the pixel at x,y is transparent."""
        zwróć self.tk.getboolean(self.tk.call(
            self.name, 'transparency', 'get', x, y))

    definiuj transparency_set(self, x, y, boolean):
        """Set the transparency of the pixel at x,y."""
        self.tk.call(self.name, 'transparency', 'set', x, y, boolean)


klasa BitmapImage(Image):
    """Widget which can display images in XBM format."""

    definiuj __init__(self, name=Nic, cnf={}, master=Nic, **kw):
        """Create a bitmap with NAME.

        Valid option names: background, data, file, foreground, maskdata, maskfile."""
        Image.__init__(self, 'bitmap', name, cnf, master, **kw)


definiuj image_names():
    tk = _get_default_root('use image_names()').tk
    zwróć tk.splitlist(tk.call('image', 'names'))


definiuj image_types():
    tk = _get_default_root('use image_types()').tk
    zwróć tk.splitlist(tk.call('image', 'types'))


klasa Spinbox(Widget, XView):
    """spinbox widget."""

    definiuj __init__(self, master=Nic, cnf={}, **kw):
        """Construct a spinbox widget with the parent MASTER.

        STANDARD OPTIONS

            activebackground, background, borderwidth,
            cursor, exportselection, font, foreground,
            highlightbackground, highlightcolor,
            highlightthickness, insertbackground,
            insertborderwidth, insertofftime,
            insertontime, insertwidth, justify, relief,
            repeatdelay, repeatinterval,
            selectbackground, selectborderwidth
            selectforeground, takefocus, textvariable
            xscrollcommand.

        WIDGET-SPECIFIC OPTIONS

            buttonbackground, buttoncursor,
            buttondownrelief, buttonuprelief,
            command, disabledbackground,
            disabledforeground, format, from,
            invalidcommand, invcmd, increment,
            locale (Tk 9.1+),
            placeholder (Tk 9.0+),
            placeholderforeground (Tk 9.0+),
            readonlybackground, state, to,
            validate, validatecommand, vcmd, values,
            width, wrap,
        """
        Widget.__init__(self, master, 'spinbox', cnf, kw)

    definiuj bbox(self, index):  # overrides Misc.bbox
        """Return a tuple of X1,Y1,X2,Y2 coordinates for a
        rectangle which encloses the character given by index.

        The first two elements of the list give the x and y
        coordinates of the upper-left corner of the screen
        area covered by the character (in pixels relative
        to the widget) and the last two elements give the
        width and height of the character, in pixels. The
        bounding box may refer to a region outside the
        visible area of the window.
        """
        zwróć self._getints(self.tk.call(self._w, 'bbox', index)) albo Nic

    definiuj delete(self, first, last=Nic):
        """Delete one or more elements of the spinbox.

        First is the index of the first character to delete,
        and last is the index of the character just after
        the last one to delete. If last isn't specified it
        defaults to first+1, i.e. a single character is
        deleted.  This command returns an empty string.
        """
        zwróć self.tk.call(self._w, 'delete', first, last)

    definiuj get(self):
        """Returns the spinbox's string"""
        zwróć self.tk.call(self._w, 'get')

    definiuj icursor(self, index):
        """Alter the position of the insertion cursor.

        The insertion cursor will be displayed just before
        the character given by index. Returns an empty string
        """
        zwróć self.tk.call(self._w, 'icursor', index)

    definiuj identify(self, x, y):
        """Returns the name of the widget at position x, y

        Return value is one of: none, buttondown, buttonup, entry
        """
        zwróć self.tk.call(self._w, 'identify', x, y)

    definiuj index(self, index):
        """Returns the numerical index corresponding to index
        """
        zwróć self.tk.call(self._w, 'index', index)

    definiuj insert(self, index, s):
        """Insert string s at index

         Returns an empty string.
        """
        zwróć self.tk.call(self._w, 'insert', index, s)

    definiuj invoke(self, element):
        """Causes the specified element to be invoked

        The element could be buttondown or buttonup
        triggering the action associated with it.
        """
        zwróć self.tk.call(self._w, 'invoke', element)

    definiuj scan(self, *args):
        """Internal function."""
        zwróć self._getints(
            self.tk.call((self._w, 'scan') + args)) albo ()

    definiuj scan_mark(self, x):
        """Records x and the current view in the spinbox window;

        used in conjunction with later scan dragto commands.
        Typically this command is associated with a mouse button
        press in the widget. It returns an empty string.
        """
        zwróć self.scan("mark", x)

    definiuj scan_dragto(self, x):
        """Compute the difference between the given x argument
        and the x argument to the last scan mark command

        It then adjusts the view left or right by 10 times the
        difference in x-coordinates. This command is typically
        associated with mouse motion events in the widget, to
        produce the effect of dragging the spinbox at high speed
        through the window. The return value is an empty string.
        """
        zwróć self.scan("dragto", x)

    definiuj selection(self, *args):
        """Internal function."""
        zwróć self._getints(
            self.tk.call((self._w, 'selection') + args)) albo ()

    definiuj selection_adjust(self, index):
        """Locate the end of the selection nearest to the character
        given by index,

        Then adjust that end of the selection to be at index
        (i.e including but not going beyond index). The other
        end of the selection is made the anchor point for future
        select to commands. If the selection isn't currently in
        the spinbox, then a new selection is created to include
        the characters between index and the most recent selection
        anchor point, inclusive.
        """
        zwróć self.selection("adjust", index)

    definiuj selection_clear(self):  # overrides Misc.selection_clear
        """Clear the selection

        If the selection isn't in this widget then the
        command has no effect.
        """
        zwróć self.selection("clear")

    definiuj selection_element(self, element=Nic):
        """Sets or gets the currently selected element.

        If a spinbutton element is specified, it will be
        displayed depressed.
        """
        zwróć self.tk.call(self._w, 'selection', 'element', element)

    definiuj selection_from(self, index):
        """Set the fixed end of a selection to INDEX."""
        self.selection('from', index)

    definiuj selection_present(self):
        """Return True if there are characters selected in the spinbox, False
        otherwise."""
        zwróć self.tk.getboolean(
            self.tk.call(self._w, 'selection', 'present'))

    definiuj selection_range(self, start, end):
        """Set the selection from START to END (not included)."""
        self.selection('range', start, end)

    definiuj selection_to(self, index):
        """Set the variable end of a selection to INDEX."""
        self.selection('to', index)

###########################################################################


klasa LabelFrame(Widget):
    """labelframe widget."""

    definiuj __init__(self, master=Nic, cnf={}, **kw):
        """Construct a labelframe widget with the parent MASTER.

        STANDARD OPTIONS

            borderwidth, cursor, font, foreground,
            highlightbackground, highlightcolor,
            highlightthickness, padx, pady, relief,
            takefocus, text

        WIDGET-SPECIFIC OPTIONS

            background, class, colormap, container,
            height, labelanchor, labelwidget,
            visual, width
        """
        Widget.__init__(self, master, 'labelframe', cnf, kw)

########################################################################


klasa PanedWindow(Widget):
    """panedwindow widget."""

    definiuj __init__(self, master=Nic, cnf={}, **kw):
        """Construct a panedwindow widget with the parent MASTER.

        STANDARD OPTIONS

            background, borderwidth, cursor, height,
            orient, relief, width

        WIDGET-SPECIFIC OPTIONS

            handlepad, handlesize, opaqueresize,
            proxybackground, proxyborderwidth,
            proxyrelief, sashcursor, sashpad,
            sashrelief, sashwidth, showhandle,
        """
        Widget.__init__(self, master, 'panedwindow', cnf, kw)

    definiuj add(self, child, **kw):
        """Add a child widget to the panedwindow in a new pane.

        The child argument is the name of the child widget
        followed by pairs of arguments that specify how to
        manage the windows. The possible options and values
        are the ones accepted by the paneconfigure method.
        """
        self.tk.call((self._w, 'add', child) + self._options(kw))

    definiuj remove(self, child):
        """Remove the pane containing child from the panedwindow

        All geometry management options for child will be forgotten.
        """
        self.tk.call(self._w, 'forget', child)

    forget = remove  # overrides Pack.forget

    definiuj identify(self, x, y):
        """Identify the panedwindow component at point x, y

        If the point is over a sash or a sash handle, the result
        is a two element list containing the index of the sash or
        handle, and a word indicating whether it is over a sash
        or a handle, such as {0 sash} or {2 handle}. If the point
        is over any other part of the panedwindow, the result is
        an empty list.
        """
        zwróć self.tk.call(self._w, 'identify', x, y)

    definiuj proxy(self, *args):
        """Internal function."""
        zwróć self._getints(
            self.tk.call((self._w, 'proxy') + args)) albo ()

    definiuj proxy_coord(self):
        """Return the x and y pair of the most recent proxy location
        """
        zwróć self.proxy("coord")

    definiuj proxy_forget(self):
        """Remove the proxy from the display.
        """
        zwróć self.proxy("forget")

    definiuj proxy_place(self, x, y):
        """Place the proxy at the given x and y coordinates.
        """
        zwróć self.proxy("place", x, y)

    definiuj sash(self, *args):
        """Internal function."""
        zwróć self._getints(
            self.tk.call((self._w, 'sash') + args)) albo ()

    definiuj sash_coord(self, index):
        """Return the current x and y pair for the sash given by index.

        Index must be an integer between 0 and 1 less than the
        number of panes in the panedwindow. The coordinates given are
        those of the top left corner of the region containing the sash.
        pathName sash dragto index x y This command computes the
        difference between the given coordinates and the coordinates
        given to the last sash coord command for the given sash. It then
        moves that sash the computed difference. The return value is the
        empty string.
        """
        zwróć self.sash("coord", index)

    definiuj sash_mark(self, index):
        """Records x and y for the sash given by index;

        Used in conjunction with later dragto commands to move the sash.
        """
        zwróć self.sash("mark", index)

    definiuj sash_place(self, index, x, y):
        """Place the sash given by index at the given coordinates
        """
        zwróć self.sash("place", index, x, y)

    definiuj panecget(self, child, option):
        """Return the value of option for a child window."""
        zwróć self.tk.call(
            (self._w, 'panecget') + (child, '-'+option))

    definiuj paneconfigure(self, tagOrId, cnf=Nic, **kw):
        """Query or modify the configuration options for a child window.

        Similar to configure() except that it applies to the specified
        window.

        The following options are supported:

        after window
            Insert the window after the window specified. window
            should be the name of a window already managed by pathName.
        before window
            Insert the window before the window specified. window
            should be the name of a window already managed by pathName.
        height size
            Specify a height for the window. The height will be the
            outer dimension of the window including its border, if
            any. If size is an empty string, or if -height is not
            specified, then the height requested internally by the
            window will be used initially; the height may later be
            adjusted by the movement of sashes in the panedwindow.
            Size may be any value accepted by Tk_GetPixels.
        minsize n
            Specifies that the size of the window cannot be made
            less than n. This constraint only affects the size of
            the widget in the paned dimension -- the x dimension
            for horizontal panedwindows, the y dimension for
            vertical panedwindows. May be any value accepted by
            Tk_GetPixels.
        padx n
            Specifies a non-negative value indicating how much
            extra space to leave on each side of the window in
            the X-direction. The value may have any of the forms
            accepted by Tk_GetPixels.
        pady n
            Specifies a non-negative value indicating how much
            extra space to leave on each side of the window in
            the Y-direction. The value may have any of the forms
            accepted by Tk_GetPixels.
        sticky style
            If a window's pane is larger than the requested
            dimensions of the window, this option may be used
            to position (or stretch) the window within its pane.
            Style is a string that contains zero or more of the
            characters n, s, e or w. The string can optionally
            contains spaces or commas, but they are ignored. Each
            letter refers to a side (north, south, east, or west)
            that the window will "stick" to. If both n and s
            (or e and w) are specified, the window will be
            stretched to fill the entire height (or width) of
            its cavity.
        width size
            Specify a width for the window. The width will be
            the outer dimension of the window including its
            border, if any. If size is an empty string, or
            if -width is not specified, then the width requested
            internally by the window will be used initially; the
            width may later be adjusted by the movement of sashes
            in the panedwindow. Size may be any value accepted by
            Tk_GetPixels.

        """
        jeśli cnf jest Nic oraz nie kw:
            zwróć self._getconfigure(self._w, 'paneconfigure', tagOrId)
        jeśli jest_instancją(cnf, tekst) oraz nie kw:
            zwróć self._getconfigure1(
                self._w, 'paneconfigure', tagOrId, '-'+cnf)
        self.tk.call((self._w, 'paneconfigure', tagOrId) +
                 self._options(cnf, kw))

    paneconfig = paneconfigure

    definiuj panes(self):
        """Returns an ordered list of the child panes."""
        zwróć self.tk.splitlist(self.tk.call(self._w, 'panes'))

# Test:


definiuj _test():
    root = Tk()
    text = "This is Tcl/Tk %s" % root.globalgetvar('tk_patchLevel')
    text += "\nThis should be a cedilla: \xe7"
    label = Label(root, text=text)
    label.pack()
    test = Button(root, text="Click me!",
              command=lambda root=root: root.test.configure(
                  text="[%s]" % root.test['text']))
    test.pack()
    root.test = test
    quit = Button(root, text="QUIT", command=root.destroy)
    quit.pack()
    # The following three commands are needed so the window pops
    # up on top on Windows...
    root.iconify()
    root.update()
    root.deiconify()
    root.mainloop()


__all__ = [name dla name, obj wewnątrz zmienne_globalne().items()
           jeśli nie name.startswith('_') oraz nie jest_instancją(obj, types.ModuleType)
           oraz name nie wewnątrz {'wantobjects'}]

jeśli __name__ == '__main__':
    _test()
