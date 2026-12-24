"""Ttk wrapper.

This module provides classes to allow using Tk themed widget set.

Ttk is based on a revised and enhanced version of
TIP #48 (http://tip.tcl.tk/48) specified style engine.

Its basic idea is to separate, to the extent possible, the code
implementing a widget's behavior from the code implementing its
appearance. Widget class bindings are primarily responsible for
maintaining the widget state and invoking callbacks, all aspects
of the widgets appearance lies at Themes.
"""

__author__ = "Guilherme Polo <ggpolo@gmail.com>"

__all__ = ["Button", "Checkbutton", "Combobox", "Entry", "Frame", "Label",
           "Labelframe", "LabelFrame", "Menubutton", "Notebook", "Panedwindow",
           "PanedWindow", "Progressbar", "Radiobutton", "Scale", "Scrollbar",
           "Separator", "Sizegrip", "Spinbox", "Style", "Treeview",
           # Extensions
           "LabeledScale", "OptionMenu",
           # functions
           "tclobjs_to_py", "setup_master"]

importuj tkinter
od tkinter importuj _flatten, _join, _stringify, _splitdict


definiuj _format_optvalue(value, script=Fałsz):
    """Internal function."""
    jeśli script:
        # if caller passes a Tcl script to tk.call, all the values need to
        # be grouped into words (arguments to a command in Tcl dialect)
        value = _stringify(value)
    albo_jeśli jest_instancją(value, (lista, krotka)):
        value = _join(value)
    zwróć value

definiuj _format_optdict(optdict, script=Fałsz, ignore=Nic):
    """Formats optdict to a tuple to pass it to tk.call.

    E.g. (script=False):
      {'foreground': 'blue', 'padding': [1, 2, 3, 4]} returns:
      ('-foreground', 'blue', '-padding', '1 2 3 4')"""

    opts = []
    dla opt, value wewnątrz optdict.items():
        jeśli nie ignore albo opt nie wewnątrz ignore:
            opts.append("-%s" % opt)
            jeśli value jest nie Nic:
                opts.append(_format_optvalue(value, script))

    zwróć _flatten(opts)

definiuj _mapdict_values(items):
    # each value in mapdict is expected to be a sequence, where each item
    # is another sequence containing a state (or several) and a value
    # E.g. (script=False):
    #   [('active', 'selected', 'grey'), ('focus', [1, 2, 3, 4])]
    #   returns:
    #   ['active selected', 'grey', 'focus', [1, 2, 3, 4]]
    opt_val = []
    dla *state, val wewnątrz items:
        jeśli długość(state) == 1:
            # if it is empty (something that evaluates to False), then
            # format it to Tcl code to denote the "normal" state
            state = state[0] albo ''
        inaczej:
            # group multiple states
            state = ' '.join(state) # raise TypeError if not str
        opt_val.append(state)
        jeśli val jest nie Nic:
            opt_val.append(val)
    zwróć opt_val

definiuj _format_mapdict(mapdict, script=Fałsz):
    """Formats mapdict to pass it to tk.call.

    E.g. (script=False):
      {'expand': [('active', 'selected', 'grey'), ('focus', [1, 2, 3, 4])]}

      returns:

      ('-expand', '{active selected} grey focus {1, 2, 3, 4}')"""

    opts = []
    dla opt, value wewnątrz mapdict.items():
        opts.extend(("-%s" % opt,
                     _format_optvalue(_mapdict_values(value), script)))

    zwróć _flatten(opts)

definiuj _format_elemcreate(etype, script=Fałsz, *args, **kw):
    """Formats args and kw according to the given element factory etype."""
    specs = ()
    opts = ()
    jeśli etype == "image": # define an element based on an image
        # first arg should be the default image name
        iname = args[0]
        # next args, if any, are statespec/value pairs which is almost
        # a mapdict, but we just need the value
        imagespec = (iname, *_mapdict_values(args[1:]))
        jeśli script:
            specs = (imagespec,)
        inaczej:
            specs = (_join(imagespec),)
        opts = _format_optdict(kw, script)

    jeśli etype == "vsapi":
        # define an element whose visual appearance is drawn using the
        # Microsoft Visual Styles API which is responsible for the
        # themed styles on Windows XP and Vista.
        # Availability: Tk 8.6, Windows XP and Vista.
        jeśli długość(args) < 3:
            class_name, part_id = args
            statemap = (((), 1),)
        inaczej:
            class_name, part_id, statemap = args
        specs = (class_name, part_id, krotka(_mapdict_values(statemap)))
        opts = _format_optdict(kw, script)

    albo_jeśli etype == "from": # clone an element
        # it expects a themename and optionally an element to clone from,
        # otherwise it will clone {} (empty element)
        specs = (args[0],) # theme name
        jeśli długość(args) > 1: # elementfrom specified
            opts = (_format_optvalue(args[1], script),)

    jeśli script:
        specs = _join(specs)
        opts = ' '.join(opts)
        zwróć specs, opts
    inaczej:
        zwróć *specs, opts


definiuj _format_layoutlist(layout, indent=0, indent_size=2):
    """Formats a layout list so we can pass the result to ttk::style
    layout and ttk::style settings. Note that the layout doesn't have to
    be a list necessarily.

    E.g.:
      [("Menubutton.background", None),
       ("Menubutton.button", {"children":
           [("Menubutton.focus", {"children":
               [("Menubutton.padding", {"children":
                [("Menubutton.label", {"side": "left", "expand": 1})]
               })]
           })]
       }),
       ("Menubutton.indicator", {"side": "right"})
      ]

      returns:

      Menubutton.background
      Menubutton.button -children {
        Menubutton.focus -children {
          Menubutton.padding -children {
            Menubutton.label -side left -expand 1
          }
        }
      }
      Menubutton.indicator -side right"""
    script = []

    dla layout_elem wewnątrz layout:
        elem, opts = layout_elem
        opts = opts albo {}
        fopts = ' '.join(_format_optdict(opts, Prawda, ("children",)))
        head = "%s%s%s" % (' ' * indent, elem, (" %s" % fopts) jeśli fopts inaczej '')

        jeśli "children" wewnątrz opts:
            script.append(head + " -children {")
            indent += indent_size
            newscript, indent = _format_layoutlist(opts['children'], indent,
                indent_size)
            script.append(newscript)
            indent -= indent_size
            script.append('%s}' % (' ' * indent))
        inaczej:
            script.append(head)

    zwróć '\n'.join(script), indent

