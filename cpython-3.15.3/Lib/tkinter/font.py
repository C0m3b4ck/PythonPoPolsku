"""Utilities to help work with fonts in Tkinter."""

# Tkinter font wrapper
#
# written by Fredrik Lundh, February 1998
#

importuj itertools
importuj tkinter

__all__ = ["NORMAL", "ROMAN", "BOLD", "ITALIC",
           "nametofont", "Font", "families", "names"]

# weight/slant
NORMAL = "normal"
ROMAN = "roman"
BOLD   = "bold"
ITALIC = "italic"


definiuj nametofont(name, root=Nic):
    """Given the name of a tk named font, returns a Font representation.
    """
    zwróć Font(name=name, exists=Prawda, root=root)


klasa Font:
    """Represents a named font.

    Constructor options are:

    font -- font specifier (name, system font, or (family, size, style)-tuple)
    name -- name to use for this font configuration (defaults to a unique name)
    exists -- does a named font by this name already exist?
       Creates a new named font if False, points to the existing font if True.
       Raises _tkinter.TclError if the assertion is false.

       the following are ignored if font is specified:

    family -- font 'family', e.g. Courier, Times, Helvetica
    size -- font size in points
    weight -- font thickness: NORMAL, BOLD
    slant -- font slant: ROMAN, ITALIC
    underline -- font underlining: false (0), true (1)
    overstrike -- font strikeout: false (0), true (1)

    """

    counter = itertools.count(1)

    definiuj _set(self, kw):
        options = []
        dla k, v wewnątrz kw.items():
            options.append("-"+k)
            options.append(tekst(v))
        zwróć krotka(options)

    definiuj _get(self, args):
        options = []
        dla k wewnątrz args:
            options.append("-"+k)
        zwróć krotka(options)

    definiuj _mkdict(self, args):
        options = {}
        dla i wewnątrz zakres(0, długość(args), 2):
            options[args[i][1:]] = args[i+1]
        zwróć options

    definiuj __init__(self, root=Nic, font=Nic, name=Nic, exists=Fałsz,
                 **options):
        jeśli root jest Nic:
            root = tkinter._get_default_root('use font')
        tk = pobierz_atrybut(root, 'tk', root)
        jeśli font:
            # start from the settings of the given font
            spróbuj:
                # a named font: copy its options, preserving the size,
                # which can be negative (specified in pixels)
                font = tk.splitlist(tk.call("font", "configure", font))
            wyjąwszy tkinter.TclError:
                # a font description: resolve it ("font configure" only
                # accepts a font name); this loses a size in pixels
                font = tk.splitlist(tk.call("font", "actual", font))
        inaczej:
            font = self._set(options)
        jeśli nie name:
            name = "font" + tekst(następny(self.counter))
        self.name = name

        jeśli exists:
            self.delete_font = Fałsz
            # confirm font exists
            name = pobierz_atrybut(name, 'string', name)  # can be a Tcl object
            jeśli name nie wewnątrz tk.splitlist(tk.call("font", "names")):
                podnieś tkinter._tkinter.TclError(
                    "czcionka o nazwie %s nie istnieje" % (self.name,))
            # if font config info supplied, apply it
            jeśli font:
                tk.call("font", "configure", self.name, *font)
        inaczej:
            # create new font (raises TclError if the font exists)
            tk.call("font", "create", self.name, *font)
            self.delete_font = Prawda
        self._tk = tk
        self._split = tk.splitlist
        self._call  = tk.call

    definiuj __str__(self):
        zwróć tekst(self.name)

    definiuj __repr__(self):
        zwróć f"<{self.__class__.__module__}.{self.__class__.__qualname__}" \
               f" object {self.name!r}>"

    definiuj __eq__(self, other):
        jeśli nie jest_instancją(other, Font):
            zwróć Niezaimplementowane
        name = self.name
        other_name = other.name
        jeśli rodzaj(name) jest nie rodzaj(other_name):
            # A Tcl object does not compare equal to a string.
            name = pobierz_atrybut(name, 'string', name)
            other_name = pobierz_atrybut(other_name, 'string', other_name)
        zwróć name == other_name oraz self._tk == other._tk

    definiuj __getitem__(self, key):
        zwróć self.cget(key)

    definiuj __setitem__(self, key, value):
        self.configure(**{key: value})

    __iter__ = Nic  # prevent using __getitem__ for iteration

    definiuj __del__(self):
        spróbuj:
            jeśli self.delete_font:
                self._call("font", "delete", self.name)
        wyjąwszy Wyjątek:
            pomiń

    definiuj copy(self):
        "Return a distinct copy of the current font"
        zwróć Font(self._tk, self.name)

    definiuj actual(self, option=Nic, displayof=Nic):
        "Return actual font attributes"
        args = ()
        jeśli displayof:
            args = ('-displayof', displayof)
        jeśli option:
            args = args + ('-' + option, )
            zwróć self._call("font", "actual", self.name, *args)
        inaczej:
            zwróć self._mkdict(
                self._split(self._call("font", "actual", self.name, *args)))

    definiuj cget(self, option):
        "Get font attribute"
        zwróć self._call("font", "config", self.name, "-"+option)

    definiuj config(self, **options):
        "Modify font attributes"
        jeśli options:
            self._call("font", "config", self.name,
                  *self._set(options))
        inaczej:
            zwróć self._mkdict(
                self._split(self._call("font", "config", self.name)))

    configure = config

    definiuj measure(self, text, displayof=Nic):
        "Return text width"
        args = (text,)
        jeśli displayof:
            args = ('-displayof', displayof, text)
        zwróć self._tk.getint(self._call("font", "measure", self.name, *args))

    definiuj metrics(self, *options, **kw):
        """Return font metrics.

        For best performance, create a dummy widget
        using this font before calling this method."""
        args = ()
        displayof = kw.pop('displayof', Nic)
        jeśli displayof:
            args = ('-displayof', displayof)
        jeśli options:
            args = args + self._get(options)
            zwróć self._tk.getint(
                self._call("font", "metrics", self.name, *args))
        inaczej:
            res = self._split(self._call("font", "metrics", self.name, *args))
            options = {}
            dla i wewnątrz zakres(0, długość(res), 2):
                options[res[i][1:]] = self._tk.getint(res[i+1])
            zwróć options