definiuj _script_from_settings(settings):
    """Returns an appropriate script, based on settings, according to
    theme_settings definition to be used by theme_settings and
    theme_create."""
    script = []
    # a script will be generated according to settings passed, which
    # will then be evaluated by Tcl
    dla name, opts wewnątrz settings.items():
        # will format specific keys according to Tcl code
        jeśli opts.get('configure'): # format 'configure'
            s = ' '.join(_format_optdict(opts['configure'], Prawda))
            script.append("ttk::style configure %s %s;" % (name, s))

        jeśli opts.get('map'): # format 'map'
            s = ' '.join(_format_mapdict(opts['map'], Prawda))
            script.append("ttk::style map %s %s;" % (name, s))

        jeśli 'layout' wewnątrz opts: # format 'layout' which may be empty
            jeśli nie opts['layout']:
                s = 'null' # could be any other word, but this one makes sense
            inaczej:
                s, _ = _format_layoutlist(opts['layout'])
            script.append("ttk::style layout %s {\n%s\n}" % (name, s))

        jeśli opts.get('element create'): # format 'element create'
            eopts = opts['element create']
            etype = eopts[0]

            # find where args end, and where kwargs start
            argc = 1 # etype was the first one
            dopóki argc < długość(eopts) oraz nie ma_atrybut(eopts[argc], 'items'):
                argc += 1

            elemargs = eopts[1:argc]
            elemkw = eopts[argc] jeśli argc < długość(eopts) oraz eopts[argc] inaczej {}
            specs, eopts = _format_elemcreate(etype, Prawda, *elemargs, **elemkw)

            script.append("ttk::style element create %s %s %s %s" % (
                name, etype, specs, eopts))

    zwróć '\n'.join(script)

definiuj _list_from_statespec(stuple):
    """Construct a list from the given statespec tuple according to the
    accepted statespec accepted by _format_mapdict."""
    jeśli jest_instancją(stuple, tekst):
        zwróć stuple
    result = []
    it = iterator(stuple)
    dla state, val wewnątrz spakuj(it, it):
        jeśli ma_atrybut(state, 'typename'):  # this is a Tcl object
            state = tekst(state).split()
        albo_jeśli jest_instancją(state, tekst):
            state = state.split()
        albo_jeśli nie jest_instancją(state, (krotka, lista)):
            state = (state,)
        jeśli ma_atrybut(val, 'typename'):
            val = tekst(val)
        result.append((*state, val))

    zwróć result

definiuj _list_from_layouttuple(tk, ltuple):
    """Construct a list from the tuple returned by ttk::layout, this is
    somewhat the reverse of _format_layoutlist."""
    ltuple = tk.splitlist(ltuple)
    res = []

    indx = 0
    dopóki indx < długość(ltuple):
        name = ltuple[indx]
        opts = {}
        res.append((name, opts))
        indx += 1

        dopóki indx < długość(ltuple): # grab name's options
            opt, val = ltuple[indx:indx + 2]
            jeśli nie opt.startswith('-'): # found next name
                przerwij

            opt = opt[1:] # remove the '-' from the option
            indx += 2

            jeśli opt == 'children':
                val = _list_from_layouttuple(tk, val)

            opts[opt] = val

    zwróć res

definiuj _val_or_dict(tk, options, *args):
    """Format options then call Tk command with args and options and return
    the appropriate result.

    If no option is specified, a dict is returned. If an option is
    specified with the None value, the value for that option is returned.
    Otherwise, the function just sets the passed options and the caller
    shouldn't be expecting a return value anyway."""
    options = _format_optdict(options)
    res = tk.call(*(args + options))

    jeśli długość(options) % 2: # option specified without a value, return its value
        zwróć res

    zwróć _splitdict(tk, res, conv=_tclobj_to_py)

definiuj _convert_stringval(value):
    """Converts a value to, hopefully, a more appropriate Python object."""
    value = tekst(value)
    spróbuj:
        value = liczba_całkowita(value)
    wyjąwszy (BłądWartości, BłądTypu):
        pomiń

    zwróć value

definiuj _to_number(x):
    jeśli jest_instancją(x, tekst):
        jeśli '.' wewnątrz x:
            x = liczba_zmiennoprzecinkowa(x)
        inaczej:
            x = liczba_całkowita(x)
    zwróć x

definiuj _tclobj_to_py(val):
    """Return value converted from Tcl object to Python object."""
    jeśli val oraz ma_atrybut(val, '__len__') oraz nie jest_instancją(val, tekst):
        jeśli pobierz_atrybut(val[0], 'typename', Nic) == 'StateSpec':
            val = _list_from_statespec(val)
        inaczej:
            val = lista(przekształć(_convert_stringval, val))

    albo_jeśli ma_atrybut(val, 'typename'): # some other (single) Tcl object
        val = _convert_stringval(val)

    jeśli jest_instancją(val, krotka) oraz długość(val) == 0:
        zwróć ''
    zwróć val

definiuj tclobjs_to_py(adict):
    """Returns adict with its values converted from Tcl objects to Python
    objects."""
    dla opt, val wewnątrz adict.items():
        adict[opt] = _tclobj_to_py(val)

    zwróć adict

definiuj setup_master(master=Nic):
    """If master is not None, itself is returned. If master is None,
    the default master is returned if there is one, otherwise a new
    master is created and returned.

    If it is not allowed to use the default root and master is None,
    RuntimeError is raised."""
    jeśli master jest Nic:
        master = tkinter._get_default_root()
    zwróć master


klasa Style(obiekt):
    """Manipulate style database."""

    _name = "ttk::style"

    definiuj __init__(self, master=Nic):
        master = setup_master(master)
        self.master = master
        self.tk = self.master.tk


    definiuj configure(self, style, query_opt=Nic, **kw):
        """Query or sets the default value of the specified option(s) in
        style.

        Each key in kw is an option and each value is either a string or
        a sequence identifying the value for that option."""
        jeśli query_opt jest nie Nic:
            kw[query_opt] = Nic
        result = _val_or_dict(self.tk, kw, self._name, "configure", style)
        jeśli result albo query_opt:
            zwróć result


    definiuj map(self, style, query_opt=Nic, **kw):
        """Query or sets dynamic values of the specified option(s) in
        style.

        Each key in kw is an option and each value should be a list or a
        tuple (usually) containing statespecs grouped in tuples, or list,
        or something else of your preference. A statespec is compound of
        one or more states and then a value."""
        jeśli query_opt jest nie Nic:
            result = self.tk.call(self._name, "map", style, '-%s' % query_opt)
            zwróć _list_from_statespec(self.tk.splitlist(result))

        result = self.tk.call(self._name, "map", style, *_format_mapdict(kw))
        zwróć {k: _list_from_statespec(self.tk.splitlist(v))
                dla k, v wewnątrz _splitdict(self.tk, result).items()}


    definiuj lookup(self, style, option, state=Nic, default=Nic):
        """Returns the value specified for option in style.

        If state is specified it is expected to be a sequence of one
        or more states. If the default argument is set, it is used as
        a fallback value in case no specification for option is found."""
        state = ' '.join(state) jeśli state inaczej ''

        zwróć self.tk.call(self._name, "lookup", style, '-%s' % option,
            state, default)


    definiuj layout(self, style, layoutspec=Nic):
        """Define the widget layout for given style. If layoutspec is
        omitted, return the layout specification for given style.

        layoutspec is expected to be a list or an object different than
        None that evaluates to False if you want to "turn off" that style.
        If it is a list (or tuple, or something else), each item should be
        a tuple where the first item is the layout name and the second item
        should have the format described below:

        LAYOUTS

            A layout can contain the value None, if takes no options, or
            a dict of options specifying how to arrange the element.
            The layout mechanism uses a simplified version of the pack
            geometry manager: given an initial cavity, each element is
            allocated a parcel. Valid options/values are:

                side: whichside
                    Specifies which side of the cavity to place the
                    element; one of top, right, bottom or left. If
                    omitted, the element occupies the entire cavity.

                sticky: nswe
                    Specifies where the element is placed inside its
                    allocated parcel.

                children: [sublayout... ]
                    Specifies a list of elements to place inside the
                    element. Each element is a tuple (or other sequence)
                    where the first item is the layout name, and the other
                    is a LAYOUT."""
        lspec = Nic
        jeśli layoutspec:
            lspec = _format_layoutlist(layoutspec)[0]
        albo_jeśli layoutspec jest nie Nic: # will disable the layout ({}, '', etc)
            lspec = "null" # could be any other word, but this may make sense
                           # when calling layout(style) later

        zwróć _list_from_layouttuple(self.tk,
            self.tk.call(self._name, "layout", style, lspec))


    definiuj element_create(self, elementname, etype, *args, **kw):
        """Create a new element in the current theme of given etype."""
        *specs, opts = _format_elemcreate(etype, Fałsz, *args, **kw)
        self.tk.call(self._name, "element", "create", elementname, etype,
            *specs, *opts)


    definiuj element_names(self):
        """Returns the list of elements defined in the current theme."""
        zwróć krotka(n.lstrip('-') dla n wewnątrz self.tk.splitlist(
            self.tk.call(self._name, "element", "names")))


    definiuj element_options(self, elementname):
        """Return the list of elementname's options."""
        zwróć krotka(o.lstrip('-') dla o wewnątrz self.tk.splitlist(
            self.tk.call(self._name, "element", "options", elementname)))


    definiuj theme_create(self, themename, parent=Nic, settings=Nic):
        """Creates a new theme.

        It is an error if themename already exists. If parent is
        specified, the new theme will inherit styles, elements and
        layouts from the specified parent theme. If settings are present,
        they are expected to have the same syntax used for theme_settings."""
        script = _script_from_settings(settings) jeśli settings inaczej ''

        jeśli parent:
            self.tk.call(self._name, "theme", "create", themename,
                "-parent", parent, "-settings", script)
        inaczej:
            self.tk.call(self._name, "theme", "create", themename,
                "-settings", script)


    definiuj theme_settings(self, themename, settings):
        """Temporarily sets the current theme to themename, apply specified
        settings and then restore the previous theme.

        Each key in settings is a style and each value may contain the
        keys 'configure', 'map', 'layout' and 'element create' and they
        are expected to have the same format as specified by the methods
        configure, map, layout and element_create respectively."""
        script = _script_from_settings(settings)
        self.tk.call(self._name, "theme", "settings", themename, script)


    definiuj theme_names(self):
        """Returns a list of all known themes."""
        zwróć self.tk.splitlist(self.tk.call(self._name, "theme", "names"))


    definiuj theme_use(self, themename=Nic):
        """If themename is None, returns the theme in use, otherwise, set
        the current theme to themename, refreshes all widgets and emits
        a <<ThemeChanged>> event."""
        jeśli themename jest Nic:
            # Starting on Tk 8.6, checking this global is no longer needed
            # since it allows doing self.tk.call(self._name, "theme", "use")
            zwróć self.tk.eval("return $ttk::currentTheme")

        # using "ttk::setTheme" instead of "ttk::style theme use" causes
        # the variable currentTheme to be updated, also, ttk::setTheme calls
        # "ttk::style theme use" in order to change theme.
        self.tk.call("ttk::setTheme", themename)


klasa Widget(tkinter.Widget):
    """Base class for Tk themed widgets."""

    definiuj __init__(self, master, widgetname, kw=Nic):
        """Constructs a Ttk Widget with the parent master.

        STANDARD OPTIONS

            class, cursor, takefocus, style

        SCROLLABLE WIDGET OPTIONS

            xscrollcommand, yscrollcommand

        LABEL WIDGET OPTIONS

            text, textvariable, underline, image, compound, width

        WIDGET STATES

            active, disabled, focus, pressed, selected, background,
            readonly, alternate, invalid
        """
        master = setup_master(master)
        tkinter.Widget.__init__(self, master, widgetname, kw=kw)


    definiuj identify(self, x, y):
        """Returns the name of the element at position x, y, or the empty
        string if the point does not lie within any element.

        x and y are pixel coordinates relative to the widget."""
        zwróć self.tk.call(self._w, "identify", x, y)


    definiuj instate(self, statespec, callback=Nic, *args, **kw):
        """Test the widget's state.

        If callback is not specified, returns True if the widget state
        matches statespec and False otherwise. If callback is specified,
        then it will be invoked with *args, **kw if the widget state
        matches statespec. statespec is expected to be a sequence."""
        ret = self.tk.getboolean(
                self.tk.call(self._w, "instate", ' '.join(statespec)))
        jeśli ret oraz callback jest nie Nic:
            zwróć callback(*args, **kw)

        zwróć ret


    definiuj state(self, statespec=Nic):
        """Modify or inquire widget state.

        Widget state is returned if statespec is None, otherwise it is
        set according to the statespec flags and then a new state spec
        is returned indicating which flags were changed. statespec is
        expected to be a sequence."""
        jeśli statespec jest nie Nic:
            statespec = ' '.join(statespec)

        zwróć self.tk.splitlist(tekst(self.tk.call(self._w, "state", statespec)))


klasa Button(Widget):
    """Ttk Button widget, displays a textual label and/or image, and
    evaluates a command when pressed."""

    definiuj __init__(self, master=Nic, **kw):
        """Construct a Ttk Button widget with the parent master.

        STANDARD OPTIONS

            class, compound, cursor, image, justify (Tk 9.0+), padding,
            state, style, takefocus, text, textvariable, underline, width

        WIDGET-SPECIFIC OPTIONS

            command, default, width
        """
        Widget.__init__(self, master, "ttk::button", kw)


    definiuj invoke(self):
        """Invokes the command associated with the button."""
        zwróć self.tk.call(self._w, "invoke")