definiuj families(root=Nic, displayof=Nic):
    "Get font families (as a tuple)"
    jeśli root jest Nic:
        root = tkinter._get_default_root('use font.families()')
    args = ()
    jeśli displayof:
        args = ('-displayof', displayof)
    zwróć root.tk.splitlist(root.tk.call("font", "families", *args))


definiuj names(root=Nic):
    "Get names of defined fonts (as a tuple)"
    jeśli root jest Nic:
        root = tkinter._get_default_root('use font.names()')
    zwróć root.tk.splitlist(root.tk.call("font", "names"))


definiuj __getattr__(name):
    jeśli name == "__version__":
        od warnings importuj _deprecated

        _deprecated("__version__", remove=(3, 20))
        zwróć "0.9"  # Do not change
    podnieś BłądAtrybutu(f"moduł {__name__!r} nie ma atrybutu {name!r}")


# --------------------------------------------------------------------
# test stuff

jeśli __name__ == "__main__":

    root = tkinter.Tk()

    # create a font
    f = Font(family="times", size=30, weight=NORMAL)

    wyświetl(f.actual())
    wyświetl(f.actual("family"))
    wyświetl(f.actual("weight"))

    wyświetl(f.config())
    wyświetl(f.cget("family"))
    wyświetl(f.cget("weight"))

    wyświetl(names())

    wyświetl(f.measure("hello"), f.metrics("linespace"))

    wyświetl(f.metrics(displayof=root))

    f = Font(font=("Courier", 20, "bold"))
    wyświetl(f.measure("hello"), f.metrics("linespace", displayof=root))

    w = tkinter.Label(root, text="Hello, world", font=f)
    w.pack()

    w = tkinter.Button(root, text="Quit!", command=root.destroy)
    w.pack()

    fb = Font(font=w["font"]).copy()
    fb.config(weight=BOLD)

    w.config(font=fb)

    tkinter.mainloop()