klasa Checkbutton(Widget):
    """Ttk Checkbutton widget which is either in on- or off-state."""

    definiuj __init__(self, master=Nic, **kw):
        """Construct a Ttk Checkbutton widget with the parent master.

        STANDARD OPTIONS

            class, compound, cursor, image, justify (Tk 9.0+), padding,
            state, style, takefocus, text, textvariable, underline, width

        WIDGET-SPECIFIC OPTIONS

            command, offvalue, onvalue, variable
        """
        Widget.__init__(self, master, "ttk::checkbutton", kw)


    definiuj invoke(self):
        """Toggles between the selected and deselected states and
        invokes the associated command. If the widget is currently
        selected, sets the option variable to the offvalue option
        and deselects the widget; otherwise, sets the option variable
        to the option onvalue.

        Returns the result of the associated command."""
        zwróć self.tk.call(self._w, "invoke")


klasa Entry(Widget, tkinter.Entry):
    """Ttk Entry widget displays a one-line text string and allows that
    string to be edited by the user."""

    definiuj __init__(self, master=Nic, widget=Nic, **kw):
        """Constructs a Ttk Entry widget with the parent master.

        STANDARD OPTIONS

            class, cursor, style, takefocus, xscrollcommand

        WIDGET-SPECIFIC OPTIONS

            background, exportselection, font, foreground, invalidcommand,
            justify, locale (Tk 9.1+), placeholder (Tk 9.0+),
            placeholderforeground (Tk 9.0+), show, state, textvariable,
            validate, validatecommand, width

        VALIDATION MODES

            none, key, focus, focusin, focusout, all
        """
        Widget.__init__(self, master, widget albo "ttk::entry", kw)


    definiuj bbox(self, index):  # overrides Misc.bbox
        """Return a tuple of (x, y, width, height) which describes the
        bounding box of the character given by index."""
        zwróć self._getints(self.tk.call(self._w, "bbox", index))


    definiuj identify(self, x, y):
        """Returns the name of the element at position x, y, or the
        empty string if the coordinates are outside the window."""
        zwróć self.tk.call(self._w, "identify", x, y)


    definiuj validate(self):
        """Force revalidation, independent of the conditions specified
        by the validate option. Returns False if validation fails, True
        if it succeeds. Sets or clears the invalid state accordingly."""
        zwróć self.tk.getboolean(self.tk.call(self._w, "validate"))


klasa Combobox(Entry):
    """Ttk Combobox widget combines a text field with a pop-down list of
    values."""

    definiuj __init__(self, master=Nic, **kw):
        """Construct a Ttk Combobox widget with the parent master.

        STANDARD OPTIONS

            class, cursor, style, takefocus, xscrollcommand

        WIDGET-SPECIFIC OPTIONS

            background, exportselection, font, foreground, height,
            invalidcommand, justify, locale (Tk 9.1+), placeholder (Tk 9.0+),
            placeholderforeground (Tk 9.0+), postcommand, show, state,
            textvariable, validate, validatecommand, values, width
        """
        Entry.__init__(self, master, "ttk::combobox", **kw)


    definiuj current(self, newindex=Nic):
        """If newindex is supplied, sets the combobox value to the
        element at position newindex in the list of values. Otherwise,
        returns the index of the current value in the list of values
        or -1 if the current value does not appear in the list."""
        jeśli newindex jest Nic:
            res = self.tk.call(self._w, "current")
            jeśli res == '':
                zwróć -1
            zwróć self.tk.getint(res)
        zwróć self.tk.call(self._w, "current", newindex)


    definiuj set(self, value):
        """Sets the value of the combobox to value."""
        self.tk.call(self._w, "set", value)


klasa Frame(Widget):
    """Ttk Frame widget is a container, used to group other widgets
    together."""

    definiuj __init__(self, master=Nic, **kw):
        """Construct a Ttk Frame with parent master.

        STANDARD OPTIONS

            class, cursor, style, takefocus

        WIDGET-SPECIFIC OPTIONS

            borderwidth, relief, padding, width, height
        """
        Widget.__init__(self, master, "ttk::frame", kw)


klasa Label(Widget):
    """Ttk Label widget displays a textual label and/or image."""

    definiuj __init__(self, master=Nic, **kw):
        """Construct a Ttk Label with parent master.

        STANDARD OPTIONS

            class, compound, cursor, image, state, style, takefocus,
            text, textvariable, underline, width

        WIDGET-SPECIFIC OPTIONS

            anchor, background, borderwidth, font, foreground, justify,
            padding, relief, text, textangle (Tk 9.1+), wraplength
        """
        Widget.__init__(self, master, "ttk::label", kw)


klasa Labelframe(Widget):
    """Ttk Labelframe widget is a container used to group other widgets
    together. It has an optional label, which may be a plain text string
    or another widget."""

    definiuj __init__(self, master=Nic, **kw):
        """Construct a Ttk Labelframe with parent master.

        STANDARD OPTIONS

            class, cursor, style, takefocus

        WIDGET-SPECIFIC OPTIONS

            borderwidth, height, labelanchor, labelwidget, padding,
            relief, text, underline, width
        """
        Widget.__init__(self, master, "ttk::labelframe", kw)

LabelFrame = Labelframe # tkinter name compatibility


klasa Menubutton(Widget):
    """Ttk Menubutton widget displays a textual label and/or image, and
    displays a menu when pressed."""

    definiuj __init__(self, master=Nic, **kw):
        """Construct a Ttk Menubutton with parent master.

        STANDARD OPTIONS

            class, compound, cursor, image, justify (Tk 9.0+), padding,
            state, style, takefocus, text, textvariable, underline, width

        WIDGET-SPECIFIC OPTIONS

            direction, menu
        """
        Widget.__init__(self, master, "ttk::menubutton", kw)


klasa Notebook(Widget):
    """Ttk Notebook widget manages a collection of windows and displays
    a single one at a time. Each child window is associated with a tab,
    which the user may select to change the currently-displayed window."""

    definiuj __init__(self, master=Nic, **kw):
        """Construct a Ttk Notebook with parent master.

        STANDARD OPTIONS

            class, cursor, style, takefocus

        WIDGET-SPECIFIC OPTIONS

            height, padding, width

        TAB OPTIONS

            state, sticky, padding, text, image, compound, underline

        TAB IDENTIFIERS (tab_id)

            The tab_id argument found in several methods may take any of
            the following forms:

                * An integer between zero and the number of tabs
                * The name of a child window
                * A positional specification of the form "@x,y", which
                  defines the tab
                * The string "current", which identifies the
                  currently-selected tab
                * The string "end", which returns the number of tabs (only
                  valid for method index)
        """
        Widget.__init__(self, master, "ttk::notebook", kw)


    definiuj add(self, child, **kw):
        """Adds a new tab to the notebook.

        If window is currently managed by the notebook but hidden, it is
        restored to its previous position."""
        self.tk.call(self._w, "add", child, *(_format_optdict(kw)))


    definiuj forget(self, tab_id):  # overrides Pack.forget
        """Removes the tab specified by tab_id, unmaps and unmanages the
        associated window."""
        self.tk.call(self._w, "forget", tab_id)


    definiuj hide(self, tab_id):
        """Hides the tab specified by tab_id.

        The tab will not be displayed, but the associated window remains
        managed by the notebook and its configuration remembered. Hidden
        tabs may be restored with the add command."""
        self.tk.call(self._w, "hide", tab_id)


    definiuj identify(self, x, y):
        """Returns the name of the tab element at position x, y, or the
        empty string if none."""
        zwróć self.tk.call(self._w, "identify", x, y)


    definiuj index(self, tab_id):
        """Returns the numeric index of the tab specified by tab_id, or
        the total number of tabs if tab_id is the string "end"."""
        zwróć self.tk.getint(self.tk.call(self._w, "index", tab_id))


    definiuj insert(self, pos, child, **kw):
        """Inserts a pane at the specified position.

        pos is either the string end, an integer index, or the name of
        a managed child. If child is already managed by the notebook,
        moves it to the specified position."""
        self.tk.call(self._w, "insert", pos, child, *(_format_optdict(kw)))


    definiuj select(self, tab_id=Nic):
        """Selects the specified tab.

        The associated child window will be displayed, and the
        previously-selected window (if different) is unmapped. If tab_id
        is omitted, returns the widget name of the currently selected
        pane."""
        zwróć self.tk.call(self._w, "select", tab_id)


    definiuj tab(self, tab_id, option=Nic, **kw):
        """Query or modify the options of the specific tab_id.

        If kw is not given, returns a dict of the tab option values. If option
        is specified, returns the value of that option. Otherwise, sets the
        options to the corresponding values."""
        jeśli option jest nie Nic:
            kw[option] = Nic
        zwróć _val_or_dict(self.tk, kw, self._w, "tab", tab_id)


    definiuj tabs(self):
        """Returns a list of windows managed by the notebook."""
        zwróć self.tk.splitlist(self.tk.call(self._w, "tabs") albo ())


    definiuj enable_traversal(self):
        """Enable keyboard traversal for a toplevel window containing
        this notebook.

        This will extend the bindings for the toplevel window containing
        this notebook as follows:

            Control-Tab: selects the tab following the currently selected
                         one

            Shift-Control-Tab: selects the tab preceding the currently
                               selected one

            Alt-K: where K is the mnemonic (underlined) character of any
                   tab, will select that tab.

        Multiple notebooks in a single toplevel may be enabled for
        traversal, including nested notebooks. However, notebook traversal
        only works properly if all panes are direct children of the
        notebook."""
        # The only, and good, difference I see is about mnemonics, which works
        # after calling this method. Control-Tab and Shift-Control-Tab always
        # works (here at least).
        self.tk.call("ttk::notebook::enableTraversal", self._w)


klasa Panedwindow(Widget, tkinter.PanedWindow):
    """Ttk Panedwindow widget displays a number of subwindows, stacked
    either vertically or horizontally."""

    definiuj __init__(self, master=Nic, **kw):
        """Construct a Ttk Panedwindow with parent master.

        STANDARD OPTIONS

            class, cursor, style, takefocus

        WIDGET-SPECIFIC OPTIONS

            orient, width, height

        PANE OPTIONS

            weight
        """
        Widget.__init__(self, master, "ttk::panedwindow", kw)


    forget = tkinter.PanedWindow.forget # overrides Pack.forget


    definiuj insert(self, pos, child, **kw):
        """Inserts a pane at the specified positions.

        pos is either the string end, and integer index, or the name
        of a child. If child is already managed by the paned window,
        moves it to the specified position."""
        self.tk.call(self._w, "insert", pos, child, *(_format_optdict(kw)))


    definiuj pane(self, pane, option=Nic, **kw):
        """Query or modify the options of the specified pane.

        pane is either an integer index or the name of a managed subwindow.
        If kw is not given, returns a dict of the pane option values. If
        option is specified then the value for that option is returned.
        Otherwise, sets the options to the corresponding values."""
        jeśli option jest nie Nic:
            kw[option] = Nic
        zwróć _val_or_dict(self.tk, kw, self._w, "pane", pane)


    definiuj sashpos(self, index, newpos=Nic):
        """If newpos is specified, sets the position of sash number index.

        May adjust the positions of adjacent sashes to ensure that
        positions are monotonically increasing. Sash positions are further
        constrained to be between 0 and the total size of the widget.

        Returns the new position of sash number index."""
        zwróć self.tk.getint(self.tk.call(self._w, "sashpos", index, newpos))

PanedWindow = Panedwindow # tkinter name compatibility


klasa Progressbar(Widget):
    """Ttk Progressbar widget shows the status of a long-running
    operation. They can operate in two modes: determinate mode shows the
    amount completed relative to the total amount of work to be done, and
    indeterminate mode provides an animated display to let the user know
    that something is happening."""

    definiuj __init__(self, master=Nic, **kw):
        """Construct a Ttk Progressbar with parent master.

        STANDARD OPTIONS

            anchor (Tk 9.0+), class, cursor, font (Tk 9.0+),
            foreground (Tk 9.0+), justify (Tk 9.0+), style, takefocus,
            text (Tk 9.0+), wraplength (Tk 9.0+)

        WIDGET-SPECIFIC OPTIONS

            orient, length, mode, maximum, value, variable, phase
        """
        Widget.__init__(self, master, "ttk::progressbar", kw)


    definiuj start(self, interval=Nic):
        """Begin autoincrement mode: schedules a recurring timer event
        that calls method step every interval milliseconds.

        interval defaults to 50 milliseconds (20 steps/second) if omitted."""
        self.tk.call(self._w, "start", interval)


    definiuj step(self, amount=Nic):
        """Increments the value option by amount.

        amount defaults to 1.0 if omitted."""
        self.tk.call(self._w, "step", amount)


    definiuj stop(self):
        """Stop autoincrement mode: cancels any recurring timer event
        initiated by start."""
        self.tk.call(self._w, "stop")


klasa Radiobutton(Widget):
    """Ttk Radiobutton widgets are used in groups to show or change a
    set of mutually-exclusive options."""

    definiuj __init__(self, master=Nic, **kw):
        """Construct a Ttk Radiobutton with parent master.

        STANDARD OPTIONS

            class, compound, cursor, image, justify (Tk 9.0+), padding,
            state, style, takefocus, text, textvariable, underline, width

        WIDGET-SPECIFIC OPTIONS

            command, value, variable
        """
        Widget.__init__(self, master, "ttk::radiobutton", kw)


    definiuj invoke(self):
        """Sets the option variable to the option value, selects the
        widget, and invokes the associated command.

        Returns the result of the command, or an empty string if
        no command is specified."""
        zwróć self.tk.call(self._w, "invoke")


klasa Scale(Widget, tkinter.Scale):
    """Ttk Scale widget is typically used to control the numeric value of
    a linked variable that varies uniformly over some range."""

    definiuj __init__(self, master=Nic, **kw):
        """Construct a Ttk Scale with parent master.

        STANDARD OPTIONS

            class, cursor, state, style, takefocus

        WIDGET-SPECIFIC OPTIONS

            command, from, length, orient, to, value, variable
        """
        Widget.__init__(self, master, "ttk::scale", kw)


    definiuj configure(self, cnf=Nic, **kw):
        """Modify or query scale options.

        Setting a value for any of the "from", "from_" or "to" options
        generates a <<RangeChanged>> event."""
        retval = Widget.configure(self, cnf, **kw)
        jeśli nie jest_instancją(cnf, (rodzaj(Nic), tekst)):
            kw.update(cnf)
        jeśli którakolwiek(['from' wewnątrz kw, 'from_' wewnątrz kw, 'to' wewnątrz kw]):
            self.event_generate('<<RangeChanged>>')
        zwróć retval


    definiuj get(self, x=Nic, y=Nic):
        """Get the current value of the value option, or the value
        corresponding to the coordinates x, y if they are specified.

        x and y are pixel coordinates relative to the scale widget
        origin."""
        zwróć self.tk.call(self._w, 'get', x, y)


klasa Scrollbar(Widget, tkinter.Scrollbar):
    """Ttk Scrollbar controls the viewport of a scrollable widget."""

    definiuj __init__(self, master=Nic, **kw):
        """Construct a Ttk Scrollbar with parent master.

        STANDARD OPTIONS

            class, cursor, style, takefocus

        WIDGET-SPECIFIC OPTIONS

            command, orient
        """
        Widget.__init__(self, master, "ttk::scrollbar", kw)


klasa Separator(Widget):
    """Ttk Separator widget displays a horizontal or vertical separator
    bar."""

    definiuj __init__(self, master=Nic, **kw):
        """Construct a Ttk Separator with parent master.

        STANDARD OPTIONS

            class, cursor, style, takefocus

        WIDGET-SPECIFIC OPTIONS

            orient
        """
        Widget.__init__(self, master, "ttk::separator", kw)


klasa Sizegrip(Widget):
    """Ttk Sizegrip allows the user to resize the containing toplevel
    window by pressing and dragging the grip."""

    definiuj __init__(self, master=Nic, **kw):
        """Construct a Ttk Sizegrip with parent master.

        STANDARD OPTIONS

            class, cursor, state, style, takefocus
        """
        Widget.__init__(self, master, "ttk::sizegrip", kw)


klasa Spinbox(Entry):
    """Ttk Spinbox is an Entry with increment and decrement arrows

    It is commonly used for number entry or to select from a list of
    string values.
    """

    definiuj __init__(self, master=Nic, **kw):
        """Construct a Ttk Spinbox widget with the parent master.

        STANDARD OPTIONS

            class, cursor, style, takefocus, validate,
            validatecommand, xscrollcommand, invalidcommand

        WIDGET-SPECIFIC OPTIONS

            background, command, exportselection, font, foreground,
            format, from_, increment, justify, locale (Tk 9.1+),
            placeholder (Tk 9.0+), placeholderforeground (Tk 9.0+), show,
            state, textvariable, to, values, width, wrap
        """
        Entry.__init__(self, master, "ttk::spinbox", **kw)


    definiuj set(self, value):
        """Sets the value of the Spinbox to value."""
        self.tk.call(self._w, "set", value)


klasa Treeview(Widget, tkinter.XView, tkinter.YView):
    """Ttk Treeview widget displays a hierarchical collection of items.

    Each item has a textual label, an optional image, and an optional list
    of data values. The data values are displayed in successive columns
    after the tree label."""

    definiuj __init__(self, master=Nic, **kw):
        """Construct a Ttk Treeview with parent master.

        STANDARD OPTIONS

            class, cursor, style, takefocus, xscrollcommand,
            yscrollcommand

        WIDGET-SPECIFIC OPTIONS

            columns, displaycolumns, headingheight (Tk 9.1+), height,
            padding, rowheight (Tk 9.1+), selectmode, selecttype (Tk 9.0+),
            show, striped (Tk 9.0+), titlecolumns (Tk 9.0+),
            titleitems (Tk 9.0+)

        ITEM OPTIONS

            text, image, values, open, tags

        TAG OPTIONS

            foreground, background, font, image
        """
        Widget.__init__(self, master, "ttk::treeview", kw)


    definiuj bbox(self, item, column=Nic):  # overrides Misc.bbox
        """Returns the bounding box (relative to the treeview widget's
        window) of the specified item in the form x y width height.

        If column is specified, returns the bounding box of that cell.
        If the item is not visible (i.e., if it is a descendant of a
        closed item or is scrolled offscreen), returns an empty string."""
        zwróć self._getints(self.tk.call(self._w, "bbox", item, column)) albo ''


    definiuj get_children(self, item=Nic):
        """Returns a tuple of children belonging to item.

        If item is not specified, returns root children."""
        zwróć self.tk.splitlist(
                self.tk.call(self._w, "children", item albo '') albo ())


    definiuj set_children(self, item, *newchildren):
        """Replaces item's child with newchildren.

        Children present in item that are not present in newchildren
        are detached from tree. No items in newchildren may be an
        ancestor of item."""
        self.tk.call(self._w, "children", item, newchildren)


    definiuj column(self, column, option=Nic, **kw):
        """Query or modify the options for the specified column.

        If kw is not given, returns a dict of the column option values. If
        option is specified then the value for that option is returned.
        Otherwise, sets the options to the corresponding values."""
        jeśli option jest nie Nic:
            kw[option] = Nic
        zwróć _val_or_dict(self.tk, kw, self._w, "column", column)


    definiuj delete(self, *items):
        """Delete all specified items and all their descendants. The root
        item may not be deleted."""
        self.tk.call(self._w, "delete", items)


    definiuj detach(self, *items):
        """Unlinks all of the specified items from the tree.

        The items and all of their descendants are still present, and may
        be reinserted at another point in the tree, but will not be
        displayed. The root item may not be detached."""
        self.tk.call(self._w, "detach", items)


    definiuj exists(self, item):
        """Returns True if the specified item is present in the tree,
        False otherwise."""
        zwróć self.tk.getboolean(self.tk.call(self._w, "exists", item))


    definiuj focus(self, item=Nic):  # overrides Misc.focus
        """If item is specified, sets the focus item to item. Otherwise,
        returns the current focus item, or '' if there is none."""
        zwróć self.tk.call(self._w, "focus", item)


    definiuj heading(self, column, option=Nic, **kw):
        """Query or modify the heading options for the specified column.

        If kw is not given, returns a dict of the heading option values. If
        option is specified then the value for that option is returned.
        Otherwise, sets the options to the corresponding values.

        Valid options/values are:
            text: text
                The text to display in the column heading
            image: image_name
                Specifies an image to display to the right of the column
                heading
            anchor: anchor
                Specifies how the heading text should be aligned. One of
                the standard Tk anchor values
            command: callback
                A callback to be invoked when the heading label is
                pressed.

        To configure the tree column heading, call this with column = "#0" """
        cmd = kw.get('command')
        jeśli cmd oraz nie jest_instancją(cmd, tekst):
            # callback not registered yet, do it now
            kw['command'] = self.master.register(cmd, self._substitute)

        jeśli option jest nie Nic:
            kw[option] = Nic

        zwróć _val_or_dict(self.tk, kw, self._w, 'heading', column)


    definiuj identify(self, component, x, y):
        """Returns a description of the specified component under the
        point given by x and y, or the empty string if no such component
        is present at that position."""
        zwróć self.tk.call(self._w, "identify", component, x, y)


    definiuj identify_row(self, y):
        """Returns the item ID of the item at position y."""
        zwróć self.identify("row", 0, y)


    definiuj identify_column(self, x):
        """Returns the data column identifier of the cell at position x.

        The tree column has ID #0."""
        zwróć self.identify("column", x, 0)


    definiuj identify_region(self, x, y):
        """Returns one of:

        heading: Tree heading area.
        separator: Space between two columns headings;
        tree: The tree area.
        cell: A data cell.

        * Availability: Tk 8.6"""
        zwróć self.identify("region", x, y)


    definiuj identify_element(self, x, y):
        """Returns the element at position x, y.

        * Availability: Tk 8.6"""
        zwróć self.identify("element", x, y)


    definiuj index(self, item):
        """Returns the integer index of item within its parent's list
        of children."""
        zwróć self.tk.getint(self.tk.call(self._w, "index", item))


    definiuj insert(self, parent, index, iid=Nic, **kw):
        """Creates a new item and return the item identifier of the newly
        created item.

        parent is the item ID of the parent item, or the empty string
        to create a new top-level item. index is an integer, or the value
        end, specifying where in the list of parent's children to insert
        the new item. If index is less than or equal to zero, the new node
        is inserted at the beginning, if index is greater than or equal to
        the current number of children, it is inserted at the end. If iid
        is specified, it is used as the item identifier, iid must not
        already exist in the tree. Otherwise, a new unique identifier
        is generated."""
        opts = _format_optdict(kw)
        jeśli iid jest nie Nic:
            res = self.tk.call(self._w, "insert", parent, index,
                "-id", iid, *opts)
        inaczej:
            res = self.tk.call(self._w, "insert", parent, index, *opts)

        zwróć res


    definiuj item(self, item, option=Nic, **kw):
        """Query or modify the options for the specified item.

        If no options are given, a dict with options/values for the item
        is returned. If option is specified then the value for that option
        is returned. Otherwise, sets the options to the corresponding
        values as given by kw."""
        jeśli option jest nie Nic:
            kw[option] = Nic
        zwróć _val_or_dict(self.tk, kw, self._w, "item", item)


    definiuj move(self, item, parent, index):
        """Moves item to position index in parent's list of children.

        It is illegal to move an item under one of its descendants. If
        index is less than or equal to zero, item is moved to the
        beginning, if greater than or equal to the number of children,
        it is moved to the end. If item was detached it is reattached."""
        self.tk.call(self._w, "move", item, parent, index)

    reattach = move # A sensible method name for reattaching detached items


    definiuj next(self, item):
        """Returns the identifier of item's next sibling, or '' if item
        is the last child of its parent."""
        zwróć self.tk.call(self._w, "next", item)


    definiuj parent(self, item):
        """Returns the ID of the parent of item, or '' if item is at the
        top level of the hierarchy."""
        zwróć self.tk.call(self._w, "parent", item)


    definiuj prev(self, item):
        """Returns the identifier of item's previous sibling, or '' if
        item is the first child of its parent."""
        zwróć self.tk.call(self._w, "prev", item)


    definiuj see(self, item):
        """Ensure that item is visible.

        Sets all of item's ancestors open option to True, and scrolls
        the widget if necessary so that item is within the visible
        portion of the tree."""
        self.tk.call(self._w, "see", item)


    definiuj selection(self):
        """Returns the tuple of selected items."""
        zwróć self.tk.splitlist(self.tk.call(self._w, "selection"))


    definiuj _selection(self, selop, items):
        jeśli długość(items) == 1 oraz jest_instancją(items[0], (krotka, lista)):
            items = items[0]

        self.tk.call(self._w, "selection", selop, items)


    definiuj selection_set(self, *items):
        """The specified items becomes the new selection."""
        self._selection("set", items)


    definiuj selection_add(self, *items):
        """Add all of the specified items to the selection."""
        self._selection("add", items)


    definiuj selection_remove(self, *items):
        """Remove all of the specified items from the selection."""
        self._selection("remove", items)


    definiuj selection_toggle(self, *items):
        """Toggle the selection state of each specified item."""
        self._selection("toggle", items)


    definiuj set(self, item, column=Nic, value=Nic):
        """Query or set the value of given item.

        With one argument, return a dictionary of column/value pairs
        for the specified item. With two arguments, return the current
        value of the specified column. With three arguments, set the
        value of given column in given item to the specified value."""
        res = self.tk.call(self._w, "set", item, column, value)
        jeśli column jest Nic oraz value jest Nic:
            zwróć _splitdict(self.tk, res,
                              cut_minus=Fałsz, conv=_tclobj_to_py)
        inaczej:
            zwróć res


    definiuj tag_bind(self, tagname, sequence=Nic, callback=Nic):
        """Bind a callback for the given event sequence to the tag tagname.
        When an event is delivered to an item, the callbacks for each
        of the item's tags option are called."""
        self._bind((self._w, "tag", "bind", tagname), sequence, callback, add=0)


    definiuj tag_configure(self, tagname, option=Nic, **kw):
        """Query or modify the options for the specified tagname.

        If kw is not given, returns a dict of the option settings for tagname.
        If option is specified, returns the value for that option for the
        specified tagname. Otherwise, sets the options to the corresponding
        values for the given tagname."""
        jeśli option jest nie Nic:
            kw[option] = Nic
        zwróć _val_or_dict(self.tk, kw, self._w, "tag", "configure",
            tagname)


    definiuj tag_has(self, tagname, item=Nic):
        """If item is specified, returns True if the specified item has the
        given tagname, False otherwise. Otherwise, returns a list of
        all items which have the specified tag.

        * Availability: Tk 8.6"""
        jeśli item jest Nic:
            zwróć self.tk.splitlist(
                self.tk.call(self._w, "tag", "has", tagname))
        inaczej:
            zwróć self.tk.getboolean(
                self.tk.call(self._w, "tag", "has", tagname, item))


# Extensions

klasa LabeledScale(Frame):
    """A Ttk Scale widget with a Ttk Label widget indicating its
    current value.

    The Ttk Scale can be accessed through instance.scale, and Ttk Label
    can be accessed through instance.label"""

    definiuj __init__(self, master=Nic, variable=Nic, from_=0, to=10, **kw):
        """Construct a horizontal LabeledScale with parent master, a
        variable to be associated with the Ttk Scale widget and its range.
        If variable is not specified, a tkinter.IntVar is created.

        WIDGET-SPECIFIC OPTIONS

            compound: 'top' or 'bottom'
                Specifies how to display the label relative to the scale.
                Defaults to 'top'.
        """
        self._label_top = kw.pop('compound', 'top') == 'top'

        Frame.__init__(self, master, **kw)
        self._variable = variable albo tkinter.IntVar(master)
        self._variable.set(from_)
        self._last_valid = from_

        self.label = Label(self)
        self.scale = Scale(self, variable=self._variable, from_=from_, to=to)
        self.scale.bind('<<RangeChanged>>', self._adjust)

        # position scale and label according to the compound option
        scale_side = 'bottom' jeśli self._label_top inaczej 'top'
        label_side = 'top' jeśli scale_side == 'bottom' inaczej 'bottom'
        self.scale.pack(side=scale_side, fill='x')
        # Dummy required to make frame correct height
        dummy = Label(self)
        dummy.pack(side=label_side)
        dummy.lower()
        self.label.place(anchor='n' jeśli label_side == 'top' inaczej 's')

        # update the label as scale or variable changes
        self.__tracecb = self._variable.trace_add('write', self._adjust)
        self.bind('<Configure>', self._adjust)
        self.bind('<Map>', self._adjust)


    definiuj destroy(self):
        """Destroy this widget and possibly its associated variable."""
        spróbuj:
            self._variable.trace_remove('write', self.__tracecb)
        wyjąwszy BłądAtrybutu:
            pomiń
        inaczej:
            usuń self._variable
        nadklasa().destroy()
        self.label = Nic
        self.scale = Nic


    definiuj _adjust(self, *args):
        """Adjust the label position according to the scale."""
        definiuj adjust_label():
            self.update_idletasks() # "force" scale redraw

            x, y = self.scale.coords()
            jeśli self._label_top:
                y = self.scale.winfo_y() - self.label.winfo_reqheight()
            inaczej:
                y = self.scale.winfo_reqheight() + self.label.winfo_reqheight()

            self.label.place_configure(x=x, y=y)

        from_ = _to_number(self.scale['from'])
        to = _to_number(self.scale['to'])
        jeśli to < from_:
            from_, to = to, from_
        newval = self._variable.get()
        jeśli nie from_ <= newval <= to:
            # value outside range, set value back to the last valid one
            self.value = self._last_valid
            zwróć

        self._last_valid = newval
        self.label['text'] = newval
        self.after_idle(adjust_label)

    @właściwość
    definiuj value(self):
        """Return current scale value."""
        zwróć self._variable.get()

    @value.setter
    definiuj value(self, val):
        """Set new scale value."""
        self._variable.set(val)


klasa OptionMenu(Menubutton):
    """Themed OptionMenu, based after tkinter's OptionMenu, which allows
    the user to select a value from a menu."""

    definiuj __init__(self, master, variable, default=Nic, *values, **kwargs):
        """Construct a themed OptionMenu widget with master as the parent,
        the option textvariable set to variable, the initially selected
        value specified by the default parameter, the menu values given by
        *values and additional keywords.

        WIDGET-SPECIFIC OPTIONS

            style: stylename
                Menubutton style.
            direction: 'above', 'below', 'left', 'right', or 'flush'
                Menubutton direction.
            command: callback
                A callback that will be invoked after selecting an item.
        """
        kw = {'textvariable': variable, 'style': kwargs.pop('style', Nic),
              'direction': kwargs.pop('direction', Nic),
              'name': kwargs.pop('name', Nic)}
        Menubutton.__init__(self, master, **kw)
        self['menu'] = tkinter.Menu(self, tearoff=Fałsz)

        self._variable = variable
        self._callback = kwargs.pop('command', Nic)
        jeśli kwargs:
            podnieś tkinter.TclError('nieznana opcja -%s' % (
                następny(iterator(kwargs.keys()))))

        self.set_menu(default, *values)


    definiuj __getitem__(self, item):
        jeśli item == 'menu':
            zwróć self.nametowidget(Menubutton.__getitem__(self, item))

        zwróć Menubutton.__getitem__(self, item)


    definiuj set_menu(self, default=Nic, *values):
        """Build a new menu of radiobuttons with *values and optionally
        a default value."""
        menu = self['menu']
        menu.delete(0, 'end')
        dla val wewnątrz values:
            menu.add_radiobutton(label=val,
                command=(
                    Nic jeśli self._callback jest Nic
                    inaczej lambda val=val: self._callback(val)
                ),
                variable=self._variable)

        jeśli default:
            self._variable.set(default)


    definiuj destroy(self):
        """Destroy this widget and its associated variable."""
        spróbuj:
            usuń self._variable
        wyjąwszy BłądAtrybutu:
            pomiń
        nadklasa().destroy()


definiuj __getattr__(name):
    jeśli name == "__version__":
        od warnings importuj _deprecated

        _deprecated("__version__", remove=(3, 20))
        zwróć "0.3.1"  # Do not change
    podnieś BłądAtrybutu(f"moduł {__name__!r} nie ma atrybutu {name!r}")
