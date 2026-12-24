# turtle.py: a Tkinter based turtle graphics module for Python
# Version 1.1b - 4. 5. 2009
#
# Copyright (C) 2006 - 2010  Gregor Lingl
# email: glingl@aon.at
#
# This software is provided 'as-is', without any express or implied
# warranty.  In no event will the authors be held liable for any damages
# arising from the use of this software.
#
# Permission is granted to anyone to use this software for any purpose,
# including commercial applications, and to alter it and redistribute it
# freely, subject to the following restrictions:
#
# 1. The origin of this software must not be misrepresented; you must not
#    claim that you wrote the original software. If you use this software
#    in a product, an acknowledgment in the product documentation would be
#    appreciated but is not required.
# 2. Altered source versions must be plainly marked as such, and must not be
#    misrepresented as being the original software.
# 3. This notice may not be removed or altered from any source distribution.

"""
Imagine a robotic turtle starting at (0, 0) in the x-y plane.
After an `import turtle`, give it the command `turtle.forward(15)`, and it
moves (on-screen!) 15 pixels in the direction it is facing, drawing a line as
it moves. Give it the command `turtle.right(25)`, and it rotates in-place 25
degrees clockwise.

Turtle graphics is an implementation of the drawing tools introduced in Logo
in 1967. It was created as an educational tool, and its instant, visible
feedback makes it an effective way for learners to encounter programming
concepts. It is also a convenient way to produce simple graphical output
without bringing in external libraries.
"""

importuj tkinter jako TK
importuj types
importuj math
importuj time
importuj inspect
importuj sys

od os.path importuj isfile, split, join
od pathlib importuj Path
od contextlib importuj contextmanager
od copy importuj deepcopy
od tkinter importuj simpledialog

_tg_classes = ['ScrolledCanvas', 'TurtleScreen', 'Screen',
               'RawTurtle', 'Turtle', 'RawPen', 'Pen', 'Shape', 'Vec2D']
_tg_screen_functions = ['addshape', 'bgcolor', 'bgpic', 'bye',
        'clearscreen', 'colormode', 'delay', 'exitonclick', 'getcanvas',
        'getshapes', 'listen', 'mainloop', 'mode', 'no_animation', 'numinput',
        'onkey', 'onkeypress', 'onkeyrelease', 'onscreenclick', 'ontimer',
        'register_shape', 'resetscreen', 'screensize', 'save', 'setup',
        'setworldcoordinates', 'textinput', 'title', 'tracer', 'turtles',
        'update', 'window_height', 'window_width']
_tg_turtle_functions = ['back', 'backward', 'begin_fill', 'begin_poly', 'bk',
        'circle', 'clear', 'clearstamp', 'clearstamps', 'clone', 'color',
        'degrees', 'distance', 'dot', 'down', 'end_fill', 'end_poly', 'fd',
        'fillcolor', 'fill', 'filling', 'forward', 'get_poly', 'getpen',
        'getscreen', 'get_shapepoly', 'getturtle', 'goto', 'heading',
        'hideturtle', 'home', 'ht', 'isdown', 'isvisible', 'left', 'lt',
        'onclick', 'ondrag', 'onrelease', 'pd', 'pen', 'pencolor', 'pendown',
        'pensize', 'penup', 'poly', 'pos', 'position', 'pu', 'radians', 'right',
        'reset', 'resizemode', 'rt', 'seth', 'setheading', 'setpos',
        'setposition', 'setundobuffer', 'setx', 'sety', 'shape', 'shapesize',
        'shapetransform', 'shearfactor', 'showturtle', 'speed', 'st', 'stamp',
        'teleport', 'tilt', 'tiltangle', 'towards', 'turtlesize', 'undo',
        'undobufferentries', 'up', 'width',
        'write', 'xcor', 'ycor']
_tg_utilities = ['write_docstringdict', 'done']

__all__ = (_tg_classes + _tg_screen_functions + _tg_turtle_functions +
           _tg_utilities + ['Terminator'])

_alias_list = ['addshape', 'backward', 'bk', 'fd', 'ht', 'lt', 'pd', 'pos',
               'pu', 'rt', 'seth', 'setpos', 'setposition', 'st',
               'turtlesize', 'up', 'width']

_CFG = {"width" : 0.5,               # Screen
        "height" : 0.75,
        "canvwidth" : 400,
        "canvheight": 300,
        "leftright": Nic,
        "topbottom": Nic,
        "mode": "standard",          # TurtleScreen
        "colormode": 1.0,
        "delay": 10,
        "undobuffersize": 1000,      # RawTurtle
        "shape": "classic",
        "pencolor" : "black",
        "fillcolor" : "black",
        "resizemode" : "noresize",
        "visible" : Prawda,
        "language": "english",        # docstrings
        "exampleturtle": "turtle",
        "examplescreen": "screen",
        "title": "Python Turtle Graphics",
        "using_IDLE": Fałsz
       }

definiuj config_dict(filename):
    """Convert the content of a config file into a dict."""
    przy otwórz(filename, "r") jako f:
        cfglines = f.readlines()
    cfgdict = {}
    dla line wewnątrz cfglines:
        line = line.strip()
        jeśli nie line albo line.startswith("#"):
            kontynuuj
        spróbuj:
            key, value = line.split("=")
        wyjąwszy BłądWartości:
            wyświetl(f"Bad line in config-file {filename}:\n{line}")
            kontynuuj
        key = key.strip()
        value = value.strip()
        jeśli value wewnątrz ["True", "False", "None", "''", '""']:
            value = oblicz(value)
        inaczej:
            spróbuj:
                jeśli "." wewnątrz value:
                    value = liczba_zmiennoprzecinkowa(value)
                inaczej:
                    value = liczba_całkowita(value)
            wyjąwszy BłądWartości:
                pomiń # value need not be converted
        cfgdict[key] = value
    zwróć cfgdict

definiuj readconfig(cfgdict):
    """Read config files and update the configuration dict accordingly.

    If there is a turtle.cfg file in the current working directory,
    read it. If it contains an importconfig value, say 'myway',
    use the filename turtle_myway.cfg, otherwise turtle.cfg, and
    read that file from the directory where turtle.py is located.

    The configuration dict is updated first from the config file in
    the turtle.py directory, then from the one in the current working
    directory. If no config file is found, the default configuration
    is used.
    """
    default_cfg = "turtle.cfg"
    cfgdict1 = {}
    cfgdict2 = {}
    jeśli isfile(default_cfg):
        cfgdict1 = config_dict(default_cfg)
    jeśli "importconfig" wewnątrz cfgdict1:
        default_cfg = "turtle_%s.cfg" % cfgdict1["importconfig"]
    spróbuj:
        head, tail = split(__file__)
        cfg_file2 = join(head, default_cfg)
    wyjąwszy Wyjątek:
        cfg_file2 = ""
    jeśli isfile(cfg_file2):
        cfgdict2 = config_dict(cfg_file2)
    _CFG.update(cfgdict2)
    _CFG.update(cfgdict1)

spróbuj:
    readconfig(_CFG)
wyjąwszy Wyjątek:
    wyświetl ("No configfile read, reason unknown")


klasa Vec2D(krotka):
    """A two-dimensional vector class, used as a helper class for
    implementing turtle graphics. May be useful for turtle graphics
    programs too. Derived from tuple, so a vector is a tuple!

    Provides (for a, b vectors, k number):
       a + b: vector addition
       a - b: vector subtraction
       a * b: inner product
       k * a and a * k: multiplication with scalar
       abs(a): absolute value of a
       a.rotate(angle): rotation
    """

    definiuj __new__(cls, x, y):
        zwróć krotka.__new__(cls, (x, y))

    definiuj __add__(self, other):
        zwróć Vec2D(self[0]+other[0], self[1]+other[1])

    definiuj __mul__(self, other):
        jeśli jest_instancją(other, Vec2D):
            zwróć self[0]*other[0]+self[1]*other[1]
        zwróć Vec2D(self[0]*other, self[1]*other)

    definiuj __rmul__(self, other):
        jeśli jest_instancją(other, liczba_całkowita) albo jest_instancją(other, liczba_zmiennoprzecinkowa):
            zwróć Vec2D(self[0]*other, self[1]*other)
        zwróć Niezaimplementowane

    definiuj __sub__(self, other):
        zwróć Vec2D(self[0]-other[0], self[1]-other[1])

    definiuj __neg__(self):
        zwróć Vec2D(-self[0], -self[1])

    definiuj __abs__(self):
        zwróć math.hypot(*self)

    definiuj rotate(self, angle):
        """Rotate self counterclockwise by angle."""
        perp = Vec2D(-self[1], self[0])
        angle = math.radians(angle)
        c, s = math.cos(angle), math.sin(angle)
        zwróć Vec2D(self[0]*c+perp[0]*s, self[1]*c+perp[1]*s)

    definiuj __getnewargs__(self):
        zwróć (self[0], self[1])

    definiuj __repr__(self):
        zwróć "(%.2f,%.2f)" % self


##############################################################################
### From here up to line    : Tkinter - Interface for turtle.py            ###
### May be replaced by an interface to some different graphics toolkit     ###
##############################################################################

## Helper functions for Scrolled Canvas, to forward Canvas-methods
## to ScrolledCanvas class

definiuj __methodDict(cls, _dict):
    """Helper function for Scrolled Canvas."""
    baseList = lista(cls.__bases__)
    baseList.reverse()
    dla _super wewnątrz baseList:
        __methodDict(_super, _dict)
    dla key, value wewnątrz cls.__dict__.items():
        jeśli rodzaj(value) == types.FunctionType:
            _dict[key] = value

definiuj __methods(cls):
    """Helper function for Scrolled Canvas."""
    _dict = {}
    __methodDict(cls, _dict)
    zwróć _dict.keys()

__stringBody = (
    'def %(method)s(self, *args, **kw): return ' +
    'self.%(attribute)s.%(method)s(*args, **kw)')

definiuj __forwardmethods(fromClass, toClass, toPart, exclude = ()):
    ### MANY CHANGES ###
    _dict_1 = {}
    __methodDict(toClass, _dict_1)
    _dict = {}
    mfc = __methods(fromClass)
    dla ex wewnątrz _dict_1.keys():
        jeśli ex[:1] == '_' albo ex[-1:] == '_' albo ex wewnątrz exclude albo ex wewnątrz mfc:
            pomiń
        inaczej:
            _dict[ex] = _dict_1[ex]

    dla method, func wewnątrz _dict.items():
        d = {'method': method, 'func': func}
        jeśli jest_instancją(toPart, tekst):
            execString = \
                __stringBody % {'method' : method, 'attribute' : toPart}
        wykonaj(execString, d)
        ustaw_atrybut(fromClass, method, d[method])   ### NEWU!


klasa ScrolledCanvas(TK.Frame):
    """Modeled after the scrolled canvas class from Grayson's Tkinter book.

    Used as the default canvas, which pops up automatically when
    using turtle graphics functions or the Turtle class.
    """

    definiuj __init__(self, master, width=500, height=350,
                                          canvwidth=600, canvheight=500):
        TK.Frame.__init__(self, master, width=width, height=height)
        self._rootwindow = self.winfo_toplevel()
        self.width, self.height = width, height
        self.canvwidth, self.canvheight = canvwidth, canvheight
        self.bg = "white"
        self._canvas = TK.Canvas(master, width=width, height=height,
                                 bg=self.bg, relief=TK.SUNKEN, borderwidth=2)
        self.hscroll = TK.Scrollbar(master, command=self._canvas.xview,
                                    orient=TK.HORIZONTAL)
        self.vscroll = TK.Scrollbar(master, command=self._canvas.yview)
        self._canvas.configure(xscrollcommand=self.hscroll.set,
                               yscrollcommand=self.vscroll.set)
        self.rowconfigure(0, weight=1, minsize=0)
        self.columnconfigure(0, weight=1, minsize=0)
        self._canvas.grid(padx=1, in_ = self, pady=1, row=0,
                column=0, rowspan=1, columnspan=1, sticky='news')
        self.vscroll.grid(padx=1, in_ = self, pady=1, row=0,
                column=1, rowspan=1, columnspan=1, sticky='news')
        self.hscroll.grid(padx=1, in_ = self, pady=1, row=1,
                column=0, rowspan=1, columnspan=1, sticky='news')
        self.reset()
        self._rootwindow.bind('<Configure>', self.onResize)

    definiuj reset(self, canvwidth=Nic, canvheight=Nic, bg = Nic):
        """Adjust canvas size, background color and scrollbars."""
        jeśli canvwidth:
            self.canvwidth = canvwidth
        jeśli canvheight:
            self.canvheight = canvheight
        jeśli bg:
            self.bg = bg
        self._canvas.config(bg=bg,
                        scrollregion=(-self.canvwidth//2, -self.canvheight//2,
                                       self.canvwidth//2, self.canvheight//2))
        self._canvas.xview_moveto(0.5*(self.canvwidth - self.width + 30) /
                                                               self.canvwidth)
        self._canvas.yview_moveto(0.5*(self.canvheight- self.height + 30) /
                                                              self.canvheight)
        self.adjustScrolls()


    definiuj adjustScrolls(self):
        """Adjust scrollbars according to window and canvas size."""
        cwidth = self._canvas.winfo_width()
        cheight = self._canvas.winfo_height()
        self._canvas.xview_moveto(0.5*(self.canvwidth-cwidth)/self.canvwidth)
        self._canvas.yview_moveto(0.5*(self.canvheight-cheight)/self.canvheight)
        jeśli cwidth < self.canvwidth albo cheight < self.canvheight:
            self.hscroll.grid(padx=1, in_ = self, pady=1, row=1,
                              column=0, rowspan=1, columnspan=1, sticky='news')
            self.vscroll.grid(padx=1, in_ = self, pady=1, row=0,
                              column=1, rowspan=1, columnspan=1, sticky='news')
        inaczej:
            self.hscroll.grid_forget()
            self.vscroll.grid_forget()

    definiuj onResize(self, event):
        """self-explanatory"""
        self.adjustScrolls()

    definiuj bbox(self, *args):
        """Forward to the canvas method of the same name."""
        zwróć self._canvas.bbox(*args)

    definiuj cget(self, *args, **kwargs):
        """Forward to the canvas method of the same name."""
        zwróć self._canvas.cget(*args, **kwargs)

    definiuj config(self, *args, **kwargs):
        """Forward to the canvas method of the same name."""
        self._canvas.config(*args, **kwargs)

    definiuj bind(self, *args, **kwargs):
        """Forward to the canvas method of the same name."""
        self._canvas.bind(*args, **kwargs)

    definiuj unbind(self, *args, **kwargs):
        """Forward to the canvas method of the same name."""
        self._canvas.unbind(*args, **kwargs)

    definiuj focus_force(self):
        """Forward to the canvas method of the same name."""
        self._canvas.focus_force()

__forwardmethods(ScrolledCanvas, TK.Canvas, '_canvas')


klasa _Root(TK.Tk):
    """Root class for Screen based on Tkinter."""

    definiuj __init__(self):
        TK.Tk.__init__(self)

    definiuj setupcanvas(self, width, height, cwidth, cheight):
        self._canvas = ScrolledCanvas(self, width, height, cwidth, cheight)
        self._canvas.pack(expand=1, fill="both")

    definiuj _getcanvas(self):
        zwróć self._canvas

    definiuj set_geometry(self, width, height, startx, starty):
        self.geometry("%dx%d%+d%+d" % (width, height, startx, starty))

    definiuj ondestroy(self, destroy):
        self.wm_protocol("WM_DELETE_WINDOW", destroy)

    definiuj win_width(self):
        zwróć self.winfo_screenwidth()

    definiuj win_height(self):
        zwróć self.winfo_screenheight()

Canvas = TK.Canvas


klasa TurtleScreenBase:
    """Provide the basic graphics functionality.
    Interface between Tkinter and turtle.py.

    To port turtle.py to a different graphics toolkit,
    a corresponding TurtleScreenBase class must be implemented.
    """

    definiuj _blankimage(self):
        """Return a blank image object."""
        img = TK.PhotoImage(width=1, height=1, master=self.cv)
        img.blank()
        zwróć img

    definiuj _image(self, filename):
        """Return an image object containing the
        imagedata from an image file named filename.
        """
        zwróć TK.PhotoImage(file=filename, master=self.cv)

    definiuj __init__(self, cv):
        self.cv = cv
        jeśli jest_instancją(cv, ScrolledCanvas):
            w = self.cv.canvwidth
            h = self.cv.canvheight
        inaczej:  # expected: ordinary TK.Canvas
            w = liczba_całkowita(self.cv.cget("width"))
            h = liczba_całkowita(self.cv.cget("height"))
            self.cv.config(scrollregion = (-w//2, -h//2, w//2, h//2 ))
        self.canvwidth = w
        self.canvheight = h
        self.xscale = self.yscale = 1.0
        self._updating = Fałsz

    definiuj _createpoly(self):
        """Create an invisible polygon item on canvas self.cv."""
        zwróć self.cv.create_polygon((0, 0, 0, 0, 0, 0), fill="", outline="")

    definiuj _drawpoly(self, polyitem, coordlist, fill=Nic,
                  outline=Nic, width=Nic, top=Fałsz):
        """Configure polygon item polyitem according to the given arguments.

        Arguments:
            coordlist -- a sequence of coordinates
            fill -- the fill color
            outline -- the outline color
            width -- the outline width
            top -- a boolean value, which specifies if polyitem will be
                put on top of the canvas' display list so it will not
                be covered by other items
        """
        cl = []
        dla x, y wewnątrz coordlist:
            cl.append(x * self.xscale)
            cl.append(-y * self.yscale)
        self.cv.coords(polyitem, *cl)
        jeśli fill jest nie Nic:
            self.cv.itemconfigure(polyitem, fill=fill)
        jeśli outline jest nie Nic:
            self.cv.itemconfigure(polyitem, outline=outline)
        jeśli width jest nie Nic:
            self.cv.itemconfigure(polyitem, width=width)
        jeśli top:
            self.cv.tag_raise(polyitem)

    definiuj _createline(self):
        """Create an invisible line item on canvas self.cv."""
        zwróć self.cv.create_line(0, 0, 0, 0, fill="", width=2,
                                   capstyle = TK.ROUND)

    definiuj _drawline(self, lineitem, coordlist=Nic,
                  fill=Nic, width=Nic, top=Fałsz):
        """Configure line item lineitem according to the given arguments.

        Arguments:
            coordlist -- a sequence of coordinates
            fill -- the drawing color
            width -- the width of the drawn line
            top -- a boolean value, which specifies if lineitem will be
                put on top of the canvas' display list so it will not
                be covered by other items
        """
        jeśli coordlist jest nie Nic:
            cl = []
            dla x, y wewnątrz coordlist:
                cl.append(x * self.xscale)
                cl.append(-y * self.yscale)
            self.cv.coords(lineitem, *cl)
        jeśli fill jest nie Nic:
            self.cv.itemconfigure(lineitem, fill=fill)
        jeśli width jest nie Nic:
            self.cv.itemconfigure(lineitem, width=width)
        jeśli top:
            self.cv.tag_raise(lineitem)

    definiuj _delete(self, item):
        """Delete graphics item from canvas.

        If item is "all", delete all graphics items.
        """
        self.cv.delete(item)

    definiuj _update(self):
        """Redraw graphics items on canvas."""
        jeśli self._updating:
            # Reentrant call (e.g. a drag handler moving the turtle,
            # gh-50966): flush drawing without reprocessing input.
            self.cv.update_idletasks()
            zwróć
        self._updating = Prawda
        spróbuj:
            self.cv.update()
        w_końcu:
            self._updating = Fałsz

    definiuj _delay(self, delay):
        """Delay subsequent canvas actions for delay ms."""
        self.cv.after(delay)

    definiuj _iscolorstring(self, color):
        """Check if the string color is a legal Tkinter color string."""
        spróbuj:
            self.cv.winfo_rgb(color)
            ok = Prawda
        wyjąwszy TK.TclError:
            ok = Fałsz
        zwróć ok

    definiuj _bgcolor(self, color=Nic):
        """Set canvas' backgroundcolor if color is not None,
        else return backgroundcolor."""
        jeśli color jest nie Nic:
            self.cv.config(bg = color)
            self._update()
        inaczej:
            zwróć self.cv.cget("bg")

    definiuj _write(self, pos, txt, align, font, pencolor):
        """Write txt at pos on the canvas with specified font and color.

        Return text item and x-coord of right bottom corner of text's
        bounding box.
        """
        x, y = pos
        x = x * self.xscale
        y = y * self.yscale
        anchor = {"left":"sw", "center":"s", "right":"se" }
        item = self.cv.create_text(x-1, -y, text = txt, anchor = anchor[align],
                                        fill = pencolor, font = font)
        x0, y0, x1, y1 = self.cv.bbox(item)
        zwróć item, x1-1

    definiuj _onclick(self, item, fun, num=1, add=Nic):
        """Bind fun to mouse-click event on turtle.
        fun must be a function with two arguments, the coordinates
        of the clicked point on the canvas.
        num, the number of the mouse-button defaults to 1
        """
        jeśli fun jest Nic:
            self.cv.tag_unbind(item, f"<Button-{num}>")
        inaczej:
            definiuj eventfun(event):
                x, y = (self.cv.canvasx(event.x)/self.xscale,
                        -self.cv.canvasy(event.y)/self.yscale)
                fun(x, y)
            self.cv.tag_bind(item, f"<Button-{num}>", eventfun, add)

    definiuj _onrelease(self, item, fun, num=1, add=Nic):
        """Bind fun to mouse-button-release event on turtle.
        fun must be a function with two arguments, the coordinates
        of the point on the canvas where mouse button is released.
        num, the number of the mouse-button defaults to 1
        """
        jeśli fun jest Nic:
            self.cv.tag_unbind(item, f"<Button{num}-ButtonRelease>")
        inaczej:
            definiuj eventfun(event):
                x, y = (self.cv.canvasx(event.x)/self.xscale,
                        -self.cv.canvasy(event.y)/self.yscale)
                fun(x, y)
            self.cv.tag_bind(item, f"<Button{num}-ButtonRelease>",
                             eventfun, add)

    definiuj _ondrag(self, item, fun, num=1, add=Nic):
        """Bind fun to mouse-move-event (with pressed mouse button) on turtle.
        fun must be a function with two arguments, the coordinates of the
        actual mouse position on the canvas.
        num, the number of the mouse-button defaults to 1

        Every sequence of mouse-move-events on a turtle is preceded by a
        mouse-click event on that turtle.
        """
        jeśli fun jest Nic:
            self.cv.tag_unbind(item, f"<Button{num}-Motion>")
        inaczej:
            definiuj eventfun(event):
                spróbuj:
                    x, y = (self.cv.canvasx(event.x)/self.xscale,
                           -self.cv.canvasy(event.y)/self.yscale)
                    fun(x, y)
                wyjąwszy Wyjątek:
                    pomiń
            self.cv.tag_bind(item, f"<Button{num}-Motion>", eventfun, add)

    definiuj _onscreenclick(self, fun, num=1, add=Nic):
        """Bind fun to mouse-click event on canvas.
        fun must be a function with two arguments, the coordinates
        of the clicked point on the canvas.
        num, the number of the mouse-button defaults to 1

        If a turtle is clicked, first _onclick-event will be performed,
        then _onscreenclick-event.
        """
        jeśli fun jest Nic:
            self.cv.unbind(f"<Button-{num}>")
        inaczej:
            definiuj eventfun(event):
                x, y = (self.cv.canvasx(event.x)/self.xscale,
                        -self.cv.canvasy(event.y)/self.yscale)
                fun(x, y)
            self.cv.bind(f"<Button-{num}>", eventfun, add)

    definiuj _onkeyrelease(self, fun, key):
        """Bind fun to key-release event of key.

        Canvas must have focus. See the listen() method.
        """
        jeśli fun jest Nic:
            self.cv.unbind(f"<KeyRelease-{key}>", Nic)
        inaczej:
            definiuj eventfun(event):
                fun()
            self.cv.bind(f"<KeyRelease-{key}>", eventfun)

    definiuj _onkeypress(self, fun, key=Nic):
        """If key is given, bind fun to key-press event of key.
        Otherwise bind fun to any key-press.
        Canvas must have focus. See method listen.
        """
        jeśli fun jest Nic:
            jeśli key jest Nic:
                self.cv.unbind("<KeyPress>", Nic)
            inaczej:
                self.cv.unbind(f"<KeyPress-{key}>", Nic)
        inaczej:
            definiuj eventfun(event):
                fun()
            jeśli key jest Nic:
                self.cv.bind("<KeyPress>", eventfun)
            inaczej:
                self.cv.bind(f"<KeyPress-{key}>", eventfun)

    definiuj _listen(self):
        """Set focus on canvas (in order to collect key-events)."""
        self.cv.focus_force()

    definiuj _ontimer(self, fun, t):
        """Install a timer, which calls fun after t milliseconds."""
        jeśli t == 0:
            self.cv.after_idle(fun)
        inaczej:
            self.cv.after(t, fun)

    definiuj _createimage(self, image):
        """Create and return image item on canvas."""
        zwróć self.cv.create_image(0, 0, image=image)

    definiuj _drawimage(self, item, pos, image):
        """Configure the canvas item to show image at position pos."""
        x, y = pos
        self.cv.coords(item, (x * self.xscale, -y * self.yscale))
        self.cv.itemconfig(item, image=image)

    definiuj _setbgpic(self, item, image):
        """Configure image item as to draw image object
        at center of canvas. Set item to the first item
        in the displaylist, so it will be drawn below
        any other item."""
        self.cv.itemconfig(item, image=image)
        self.cv.tag_lower(item)

    definiuj _type(self, item):
        """Return 'line' or 'polygon' or 'image' depending on type of item."""
        zwróć self.cv.type(item)

    definiuj _pointlist(self, item):
        """Return list of coordinate pairs of points of item.

        For example:
            >>> getscreen()._pointlist(getturtle().turtle._item)
            [(0.0, 9.9999999999999982), (0.0, -9.9999999999999982),
            (9.9999999999999982, 0.0)]
        """
        cl = self.cv.coords(item)
        pl = [(cl[i], -cl[i+1]) dla i wewnątrz zakres(0, długość(cl), 2)]
        zwróć  pl

    definiuj _setscrollregion(self, srx1, sry1, srx2, sry2):
        self.cv.config(scrollregion=(srx1, sry1, srx2, sry2))

    definiuj _rescale(self, xscalefactor, yscalefactor):
        items = self.cv.find_all()
        dla item wewnątrz items:
            coordinates = lista(self.cv.coords(item))
            newcoordlist = []
            dopóki coordinates:
                x, y = coordinates[:2]
                newcoordlist.append(x * xscalefactor)
                newcoordlist.append(y * yscalefactor)
                coordinates = coordinates[2:]
            self.cv.coords(item, *newcoordlist)

    definiuj _resize(self, canvwidth=Nic, canvheight=Nic, bg=Nic):
        """Resize the canvas the turtles are drawing on.

        Does not alter the drawing window.
        """
        # needs amendment
        jeśli nie jest_instancją(self.cv, ScrolledCanvas):
            zwróć self.canvwidth, self.canvheight
        jeśli canvwidth jest canvheight jest bg jest Nic:
            zwróć self.cv.canvwidth, self.cv.canvheight
        jeśli canvwidth jest nie Nic:
            self.canvwidth = canvwidth
        jeśli canvheight jest nie Nic:
            self.canvheight = canvheight
        self.cv.reset(canvwidth, canvheight, bg)

    definiuj _window_size(self):
        """Return the width and height of the turtle window."""
        width = self.cv.winfo_width()
        jeśli width <= 1:  # the window isn't managed by a geometry manager
            width = self.cv['width']
        height = self.cv.winfo_height()
        jeśli height <= 1: # the window isn't managed by a geometry manager
            height = self.cv['height']
        zwróć width, height

    definiuj mainloop(self):
        """Start the event loop by calling Tkinter's mainloop method.

        Must be the last statement in a turtle graphics program. Must not
        be used if a script is run from within IDLE in -n mode (no
        subprocess).
        """
        self.cv.tk.mainloop()

    definiuj textinput(self, title, prompt):
        """Pop up a dialog window for input of a string.

        title is the title of the dialog window and prompt is a text
        describing what information to input. Return the string entered.
        If the dialog is canceled, return None.

        Arguments:
            title -- a string
            prompt -- a string

        Example (for a TurtleScreen instance named screen):
            >>> screen.textinput("NIM", "Name of first player:")
        """
        zwróć simpledialog.askstring(title, prompt, parent=self.cv)

    definiuj numinput(self, title, prompt, default=Nic, minval=Nic, maxval=Nic):
        """Pop up a dialog window for input of a number.

        title is the title of the dialog window and prompt is a text
        describing what numerical information to input. default is the
        default value, minval and maxval are the minimum and maximum
        values for input. If these are given and the number entered is not
        between minval and maxval, a hint is issued and the dialog remains
        open for correction. Return the number entered. If the dialog is
        canceled, return None.

        Arguments:
            title -- a string
            prompt -- a string
            default -- a number or None
            minval -- a number or None
            maxval -- a number or None

        Example (for a TurtleScreen instance named screen):
            >>> screen.numinput("Poker", "Your stakes:", 1000,
            ...                 minval=10, maxval=10000)
        """
        zwróć simpledialog.askfloat(title, prompt, initialvalue=default,
                                     minvalue=minval, maxvalue=maxval,
                                     parent=self.cv)


##############################################################################
###                  End of Tkinter - interface                            ###
##############################################################################


klasa Terminator(Wyjątek):
    """Raised by turtle commands after the turtle screen has been closed.

    This stops the execution of a turtle graphics script. It is mainly
    used by the turtledemo viewer.
    """


klasa TurtleGraphicsError(Wyjątek):
    """Raised for invalid arguments or operations."""


klasa Shape:
    """Data structure modeling shapes.

    type_ is one of the strings "polygon", "image" or "compound". What
    data must be depends on type_: for "polygon" a tuple of pairs of
    coordinates, for "image" an image (only used internally), and for
    "compound" None, as a compound shape is built up using the
    addcomponent method.
    """

    definiuj __init__(self, type_, data=Nic):
        self._type = type_
        jeśli type_ == "polygon":
            jeśli jest_instancją(data, lista):
                data = krotka(data)
        albo_jeśli type_ == "image":
            zapewnij(jest_instancją(data, TK.PhotoImage))
        albo_jeśli type_ == "compound":
            data = []
        inaczej:
            podnieś TurtleGraphicsError(f"Nie ma typu kształtu {type_!r}")
        self._data = data

    definiuj addcomponent(self, poly, fill, outline=Nic):
        """Add a component to a shape of type "compound".

        poly is a polygon, a tuple of pairs of numbers. fill is the color
        the polygon is filled with and outline is the color of its
        outline. If outline is not given, fill is used for it as well.

        Arguments:
            poly -- a tuple of pairs of numbers
            fill -- a color
            outline -- a color or None

        Example:
            >>> poly = ((0,0), (10,-5), (0,10), (-10,-5))
            >>> s = Shape("compound")
            >>> s.addcomponent(poly, "red", "blue")
            >>> # ... add more components and then use register_shape()
        """
        jeśli self._type != "compound":
            podnieś TurtleGraphicsError(f"Nie można dodać komponentu do kształtu {self._type!r}")

        jeśli outline jest Nic:
            outline = fill
        self._data.append([poly, fill, outline])


klasa Tbuffer:
    """Ring buffer used as undo buffer for RawTurtle objects."""

    definiuj __init__(self, bufsize=10):
        self.bufsize = bufsize
        self.buffer = [[Nic]] * bufsize
        self.ptr = -1
        self.cumulate = Fałsz

    definiuj reset(self, bufsize=Nic):
        jeśli bufsize jest Nic:
            dla i wewnątrz zakres(self.bufsize):
                self.buffer[i] = [Nic]
        inaczej:
            self.bufsize = bufsize
            self.buffer = [[Nic]] * bufsize
        self.ptr = -1

    definiuj push(self, item):
        jeśli self.bufsize > 0:
            jeśli nie self.cumulate:
                self.ptr = (self.ptr + 1) % self.bufsize
                self.buffer[self.ptr] = item
            inaczej:
                self.buffer[self.ptr].append(item)

    definiuj pop(self):
        jeśli self.bufsize > 0:
            item = self.buffer[self.ptr]
            jeśli item jest Nic:
                zwróć Nic
            inaczej:
                self.buffer[self.ptr] = [Nic]
                self.ptr = (self.ptr - 1) % self.bufsize
                zwróć (item)

    definiuj remove(self, item):
        jeśli item nie wewnątrz self.buffer:
            zwróć
        index = self.buffer.index(item)
        self.buffer.remove(item)
        jeśli index <= self.ptr:
            self.ptr = (self.ptr - 1) % self.bufsize
        self.buffer.insert((self.ptr+1) % self.bufsize, [Nic])

    definiuj nr_of_items(self):
        zwróć self.bufsize - self.buffer.count([Nic])

    definiuj __repr__(self):
        zwróć tekst(self.buffer) + " " + tekst(self.ptr)


klasa TurtleScreen(TurtleScreenBase):
    """Provides the screen-oriented methods, such as bgcolor().

    Only relies upon the methods of TurtleScreenBase and not upon
    components of the underlying graphics toolkit, which is Tkinter
    in this case.
    """

    _RUNNING = Prawda

    definiuj __init__(self, cv, mode=_CFG["mode"],
                 colormode=_CFG["colormode"], delay=_CFG["delay"]):
        TurtleScreenBase.__init__(self, cv)

        self._shapes = {
                   "arrow" : Shape("polygon", ((-10,0), (10,0), (0,10))),
                  "turtle" : Shape("polygon", ((0,16), (-2,14), (-1,10), (-4,7),
                              (-7,9), (-9,8), (-6,5), (-7,1), (-5,-3), (-8,-6),
                              (-6,-8), (-4,-5), (0,-7), (4,-5), (6,-8), (8,-6),
                              (5,-3), (7,1), (6,5), (9,8), (7,9), (4,7), (1,10),
                              (2,14))),
                  "circle" : Shape("polygon", ((10,0), (9.51,3.09), (8.09,5.88),
                              (5.88,8.09), (3.09,9.51), (0,10), (-3.09,9.51),
                              (-5.88,8.09), (-8.09,5.88), (-9.51,3.09), (-10,0),
                              (-9.51,-3.09), (-8.09,-5.88), (-5.88,-8.09),
                              (-3.09,-9.51), (-0.00,-10.00), (3.09,-9.51),
                              (5.88,-8.09), (8.09,-5.88), (9.51,-3.09))),
                  "square" : Shape("polygon", ((10,-10), (10,10), (-10,10),
                              (-10,-10))),
                "triangle" : Shape("polygon", ((10,-5.77), (0,11.55),
                              (-10,-5.77))),
                  "classic": Shape("polygon", ((0,0),(-5,-9),(0,-7),(5,-9))),
                   "blank" : Shape("image", self._blankimage())
                  }

        self._bgpics = {"nopic" : ""}

        self._mode = mode
        self._delayvalue = delay
        self._colormode = _CFG["colormode"]
        self._keys = []
        self.clear()
        jeśli sys.platform == 'darwin':
            # Force Turtle window to the front on OS X. This is needed because
            # the Turtle window will show behind the Terminal window when you
            # start the demo from the command line.
            rootwindow = cv.winfo_toplevel()
            rootwindow.wm_attributes(topmost=Prawda)
            rootwindow.wm_attributes(topmost=Fałsz)

        # A new screen means that turtle graphics is running again.
        TurtleScreen._RUNNING = Prawda

    definiuj clear(self):
        """Delete all drawings and all turtles from the TurtleScreen.

        Aliases: clear | clearscreen

        Reset the now empty TurtleScreen to its initial state: white
        background, no background image, no event bindings and tracing on.
        As a function, this method is only available under the name
        clearscreen. The function clear is derived from the Turtle method
        clear.
        """
        self._delayvalue = _CFG["delay"]
        self._colormode = _CFG["colormode"]
        self._delete("all")
        self._bgpic = self._createimage("")
        self._bgpicname = "nopic"
        self._tracing = 1
        self._updatecounter = 0
        self._turtles = []
        self.bgcolor("white")
        dla btn wewnątrz 1, 2, 3:
            self.onclick(Nic, btn)
        self.onkeypress(Nic)
        dla key wewnątrz self._keys[:]:
            self.onkey(Nic, key)
            self.onkeypress(Nic, key)
        Turtle._pen = Nic

    definiuj mode(self, mode=Nic):
        """Set the turtle mode and perform a reset.

        mode is one of the strings "standard", "logo" or "world". If mode
        is not given, return the current mode.

        Mode "standard" is compatible with the old turtle module. Mode
        "logo" is compatible with most Logo turtle graphics. Mode "world"
        uses user-defined world coordinates, see setworldcoordinates(). In
        this mode, angles appear distorted if the x and y units are not of
        equal length.

             Mode      Initial turtle heading     positive angles
         ------------|-------------------------|-------------------
          "standard"    to the right (east)       counterclockwise
            "logo"        upward    (north)         clockwise

        Argument:
            mode -- a string or None

        Example (for a TurtleScreen instance named screen):
            >>> screen.mode("logo")  # resets turtle heading to north
            >>> screen.mode()
            'logo'
        """
        jeśli mode jest Nic:
            zwróć self._mode
        mode = mode.lower()
        jeśli mode nie wewnątrz ["standard", "logo", "world"]:
            podnieś TurtleGraphicsError("Brak trybu grafiki żółwia %s" % mode)
        self._mode = mode
        jeśli mode wewnątrz ["standard", "logo"]:
            self._setscrollregion(-self.canvwidth//2, -self.canvheight//2,
                                       self.canvwidth//2, self.canvheight//2)
            self.xscale = self.yscale = 1.0
        self.reset()

    definiuj setworldcoordinates(self, llx, lly, urx, ury):
        """Set up a user-defined coordinate system.

        llx and lly are the x and y coordinates of the lower left corner of
        the canvas. urx and ury are the x and y coordinates of the upper
        right corner. Switch to mode "world" if necessary, which performs a
        reset. If mode "world" is already active, all drawings are redrawn
        according to the new coordinates. In user-defined coordinate
        systems, angles may appear distorted, see mode().

        Arguments:
            llx -- a number
            lly -- a number
            urx -- a number
            ury -- a number

        Example (for a TurtleScreen instance named screen):
            >>> screen.reset()
            >>> screen.setworldcoordinates(-50,-7.5,50,7.5)
            >>> for _ in range(72):
            ...     left(10)
            ...
            >>> for _ in range(8):
            ...     left(45); fd(2)   # a regular octagon
        """
        jeśli self.mode() != "world":
            self.mode("world")
        xspan = liczba_zmiennoprzecinkowa(urx - llx)
        yspan = liczba_zmiennoprzecinkowa(ury - lly)
        wx, wy = self._window_size()
        self.screensize(wx-20, wy-20)
        oldxscale, oldyscale = self.xscale, self.yscale
        self.xscale = self.canvwidth / xspan
        self.yscale = self.canvheight / yspan
        srx1 = llx * self.xscale
        sry1 = -ury * self.yscale
        srx2 = self.canvwidth + srx1
        sry2 = self.canvheight + sry1
        self._setscrollregion(srx1, sry1, srx2, sry2)
        self._rescale(self.xscale/oldxscale, self.yscale/oldyscale)
        self.update()

    definiuj register_shape(self, name, shape=Nic):
        """Add a turtle shape to the TurtleScreen's shape list.

        Aliases: register_shape | addshape

        It can be called in four different ways:

        (1) name is the name of an image file (PNG, GIF, PGM, and PPM) and
            shape is None. Install the corresponding image shape.
        (2) name is an arbitrary string and shape is the name of an image
            file (PNG, GIF, PGM, and PPM). Install the corresponding image
            shape.
        (3) name is an arbitrary string and shape is a tuple of pairs of
            coordinates. Install the corresponding polygon shape.
        (4) name is an arbitrary string and shape is a (compound) Shape
            object. Install the corresponding compound shape.

        Image shapes do not rotate when turning the turtle, so they do not
        display the heading of the turtle. To use a registered shape, call
        shape() with its name.

        Arguments:
            name -- a string
            shape -- a string, a tuple of pairs of numbers, a Shape object
                     or None

        Example (for a TurtleScreen instance named screen):
            >>> screen.register_shape("turtle.gif")
            >>> screen.register_shape("turtle", "turtle.gif")
            >>> screen.register_shape("triangle", ((5,-3), (0,5), (-5,-3)))
        """
        jeśli shape jest Nic:
            shape = Shape("image", self._image(name))
        albo_jeśli jest_instancją(shape, tekst):
            shape = Shape("image", self._image(shape))
        albo_jeśli jest_instancją(shape, krotka):
            shape = Shape("polygon", shape)
        ## else shape assumed to be Shape-instance
        self._shapes[name] = shape

    definiuj _colorstr(self, color):
        """Return the color string corresponding to color.

        color may be a string or a tuple of three numbers, each between 0 and
        the current colormode.

        If color doesn't represent a color, an error is raised.
        """
        jeśli długość(color) == 1:
            color = color[0]
        jeśli jest_instancją(color, tekst):
            jeśli self._iscolorstring(color) albo color == "":
                zwróć color
            inaczej:
                podnieś TurtleGraphicsError("nieprawidłowy napis koloru: %s" % tekst(color))
        spróbuj:
            r, g, b = color
        wyjąwszy (BłądTypu, BłądWartości):
            podnieś TurtleGraphicsError("nieprawidłowe argumenty koloru: %s" % tekst(color))
        jeśli self._colormode == 1.0:
            r, g, b = [zaokrąglij(255.0*x) dla x wewnątrz (r, g, b)]
        jeśli nie ((0 <= r <= 255) oraz (0 <= g <= 255) oraz (0 <= b <= 255)):
            podnieś TurtleGraphicsError("nieprawidłowa sekwencja koloru: %s" % tekst(color))
        zwróć "#%02x%02x%02x" % (r, g, b)

    definiuj _color(self, cstr):
        jeśli nie cstr.startswith("#"):
            zwróć cstr
        jeśli długość(cstr) == 7:
            cl = [liczba_całkowita(cstr[i:i+2], 16) dla i wewnątrz (1, 3, 5)]
        albo_jeśli długość(cstr) == 4:
            cl = [16*liczba_całkowita(cstr[h], 16) dla h wewnątrz cstr[1:]]
        inaczej:
            podnieś TurtleGraphicsError("nieprawidłowy napis koloru: %s" % cstr)
        zwróć krotka(c * self._colormode/255 dla c wewnątrz cl)

    definiuj colormode(self, cmode=Nic):
        """Return the colormode or set it to 1.0 or 255.

        After setting it, the r, g and b values of color triples have to
        be between 0 and cmode.

        Argument:
            cmode -- a number or None

        Example (for a TurtleScreen instance named screen):
            >>> screen.colormode(1)
            >>> turtle.pencolor(240, 160, 80)
            Traceback (most recent call last):
                 ...
            turtle.TurtleGraphicsError: bad color sequence: (240, 160, 80)
            >>> screen.colormode()
            1.0
            >>> screen.colormode(255)
            >>> screen.colormode()
            255
            >>> turtle.pencolor(240,160,80)
        """
        jeśli cmode jest Nic:
            zwróć self._colormode
        jeśli cmode == 1.0:
            self._colormode = liczba_zmiennoprzecinkowa(cmode)
        albo_jeśli cmode == 255:
            self._colormode = liczba_całkowita(cmode)

    definiuj reset(self):
        """Reset all turtles on the screen to their initial state.

        Aliases: reset | resetscreen

        As a function, this method is only available under the name
        resetscreen. The function reset is derived from the Turtle method
        reset().
        """
        dla turtle wewnątrz self._turtles:
            turtle._setmode(self._mode)
            turtle.reset()

    definiuj turtles(self):
        """Return the list of turtles on the screen.

        Example (for a TurtleScreen instance named screen):
            >>> for turtle in screen.turtles():
            ...     turtle.color("red")
        """
        zwróć self._turtles

    definiuj bgcolor(self, *args):
        """Return or set the background color of the TurtleScreen.

        Four input formats are allowed:
          - bgcolor()
            Return the current background color as a color specification
            string or as a tuple (see example).  May be used as input
            to another color(), pencolor(), fillcolor() or bgcolor() call.
          - bgcolor(colorstring)
            Set the background color to colorstring, which is a Tk color
            specification string, such as "red", "yellow", or "#33cc8c".
          - bgcolor((r, g, b))
            Set the background color to the RGB color represented by
            the tuple of r, g, and b.  Each of r, g, and b must be
            between 0 and colormode, where colormode is either 1.0 or 255
            (see colormode()).
          - bgcolor(r, g, b)
            Set the background color to the RGB color represented by
            r, g, and b.  Each of r, g, and b must be between 0 and
            colormode.

        Example (for a TurtleScreen instance named screen):
            >>> screen.bgcolor("orange")
            >>> screen.bgcolor()
            'orange'
            >>> screen.colormode(255)
            >>> screen.bgcolor("#800080")
            >>> screen.bgcolor()
            (128.0, 0.0, 128.0)
        """
        jeśli args:
            color = self._colorstr(args)
        inaczej:
            color = Nic
        color = self._bgcolor(color)
        jeśli color jest nie Nic:
            color = self._color(color)
        zwróć color

    definiuj tracer(self, n=Nic, delay=Nic):
        """Turn turtle animation on or off and set the drawing delay.

        If n is given, only every n-th regular screen update is performed,
        which can be used to speed up the drawing of complex graphics. If
        n is 0, animation is turned off and the screen is only updated by
        calling update(). If delay is given, it sets the drawing delay, see
        delay(). When called without arguments, return the current value
        of n.

        Arguments:
            n -- a nonnegative integer or None
            delay -- a nonnegative integer or None

        Example (for a TurtleScreen instance named screen):
            >>> screen.tracer(8, 25)
            >>> dist = 2
            >>> for i in range(200):
            ...     fd(dist)
            ...     rt(90)
            ...     dist += 2
        """
        jeśli n jest Nic:
            zwróć self._tracing
        self._tracing = liczba_całkowita(n)
        self._updatecounter = 0
        jeśli delay jest nie Nic:
            self._delayvalue = liczba_całkowita(delay)
        jeśli self._tracing:
            self.update()

    definiuj delay(self, delay=Nic):
        """Return or set the drawing delay in milliseconds.

        This is approximately the time interval between two consecutive
        canvas updates. The longer the drawing delay, the slower the
        animation.

        Argument:
            delay -- a nonnegative integer or None

        Example (for a TurtleScreen instance named screen):
            >>> screen.delay()
            10
            >>> screen.delay(5)
            >>> screen.delay()
            5
        """
        jeśli delay jest Nic:
            zwróć self._delayvalue
        self._delayvalue = liczba_całkowita(delay)

    @contextmanager
    definiuj no_animation(self):
        """Temporarily turn off turtle animation.

        The code inside the with block is not animated. Once the block is
        exited, the drawing appears. This is useful for drawing complex
        shapes where even the fastest speed setting is too slow.

        Example (for a TurtleScreen instance named screen):
            >>> with screen.no_animation():
            ...     for dist in range(2, 400, 2):
            ...         fd(dist)
            ...         rt(90)
        """
        tracer = self.tracer()
        spróbuj:
            self.tracer(0)
            wydaj
        w_końcu:
            self.tracer(tracer)

    definiuj _incrementudc(self):
        """Increment the update counter."""
        jeśli nie TurtleScreen._RUNNING:
            TurtleScreen._RUNNING = Prawda
            podnieś Terminator
        jeśli self._tracing > 0:
            self._updatecounter += 1
            self._updatecounter %= self._tracing

    definiuj update(self):
        """Perform a TurtleScreen update.

        To be used when tracer() is turned off.
        """
        tracing = self._tracing
        self._tracing = Prawda
        dla t wewnątrz self.turtles():
            t._update_data()
            t._drawturtle()
        self._tracing = tracing
        self._update()

    definiuj window_width(self):
        """Return the width of the turtle window.

        Example (for a TurtleScreen instance named screen):
            >>> screen.window_width()
            640
        """
        zwróć self._window_size()[0]

    definiuj window_height(self):
        """Return the height of the turtle window.

        Example (for a TurtleScreen instance named screen):
            >>> screen.window_height()
            480
        """
        zwróć self._window_size()[1]

    definiuj getcanvas(self):
        """Return the Canvas of this TurtleScreen.

        Example (for a Screen instance named screen):
            >>> cv = screen.getcanvas()
            >>> cv
            <turtle.ScrolledCanvas object ...>
        """
        zwróć self.cv

    definiuj getshapes(self):
        """Return a list of names of all currently available turtle shapes.

        Example (for a TurtleScreen instance named screen):
            >>> screen.getshapes()
            ['arrow', 'blank', 'circle', ..., 'turtle']
        """
        zwróć posortuj(self._shapes.keys())

    definiuj onclick(self, fun, btn=1, add=Nic):
        """Bind fun to mouse-click events on this screen.

        Aliases: onclick | onscreenclick

        fun is called with the coordinates of the clicked point on the
        canvas. If fun is None, existing bindings are removed. btn is the
        number of the mouse button and defaults to 1, the left mouse
        button. If add is True, a new binding is added, otherwise it
        replaces a previous binding. As a function, this method is only
        available under the name onscreenclick. The function onclick is
        derived from the Turtle method onclick.

        Arguments:
            fun -- a function with two arguments or None
            btn -- an integer
            add -- a boolean or None

        Example (for a TurtleScreen instance named screen):
            >>> screen.onscreenclick(turtle.goto)
            >>> # Subsequently clicking into the TurtleScreen will
            >>> # make the turtle move to the clicked point.
            >>> screen.onscreenclick(None)  # remove event binding again
        """
        self._onscreenclick(fun, btn, add)

    definiuj onkey(self, fun, key):
        """Bind fun to the key-release event of key.

        Aliases: onkey | onkeyrelease

        key is a key, such as "a", or a key symbol, such as "space". If
        fun is None, the event binding is removed. To be able to receive
        key events, the TurtleScreen must have focus, see listen().

        Arguments:
            fun -- a function with no arguments or None
            key -- a string

        Example (for a TurtleScreen instance named screen):
            >>> def f():
            ...     fd(50)
            ...     lt(60)
            ...
            >>> screen.onkey(f, "Up")
            >>> screen.listen()

        The turtle can then be moved by repeatedly pressing the up-arrow
        key, drawing a hexagon.
        """
        jeśli fun jest Nic:
            jeśli key wewnątrz self._keys:
                self._keys.remove(key)
        albo_jeśli key nie wewnątrz self._keys:
            self._keys.append(key)
        self._onkeyrelease(fun, key)

    definiuj onkeypress(self, fun, key=Nic):
        """Bind fun to the key-press event of key.

        key is a key, such as "a", or a key symbol, such as "space". If
        key is not given, fun is bound to the key-press event of any key.
        If fun is None, the event binding is removed. To be able to
        receive key events, the TurtleScreen must have focus, see
        listen().

        Arguments:
            fun -- a function with no arguments or None
            key -- a string or None

        Example (for a TurtleScreen instance named screen):
            >>> def f():
            ...     fd(50)
            ...     lt(60)
            ...
            >>> screen.onkeypress(f, "Up")
            >>> screen.listen()

        The turtle can then be moved by pressing or holding down the
        up-arrow key, drawing a hexagon.
        """
        jeśli fun jest Nic:
            jeśli key wewnątrz self._keys:
                self._keys.remove(key)
        albo_jeśli key jest nie Nic oraz key nie wewnątrz self._keys:
            self._keys.append(key)
        self._onkeypress(fun, key)

    definiuj listen(self, xdummy=Nic, ydummy=Nic):
        """Set focus on the TurtleScreen so that it receives key events.

        The two dummy arguments are only there so that listen() can be
        passed to onclick().

        Arguments:
            xdummy -- ignored
            ydummy -- ignored
        """
        self._listen()

    definiuj ontimer(self, fun, t=0):
        """Install a timer that calls fun after t milliseconds.

        Arguments:
            fun -- a function with no arguments
            t -- a nonnegative number

        Example (for a TurtleScreen instance named screen):
            >>> running = True
            >>> def f():
            ...     if running:
            ...         fd(50)
            ...         lt(60)
            ...         screen.ontimer(f, 250)
            ...
            >>> f()  # makes the turtle march around
            >>> running = False
        """
        self._ontimer(fun, t)

    definiuj bgpic(self, picname=Nic):
        """Set the background image or return the name of the current one.

        If picname is the name of an image file (PNG, GIF, PGM, and PPM),
        set that image as the background. If picname is "nopic", delete
        the background image, if present. If picname is None, return the
        filename of the current background image.

        Argument:
            picname -- a string or None

        Example (for a TurtleScreen instance named screen):
            >>> screen.bgpic()
            'nopic'
            >>> screen.bgpic("landscape.gif")
            >>> screen.bgpic()
            'landscape.gif'
        """
        jeśli picname jest Nic:
            zwróć self._bgpicname
        jeśli picname nie wewnątrz self._bgpics:
            self._bgpics[picname] = self._image(picname)
        self._setbgpic(self._bgpic, self._bgpics[picname])
        self._bgpicname = picname

    definiuj screensize(self, canvwidth=Nic, canvheight=Nic, bg=Nic):
        """Resize the canvas the turtles are drawing on.

        canvwidth and canvheight are the new width and height of the
        canvas in pixels, and bg is the new background color. If no
        arguments are given, return the current canvas width and height.

        The drawing window is not altered. To see hidden parts of the
        canvas, use the scrollbars. This can make visible those parts of a
        drawing which were outside the canvas before, for example to find
        a turtle that has wandered off the canvas.

        Arguments:
            canvwidth -- a positive integer or None
            canvheight -- a positive integer or None
            bg -- a colorstring or None

        Example (for a TurtleScreen instance named screen):
            >>> screen.screensize()
            (400, 300)
            >>> screen.screensize(2000,1500)
            >>> screen.screensize()
            (2000, 1500)
        """
        zwróć self._resize(canvwidth, canvheight, bg)

    definiuj save(self, filename, *, overwrite=Fałsz):
        """Save the current drawing and the turtles as a PostScript file.

        filename is the path of the file to create. It must end with
        ".ps" or ".eps". If a file with that name already exists, a
        FileExistsError is raised, unless overwrite is True. overwrite
        must be given by name, as in overwrite=True.

        Arguments:
            filename -- a string
            overwrite -- a boolean

        Example (for a TurtleScreen instance named screen):
            >>> screen.save("my_drawing.ps")
            >>> screen.save("my_drawing.ps", overwrite=True)
        """
        filename = Path(filename)
        jeśli nie filename.parent.exists():
            podnieś NieZnalezionoPliku(
                f"Katalog '{filename.parent}' nie istnieje."
                " Nie można do niego zapisywać."
            )
        jeśli nie overwrite oraz filename.exists():
            podnieś PlikIstnieje(
                f"Plik '{filename}' już istnieje. Aby go nadpisać, użyj"
                " argumentu 'overwrite=True' funkcji save."
            )
        jeśli (ext := filename.suffix) nie wewnątrz {".ps", ".eps"}:
            podnieś BłądWartości(
                f"Nieznane rozszerzenie pliku: '{ext}',"
                 " musi być jednym z {'.ps', '.eps'}"
            )

        postscript = self.cv.postscript()
        filename.write_text(postscript)

    # Aliases for the commonly used commands:

    onscreenclick = onclick
    resetscreen = reset
    clearscreen = clear
    addshape = register_shape
    onkeyrelease = onkey


klasa TNavigator:
    """The navigation part of RawTurtle.

    Implements methods for turtle movement.
    """

    START_ORIENTATION = {
        "standard": Vec2D(1.0, 0.0),
        "world"   : Vec2D(1.0, 0.0),
        "logo"    : Vec2D(0.0, 1.0),
    }
    DEFAULT_MODE = "standard"
    DEFAULT_ANGLEOFFSET = 0
    DEFAULT_ANGLEORIENT = 1

    definiuj __init__(self, mode=DEFAULT_MODE):
        self._angleOffset = self.DEFAULT_ANGLEOFFSET
        self._angleOrient = self.DEFAULT_ANGLEORIENT
        self._mode = mode
        self.undobuffer = Nic
        self.degrees()
        self._mode = Nic
        self._setmode(mode)
        TNavigator.reset(self)

    definiuj reset(self):
        """Reset the turtle to its initial values.

        Will be overwritten by the child class.
        """
        self._position = Vec2D(0.0, 0.0)
        self._orient =  TNavigator.START_ORIENTATION[self._mode]

    definiuj _setmode(self, mode=Nic):
        """Set the turtle's mode to 'standard', 'world' or 'logo'."""
        jeśli mode jest Nic:
            zwróć self._mode
        jeśli mode nie wewnątrz ["standard", "logo", "world"]:
            zwróć
        self._mode = mode
        jeśli mode wewnątrz ["standard", "world"]:
            self._angleOffset = 0
            self._angleOrient = 1
        inaczej: # mode == "logo":
            self._angleOffset = self._fullcircle/4.
            self._angleOrient = -1

    definiuj _setDegreesPerAU(self, fullcircle):
        """Helper function for degrees() and radians()."""
        self._fullcircle = fullcircle
        self._degreesPerAU = 360/fullcircle
        jeśli self._mode == "standard":
            self._angleOffset = 0
        inaczej:
            self._angleOffset = fullcircle/4.

    definiuj degrees(self, fullcircle=360.0):
        """Set the angle measurement units to degrees.

        The number of degrees in a full circle is set to fullcircle, which
        defaults to 360.

        Argument:
            fullcircle -- a number

        Example (for a Turtle instance named turtle):
            >>> turtle.home()
            >>> turtle.left(90)
            >>> turtle.heading()
            90.0

            >>> # Change angle measurement unit to grad (also known as gon,
            >>> # grade, or gradian and equals 1/100-th of the right angle.)
            >>> turtle.degrees(400.0)
            >>> turtle.heading()
            100.0
            >>> turtle.degrees(360)
            >>> turtle.heading()
            90.0
        """
        self._setDegreesPerAU(fullcircle)

    definiuj radians(self):
        """Set the angle measurement units to radians.

        Equivalent to degrees(2 * math.pi).

        Example (for a Turtle instance named turtle):
            >>> turtle.home()
            >>> turtle.left(90)
            >>> turtle.heading()
            90.0
            >>> turtle.radians()
            >>> turtle.heading()
            1.5707963267948966
        """
        self._setDegreesPerAU(math.tau)

    definiuj _go(self, distance):
        """Move the turtle forward by the specified distance."""
        ende = self._position + self._orient * distance
        self._goto(ende)

    definiuj _rotate(self, angle):
        """Turn the turtle counterclockwise by specified angle, if the angle > 0."""
        angle *= self._degreesPerAU
        self._orient = self._orient.rotate(angle)

    definiuj _goto(self, end):
        """Move the turtle to the end position."""
        self._position = end

    @contextmanager
    definiuj _undo_sequence(self):
        """Record the enclosed actions as a single undo step."""
        undobuffer = self.undobuffer
        jeśli nie undobuffer albo undobuffer.cumulate:
            wydaj
            zwróć
        undobuffer.push(["seq"])
        undobuffer.cumulate = Prawda
        spróbuj:
            wydaj
        w_końcu:
            undobuffer.cumulate = Fałsz

    definiuj teleport(self, x=Nic, y=Nic, *, fill_gap: logiczna = Fałsz) -> Nic:
        """To be overwritten by the child class RawTurtle.

        Includes no TPen references.
        """
        new_x = x jeśli x jest nie Nic inaczej self._position[0]
        new_y = y jeśli y jest nie Nic inaczej self._position[1]
        self._position = Vec2D(new_x, new_y)

    definiuj forward(self, distance):
        """Move the turtle forward by the specified distance.

        Aliases: forward | fd

        The turtle moves in the direction it is headed.

        Argument:
            distance -- a number

        Example (for a Turtle instance named turtle):
            >>> turtle.position()
            (0.00,0.00)
            >>> turtle.forward(25)
            >>> turtle.position()
            (25.00,0.00)
            >>> turtle.forward(-75)
            >>> turtle.position()
            (-50.00,0.00)
        """
        self._go(distance)

    definiuj back(self, distance):
        """Move the turtle backward by distance.

        Aliases: back | backward | bk

        The turtle moves opposite to the direction it is headed.
        The turtle's heading does not change.

        Argument:
            distance -- a number

        Example (for a Turtle instance named turtle):
            >>> turtle.position()
            (0.00,0.00)
            >>> turtle.backward(30)
            >>> turtle.position()
            (-30.00,0.00)
        """
        self._go(-distance)

    definiuj right(self, angle):
        """Turn the turtle right by the specified angle.

        Aliases: right | rt

        The angle is measured in degrees by default; the unit can be
        changed with degrees() or radians(). How the heading is measured
        depends on the turtle mode, see mode().

        Argument:
            angle -- a number

        Example (for a Turtle instance named turtle):
            >>> turtle.heading()
            22.0
            >>> turtle.right(45)
            >>> turtle.heading()
            337.0
        """
        self._rotate(-angle)

    definiuj left(self, angle):
        """Turn the turtle left by the specified angle.

        Aliases: left | lt

        The angle is measured in degrees by default; the unit can be
        changed with degrees() or radians(). How the heading is measured
        depends on the turtle mode, see mode().

        Argument:
            angle -- a number

        Example (for a Turtle instance named turtle):
            >>> turtle.heading()
            22.0
            >>> turtle.left(45)
            >>> turtle.heading()
            67.0
        """
        self._rotate(angle)

    definiuj pos(self):
        """Return the turtle's current location (x,y) as a Vec2D vector.

        Aliases: pos | position

        Example (for a Turtle instance named turtle):
            >>> turtle.pos()
            (0.00,240.00)
        """
        zwróć self._position

    definiuj xcor(self):
        """Return the turtle's x coordinate.

        Example (for a Turtle instance named turtle):
            >>> turtle.home()
            >>> turtle.left(50)
            >>> turtle.forward(100)
            >>> print(round(turtle.xcor(), 5))
            64.27876
        """
        zwróć self._position[0]

    definiuj ycor(self):
        """Return the turtle's y coordinate.

        Example (for a Turtle instance named turtle):
            >>> turtle.home()
            >>> turtle.left(60)
            >>> turtle.forward(100)
            >>> print(round(turtle.ycor(), 5))
            86.60254
        """
        zwróć self._position[1]


    definiuj goto(self, x, y=Nic):
        """Move the turtle to an absolute position.

        Aliases: goto | setpos | setposition

        If y is None, x must be a pair of coordinates or a Vec2D, for
        example as returned by pos(). If the pen is down, a line is drawn.
        The turtle's heading does not change.

        Arguments:
            x -- a number or a pair of numbers
            y -- a number or None

        Example (for a Turtle instance named turtle):
            >>> tp = turtle.pos()
            >>> tp
            (0.00,0.00)
            >>> turtle.goto(60,30)
            >>> turtle.pos()
            (60.00,30.00)
            >>> turtle.goto((20,80))
            >>> turtle.pos()
            (20.00,80.00)
            >>> turtle.goto(tp)
            >>> turtle.pos()
            (0.00,0.00)
        """
        jeśli y jest Nic:
            self._goto(Vec2D(*x))
        inaczej:
            self._goto(Vec2D(x, y))

    definiuj home(self):
        """Move the turtle to the origin, coordinates (0,0).

        The turtle's heading is set to its start orientation, which
        depends on the turtle mode, see mode().

        Example (for a Turtle instance named turtle):
            >>> turtle.heading()
            90.0
            >>> turtle.position()
            (0.00,-10.00)
            >>> turtle.home()
            >>> turtle.position()
            (0.00,0.00)
            >>> turtle.heading()
            0.0
        """
        self.goto(0, 0)
        self.setheading(0)

    definiuj setx(self, x):
        """Set the turtle's x coordinate to x.

        The y coordinate is unchanged.

        Argument:
            x -- a number

        Example (for a Turtle instance named turtle):
            >>> turtle.position()
            (0.00,240.00)
            >>> turtle.setx(10)
            >>> turtle.position()
            (10.00,240.00)
        """
        self._goto(Vec2D(x, self._position[1]))

    definiuj sety(self, y):
        """Set the turtle's y coordinate to y.

        The x coordinate is unchanged.

        Argument:
            y -- a number

        Example (for a Turtle instance named turtle):
            >>> turtle.position()
            (0.00,40.00)
            >>> turtle.sety(-10)
            >>> turtle.position()
            (0.00,-10.00)
        """
        self._goto(Vec2D(self._position[0], y))

    definiuj distance(self, x, y=Nic):
        """Return the distance from the turtle to (x,y) in turtle step units.

        If y is None, x must be a pair of coordinates, a Vec2D, for example
        as returned by pos(), or another turtle.

        Arguments:
            x -- a number or a pair of numbers or a turtle instance
            y -- a number if x is a number, else None

        Example (for a Turtle instance named turtle):
            >>> turtle.home()
            >>> turtle.distance(30,40)
            50.0
            >>> turtle.distance((30,40))
            50.0
            >>> joe = Turtle()
            >>> joe.forward(77)
            >>> turtle.distance(joe)
            77.0
        """
        jeśli y jest nie Nic:
            pos = Vec2D(x, y)
        jeśli jest_instancją(x, Vec2D):
            pos = x
        albo_jeśli jest_instancją(x, krotka):
            pos = Vec2D(*x)
        albo_jeśli jest_instancją(x, TNavigator):
            pos = x._position
        zwróć bezwzględna(pos - self._position)

    definiuj towards(self, x, y=Nic):
        """Return the angle of the line from the turtle's position to (x,y).

        If y is None, x must be a pair of coordinates, a Vec2D, for example
        as returned by pos(), or another turtle. The angle is measured from
        the turtle's start orientation, which depends on the turtle mode,
        see mode().

        Arguments:
            x -- a number or a pair of numbers or a turtle instance
            y -- a number if x is a number, else None

        Example (for a Turtle instance named turtle):
            >>> turtle.goto(10, 10)
            >>> turtle.towards(0,0)
            225.0
        """
        jeśli y jest nie Nic:
            pos = Vec2D(x, y)
        jeśli jest_instancją(x, Vec2D):
            pos = x
        albo_jeśli jest_instancją(x, krotka):
            pos = Vec2D(*x)
        albo_jeśli jest_instancją(x, TNavigator):
            pos = x._position
        x, y = pos - self._position
        result = zaokrąglij(math.degrees(math.atan2(y, x)), 10) % 360.0
        result /= self._degreesPerAU
        zwróć (self._angleOffset + self._angleOrient*result) % self._fullcircle

    definiuj heading(self):
        """Return the turtle's current heading.

        The value depends on the turtle mode, see mode().

        Example (for a Turtle instance named turtle):
            >>> turtle.home()
            >>> turtle.left(67)
            >>> turtle.heading()
            67.0
        """
        x, y = self._orient
        result = zaokrąglij(math.degrees(math.atan2(y, x)), 10) % 360.0
        result /= self._degreesPerAU
        zwróć (self._angleOffset + self._angleOrient*result) % self._fullcircle

    definiuj setheading(self, to_angle):
        """Set the turtle's heading to to_angle.

        Aliases: setheading | seth

        Here are some common directions in degrees:

             standard mode       logo mode
          -------------------|---------------
               0 - east           0 - north
              90 - north         90 - east
             180 - west         180 - south
             270 - south        270 - west

        Argument:
            to_angle -- a number

        Example (for a Turtle instance named turtle):
            >>> turtle.setheading(90)
            >>> turtle.heading()
            90.0
        """
        angle = (to_angle - self.heading()) * self._angleOrient
        full = self._fullcircle
        angle = (angle+full/2.)%full - full/2.
        self._rotate(angle)

    definiuj circle(self, radius, extent = Nic, steps = Nic):
        """Draw a circle with the given radius.

        The center is radius units left of the turtle; extent, an angle,
        determines which part of the circle is drawn. If extent is not
        given, draw the entire circle. If extent is not a full circle, one
        endpoint of the arc is the current pen position. Draw the arc in
        the counterclockwise direction if radius is positive, otherwise in
        the clockwise direction. Finally, the turtle's heading is changed by
        extent.

        As the circle is approximated by an inscribed regular polygon,
        steps determines the number of steps to use. If not given, it
        will be calculated automatically. May be used to draw regular
        polygons.

        Arguments:
            radius -- a number
            extent -- a number or None
            steps -- an integer or None

        Example (for a Turtle instance named turtle):
            >>> turtle.circle(50)
            >>> turtle.circle(120, 180)  # draw a semicircle
        """
        speed = self.speed()
        jeśli extent jest Nic:
            extent = self._fullcircle
        jeśli steps jest Nic:
            frac = bezwzględna(extent)/self._fullcircle
            steps = 1 + liczba_całkowita(minimum(11 + bezwzględna(radius) / 6.0, 59.0) * frac)
        w = 1.0 * extent / steps
        w2 = 0.5 * w
        l = 2.0 * radius * math.sin(math.radians(w2)*self._degreesPerAU)
        jeśli radius < 0:
            l, w, w2 = -l, -w, -w2
        tr = self._tracer()
        dl = self._delay()
        przy self._undo_sequence():
            jeśli speed == 0:
                self._tracer(0, 0)
            inaczej:
                self.speed(0)
            self._rotate(w2)
            dla i wewnątrz zakres(steps):
                self.speed(speed)
                self._go(l)
                self.speed(0)
                self._rotate(w)
            self._rotate(-w2)
            jeśli speed == 0:
                self._tracer(tr, dl)
            self.speed(speed)

    # Three dummy methods to be implemented by the child class:

    definiuj speed(self, s=0):
        """Dummy method - to be overwritten by the child class."""
    definiuj _tracer(self, a=Nic, b=Nic):
        """Dummy method - to be overwritten by the child class."""
    definiuj _delay(self, n=Nic):
        """Dummy method - to be overwritten by the child class."""

    # Aliases for the commonly used commands:

    fd = forward
    bk = back
    backward = back
    rt = right
    lt = left
    position = pos
    setpos = goto
    setposition = goto
    seth = setheading


klasa TPen:
    """Drawing part of the RawTurtle.

    Implements drawing properties.
    """

    definiuj __init__(self, resizemode=_CFG["resizemode"]):
        self._resizemode = resizemode # or "user" or "noresize"
        self.undobuffer = Nic
        TPen._reset(self)

    definiuj _reset(self, pencolor=_CFG["pencolor"],
                     fillcolor=_CFG["fillcolor"]):
        self._pensize = 1
        self._shown = Prawda
        self._pencolor = pencolor
        self._fillcolor = fillcolor
        self._drawing = Prawda
        self._speed = 3
        self._stretchfactor = (1., 1.)
        self._shearfactor = 0.
        self._tilt = 0.
        self._shapetrafo = (1., 0., 0., 1.)
        self._outlinewidth = 1

    definiuj resizemode(self, rmode=Nic):
        """Set the resizemode to "auto", "user" or "noresize".

        If rmode is not given, return the current resizemode. The
        different resizemodes have the following effects:

          - "auto": the turtle is resized according to the value of
            pensize().
          - "user": the turtle is resized according to the stretch factors
            and outline width, which are set by shapesize().
          - "noresize": the turtle is not resized.

        resizemode("user") is called by shapesize() when used with
        arguments.

        Argument:
            rmode -- a string or None

        Example (for a Turtle instance named turtle):
            >>> turtle.resizemode()
            'noresize'
            >>> turtle.resizemode("auto")
            >>> turtle.resizemode()
            'auto'
        """
        jeśli rmode jest Nic:
            zwróć self._resizemode
        rmode = rmode.lower()
        jeśli rmode wewnątrz ["auto", "user", "noresize"]:
            self.pen(resizemode=rmode)

    definiuj pensize(self, width=Nic):
        """Return or set the line thickness.

        Aliases: pensize | width

        If width is not given, return the current pensize. If resizemode
        is set to "auto" and the turtle shape is a polygon, that polygon is
        drawn with the same line thickness.

        Argument:
            width -- a positive number or None

        Example (for a Turtle instance named turtle):
            >>> turtle.pensize()
            1
            >>> turtle.pensize(10)  # from here on lines of width 10 are drawn
        """
        jeśli width jest Nic:
            zwróć self._pensize
        self.pen(pensize=width)

    definiuj penup(self):
        """Lift the pen.

        Aliases: penup | pu | up

        The turtle does not draw when it moves.
        """
        jeśli nie self._drawing:
            zwróć
        self.pen(pendown=Fałsz)

    definiuj pendown(self):
        """Lower the pen.

        Aliases: pendown | pd | down

        The turtle draws a line when it moves.
        """
        jeśli self._drawing:
            zwróć
        self.pen(pendown=Prawda)

    definiuj isdown(self):
        """Return True if the pen is down, False if it's up.

        Example (for a Turtle instance named turtle):
            >>> turtle.penup()
            >>> turtle.isdown()
            False
            >>> turtle.pendown()
            >>> turtle.isdown()
            True
        """
        zwróć self._drawing

    definiuj speed(self, speed=Nic):
        """Return or set the turtle's speed.

        If speed is not given, return the current speed. Otherwise set the
        turtle's speed to an integer from 0 to 10. A number above 0.5 and
        below 10.5 is rounded to the nearest integer. Any other number sets
        the speed to 0. You can also use these names instead of numbers:

            "fastest": 0
            "fast": 10
            "normal": 6
            "slow": 3
            "slowest": 1

        Speeds from 1 to 10 give increasingly faster animation of line
        drawing and turtle turning. A speed of 0 means that no animation
        takes place: forward() and back() make the turtle jump, and
        likewise left() and right() make the turtle turn instantly.

        Argument:
            speed -- an integer, a string or None

        Example (for a Turtle instance named turtle):
            >>> turtle.speed()
            3
            >>> turtle.speed('normal')
            >>> turtle.speed()
            6
            >>> turtle.speed(9)
            >>> turtle.speed()
            9
        """
        speed_strings = {
            'fastest': 0,
            'fast': 10,
            'normal': 6,
            'slow': 3,
            'slowest': 1,
        }

        jeśli speed jest Nic:
            zwróć self._speed
        jeśli speed wewnątrz speed_strings:
            speed = speed_strings[speed]
        albo_jeśli 0.5 < speed < 10.5:
            speed = liczba_całkowita(zaokrąglij(speed))
        inaczej:
            speed = 0
        self.pen(speed=speed)

    definiuj color(self, *args):
        """Return or set the pencolor and fillcolor.

        Several input formats are allowed. They use 0 to 3 arguments as follows:
          - color()
            Return the current pencolor and the current fillcolor as
            a pair of color specification strings or tuples as returned
            by pencolor() and fillcolor().
          - color(colorstring), color((r,g,b)), color(r,g,b)
            Inputs as in pencolor(). Set both the pencolor and the
            fillcolor to the given value.
          - color(colorstring1, colorstring2), color((r1,g1,b1), (r2,g2,b2))
            Equivalent to pencolor(colorstring1) and fillcolor(colorstring2)
            and analogously if the other input format is used.

        If the turtle shape is a polygon, the outline and interior of that
        polygon are drawn with the newly set colors. For more information,
        see pencolor() and fillcolor().

        Example (for a Turtle instance named turtle):
            >>> turtle.color("red", "green")
            >>> turtle.color()
            ('red', 'green')
            >>> colormode(255)
            >>> turtle.color("#285078", "#a0c8f0")
            >>> turtle.color()
            ((40.0, 80.0, 120.0), (160.0, 200.0, 240.0))
        """
        jeśli args:
            l = długość(args)
            jeśli l == 1:
                pcolor = fcolor = args[0]
            albo_jeśli l == 2:
                pcolor, fcolor = args
            albo_jeśli l == 3:
                pcolor = fcolor = args
            pcolor = self._colorstr(pcolor)
            fcolor = self._colorstr(fcolor)
            self.pen(pencolor=pcolor, fillcolor=fcolor)
        inaczej:
            zwróć self._color(self._pencolor), self._color(self._fillcolor)

    definiuj pencolor(self, *args):
        """Return or set the pencolor.

        Four input formats are allowed:
          - pencolor()
            Return the current pencolor as color specification string or
            as a tuple (see example).  May be used as input to another
            color(), pencolor(), fillcolor() or bgcolor() call.
          - pencolor(colorstring)
            Set the pencolor to colorstring, which is a Tk color
            specification string, such as "red", "yellow", or "#33cc8c".
          - pencolor((r, g, b))
            Set the pencolor to the RGB color represented by the tuple of
            r, g, and b.  Each of r, g, and b must be between 0 and
            colormode, where colormode is either 1.0 or 255 (see
            colormode()).
          - pencolor(r, g, b)
            Set the pencolor to the RGB color represented by r, g, and b.
            Each of r, g, and b must be between 0 and colormode.

        If the turtle shape is a polygon, the outline of that polygon is
        drawn with the newly set pencolor.

        Example (for a Turtle instance named turtle):
            >>> turtle.pencolor("brown")
            >>> turtle.pencolor()
            'brown'
            >>> colormode(255)
            >>> turtle.pencolor("#32c18f")
            >>> turtle.pencolor()
            (50.0, 193.0, 143.0)
        """
        jeśli args:
            color = self._colorstr(args)
            jeśli color == self._pencolor:
                zwróć
            self.pen(pencolor=color)
        inaczej:
            zwróć self._color(self._pencolor)

    definiuj fillcolor(self, *args):
        """Return or set the fillcolor.

        Four input formats are allowed:
          - fillcolor()
            Return the current fillcolor as color specification string,
            possibly in tuple format (see example).  May be used as
            input to another color(), pencolor(), fillcolor() or bgcolor() call.
          - fillcolor(colorstring)
            Set the fillcolor to colorstring, which is a Tk color
            specification string, such as "red", "yellow", or "#33cc8c".
          - fillcolor((r, g, b))
            Set the fillcolor to the RGB color represented by the tuple of
            r, g, and b.  Each of r, g, and b must be between 0 and
            colormode, where colormode is either 1.0 or 255 (see
            colormode()).
          - fillcolor(r, g, b)
            Set the fillcolor to the RGB color represented by r, g, and b.
            Each of r, g, and b must be between 0 and colormode.

        If the turtle shape is a polygon, the interior of that polygon is
        drawn with the newly set fillcolor.

        Example (for a Turtle instance named turtle):
            >>> turtle.fillcolor("violet")
            >>> turtle.fillcolor()
            'violet'
            >>> colormode(255)
            >>> turtle.fillcolor("#ffffff")
            >>> turtle.fillcolor()
            (255.0, 255.0, 255.0)
        """
        jeśli args:
            color = self._colorstr(args)
            jeśli color == self._fillcolor:
                zwróć
            self.pen(fillcolor=color)
        inaczej:
            zwróć self._color(self._fillcolor)

    definiuj teleport(self, x=Nic, y=Nic, *, fill_gap: logiczna = Fałsz) -> Nic:
        """To be overwritten by the child class RawTurtle.

        Includes no TNavigator references.
        """
        pendown = self.isdown()
        jeśli pendown:
            self.pen(pendown=Fałsz)
        self.pen(pendown=pendown)

    definiuj showturtle(self):
        """Make the turtle visible.

        Aliases: showturtle | st
        """
        self.pen(shown=Prawda)

    definiuj hideturtle(self):
        """Make the turtle invisible.

        Aliases: hideturtle | ht

        If the pen is down, movement still draws.
        """
        self.pen(shown=Fałsz)

    definiuj isvisible(self):
        """Return True if the turtle is visible, False if it's hidden.

        Example (for a Turtle instance named turtle):
            >>> turtle.hideturtle()
            >>> turtle.isvisible()
            False
            >>> turtle.showturtle()
            >>> turtle.isvisible()
            True
        """
        zwróć self._shown

    definiuj pen(self, pen=Nic, **pendict):
        """Return or set the pen's attributes.

        The attributes are returned as a dictionary with the following
        keys and values:

          - "shown": True or False
          - "pendown": True or False
          - "pencolor": a color string or a color tuple
          - "fillcolor": a color string or a color tuple
          - "pensize": a positive number
          - "speed": a number from 0 to 10
          - "resizemode": "auto", "user" or "noresize"
          - "stretchfactor": a pair of positive numbers
          - "shearfactor": a number
          - "outline": a positive number
          - "tilt": a number

        Such a dictionary can be passed as pen to restore a former pen
        state. The attributes can also be given as keyword arguments,
        which can be used to set several of them in one statement.

        Arguments:
            pen -- a dictionary or None
            pendict -- keyword arguments with the keys above

        Example (for a Turtle instance named turtle):
            >>> turtle.pen(fillcolor="black", pencolor="red", pensize=10)
            >>> turtle.pen()
            {'shown': True, 'pendown': True, 'pencolor': 'red',
             'fillcolor': 'black', 'pensize': 10, 'speed': 3,
             'resizemode': 'noresize', 'stretchfactor': (1.0, 1.0),
             'shearfactor': 0.0, 'outline': 1, 'tilt': 0.0}
            >>> penstate = turtle.pen()
            >>> turtle.color("yellow", "")
            >>> turtle.penup()
            >>> turtle.pen()["pencolor"]
            'yellow'
            >>> # restore the saved pen state, but with a green fill
            >>> turtle.pen(penstate, fillcolor="green")
            >>> turtle.pen()["pencolor"]
            'red'
            >>> turtle.pen()["fillcolor"]
            'green'
        """
        _pd =  {"shown"         : self._shown,
                "pendown"       : self._drawing,
                "pencolor"      : self._pencolor,
                "fillcolor"     : self._fillcolor,
                "pensize"       : self._pensize,
                "speed"         : self._speed,
                "resizemode"    : self._resizemode,
                "stretchfactor" : self._stretchfactor,
                "shearfactor"   : self._shearfactor,
                "outline"       : self._outlinewidth,
                "tilt"          : self._tilt
               }

        jeśli nie (pen albo pendict):
            zwróć _pd

        jeśli jest_instancją(pen, słownik):
            p = pen
        inaczej:
            p = {}
        p.update(pendict)

        _p_buf = {}
        dla key wewnątrz p:
            _p_buf[key] = _pd[key]

        jeśli self.undobuffer:
            self.undobuffer.push(("pen", _p_buf))

        newLine = Fałsz
        jeśli "pendown" wewnątrz p:
            jeśli self._drawing != p["pendown"]:
                newLine = Prawda
        jeśli "pencolor" wewnątrz p:
            jeśli jest_instancją(p["pencolor"], krotka):
                p["pencolor"] = self._colorstr((p["pencolor"],))
            jeśli self._pencolor != p["pencolor"]:
                newLine = Prawda
        jeśli "pensize" wewnątrz p:
            jeśli self._pensize != p["pensize"]:
                newLine = Prawda
        jeśli newLine:
            self._newLine()
        jeśli "pendown" wewnątrz p:
            self._drawing = p["pendown"]
        jeśli "pencolor" wewnątrz p:
            self._pencolor = p["pencolor"]
        jeśli "pensize" wewnątrz p:
            self._pensize = p["pensize"]
        jeśli "fillcolor" wewnątrz p:
            jeśli jest_instancją(p["fillcolor"], krotka):
                p["fillcolor"] = self._colorstr((p["fillcolor"],))
            self._fillcolor = p["fillcolor"]
        jeśli "speed" wewnątrz p:
            self._speed = p["speed"]
        jeśli "resizemode" wewnątrz p:
            self._resizemode = p["resizemode"]
        jeśli "stretchfactor" wewnątrz p:
            sf = p["stretchfactor"]
            jeśli jest_instancją(sf, (liczba_całkowita, liczba_zmiennoprzecinkowa)):
                sf = (sf, sf)
            self._stretchfactor = sf
        jeśli "shearfactor" wewnątrz p:
            self._shearfactor = p["shearfactor"]
        jeśli "outline" wewnątrz p:
            self._outlinewidth = p["outline"]
        jeśli "shown" wewnątrz p:
            self._shown = p["shown"]
        jeśli "tilt" wewnątrz p:
            self._tilt = p["tilt"]
        jeśli "stretchfactor" wewnątrz p albo "tilt" wewnątrz p albo "shearfactor" wewnątrz p:
            scx, scy = self._stretchfactor
            shf = self._shearfactor
            sa, ca = math.sin(self._tilt), math.cos(self._tilt)
            self._shapetrafo = ( scx*ca, scy*(shf*ca + sa),
                                -scx*sa, scy*(ca - shf*sa))
        self._update()

    # Three dummy methods to be implemented by the child class:

    definiuj _newLine(self, usePos = Prawda):
        """Dummy method - to be overwritten by the child class."""
    definiuj _update(self, count=Prawda, forced=Fałsz):
        """Dummy method - to be overwritten by the child class."""
    definiuj _color(self, args):
        """Dummy method - to be overwritten by the child class."""
    definiuj _colorstr(self, args):
        """Dummy method - to be overwritten by the child class."""

    # Aliases for the commonly used commands:

    width = pensize
    up = penup
    pu = penup
    pd = pendown
    down = pendown
    st = showturtle
    ht = hideturtle


klasa _TurtleImage:
    """Helper class holding the canvas items that display a turtle's shape."""

    definiuj __init__(self, screen, shapeIndex):
        self.screen = screen
        self._type = Nic
        self._setshape(shapeIndex)

    definiuj _setshape(self, shapeIndex):
        screen = self.screen
        self.shapeIndex = shapeIndex
        jeśli self._type == "polygon" == screen._shapes[shapeIndex]._type:
            zwróć
        jeśli self._type == "image" == screen._shapes[shapeIndex]._type:
            zwróć
        jeśli self._type wewnątrz ["image", "polygon"]:
            screen._delete(self._item)
        albo_jeśli self._type == "compound":
            dla item wewnątrz self._item:
                screen._delete(item)
        self._type = screen._shapes[shapeIndex]._type
        jeśli self._type == "polygon":
            self._item = screen._createpoly()
        albo_jeśli self._type == "image":
            self._item = screen._createimage(screen._shapes["blank"]._data)
        albo_jeśli self._type == "compound":
            self._item = [screen._createpoly() dla item wewnątrz
                                          screen._shapes[shapeIndex]._data]


klasa RawTurtle(TPen, TNavigator):
    """A turtle that draws on the given canvas or TurtleScreen.

    Combines the navigation part (TNavigator) and the drawing part (TPen)
    and adds the animation of the turtle on the screen.
    """
    screens = []

    definiuj __init__(self, canvas=Nic,
                 shape=_CFG["shape"],
                 undobuffersize=_CFG["undobuffersize"],
                 visible=_CFG["visible"]):
        jeśli jest_instancją(canvas, _Screen):
            self.screen = canvas
        albo_jeśli jest_instancją(canvas, TurtleScreen):
            jeśli canvas nie wewnątrz RawTurtle.screens:
                RawTurtle.screens.append(canvas)
            self.screen = canvas
        albo_jeśli jest_instancją(canvas, (ScrolledCanvas, Canvas)):
            dla screen wewnątrz RawTurtle.screens:
                jeśli screen.cv == canvas:
                    self.screen = screen
                    przerwij
            inaczej:
                self.screen = TurtleScreen(canvas)
                RawTurtle.screens.append(self.screen)
        inaczej:
            podnieś TurtleGraphicsError(f"Nieprawidłowy argument płótna {canvas!r}")

        screen = self.screen
        TNavigator.__init__(self, screen.mode())
        TPen.__init__(self)
        screen._turtles.append(self)
        self.drawingLineItem = screen._createline()
        self.turtle = _TurtleImage(screen, shape)
        self._poly = Nic
        self._creatingPoly = Fałsz
        self._fillitem = self._fillpath = Nic
        self._shown = visible
        self._hidden_from_screen = Fałsz
        self.currentLineItem = screen._createline()
        self.currentLine = [self._position]
        self.items = [self.currentLineItem]
        self.stampItems = []
        self._undobuffersize = undobuffersize
        self.undobuffer = Tbuffer(undobuffersize)
        self._update()

    definiuj reset(self):
        """Delete the turtle's drawings and re-center the turtle.

        The turtle's settings are restored to their default values.

        Example (for a Turtle instance named turtle):
            >>> turtle.goto(0,-22)
            >>> turtle.left(100)
            >>> turtle.position()
            (0.00,-22.00)
            >>> turtle.heading()
            100.0
            >>> turtle.reset()
            >>> turtle.position()
            (0.00,0.00)
            >>> turtle.heading()
            0.0
        """
        TNavigator.reset(self)
        TPen._reset(self)
        self._clear()
        self._drawturtle()
        self._update()

    definiuj setundobuffer(self, size):
        """Set or disable the undo buffer.

        If size is an integer, an empty undo buffer of the given size is
        installed. size is the maximum number of turtle actions that can
        be undone by undo(). If size is None, the undo buffer is disabled.

        Argument:
            size -- an integer or None

        Example (for a Turtle instance named turtle):
            >>> turtle.setundobuffer(42)
        """
        jeśli size jest Nic albo size <= 0:
            self.undobuffer = Nic
        inaczej:
            self.undobuffer = Tbuffer(size)

    definiuj undobufferentries(self):
        """Return the number of entries in the undo buffer.

        Example (for a Turtle instance named turtle):
            >>> while turtle.undobufferentries():
            ...     turtle.undo()
        """
        jeśli self.undobuffer jest Nic:
            zwróć 0
        zwróć self.undobuffer.nr_of_items()

    definiuj _clear(self):
        """Delete all of the pen's drawings."""
        self._fillitem = self._fillpath = Nic
        dla item wewnątrz self.items:
            self.screen._delete(item)
        self.currentLineItem = self.screen._createline()
        self.currentLine = []
        jeśli self._drawing:
            self.currentLine.append(self._position)
        self.items = [self.currentLineItem]
        self.clearstamps()
        self.setundobuffer(self._undobuffersize)


    definiuj clear(self):
        """Delete the turtle's drawings from the screen.

        The state and position of the turtle as well as the drawings of
        other turtles are not affected.
        """
        self._clear()
        self._update()

    definiuj _update_data(self):
        self.screen._incrementudc()
        jeśli self.screen._updatecounter != 0:
            zwróć
        jeśli długość(self.currentLine)>1:
            self.screen._drawline(self.currentLineItem, self.currentLine,
                                  self._pencolor, self._pensize)

    definiuj _update(self):
        """Perform a Turtle-data update."""
        screen = self.screen
        jeśli screen._tracing == 0:
            zwróć
        albo_jeśli screen._tracing == 1:
            self._update_data()
            self._drawturtle()
            screen._update()                  # TurtleScreenBase
            screen._delay(screen._delayvalue) # TurtleScreenBase
        inaczej:
            self._update_data()
            jeśli screen._updatecounter == 0:
                dla t wewnątrz screen.turtles():
                    t._drawturtle()
                screen._update()

    definiuj _tracer(self, flag=Nic, delay=Nic):
        """Forward flag and delay to the screen's tracer() method."""
        zwróć self.screen.tracer(flag, delay)

    definiuj _color(self, args):
        zwróć self.screen._color(args)

    definiuj _colorstr(self, args):
        zwróć self.screen._colorstr(args)

    definiuj _cc(self, args):
        """Convert colortriples to hexstrings."""
        jeśli jest_instancją(args, tekst):
            zwróć args
        spróbuj:
            r, g, b = args
        wyjąwszy (BłądTypu, BłądWartości):
            podnieś TurtleGraphicsError("nieprawidłowe argumenty koloru: %s" % tekst(args))
        jeśli self.screen._colormode == 1.0:
            r, g, b = [zaokrąglij(255.0*x) dla x wewnątrz (r, g, b)]
        jeśli nie ((0 <= r <= 255) oraz (0 <= g <= 255) oraz (0 <= b <= 255)):
            podnieś TurtleGraphicsError("nieprawidłowa sekwencja koloru: %s" % tekst(args))
        zwróć "#%02x%02x%02x" % (r, g, b)

    definiuj teleport(self, x=Nic, y=Nic, *, fill_gap: logiczna = Fałsz) -> Nic:
        """Teleport, or instantly move, the turtle to an absolute position.

        Unlike goto(), no line is drawn. If x or y is not given, that
        coordinate is kept as it is. The turtle's heading does not change.

        If the turtle is filling a shape, the shape drawn so far is
        finished and filled before teleporting, and filling starts again
        at the new position. Pass fill_gap=True to keep filling one shape
        instead. The teleport then counts as an edge of the shape, as it
        would with goto().

        Arguments:
            x -- a number or None
            y -- a number or None
            fill_gap -- a boolean

        Example (for a Turtle instance named turtle):
            >>> tp = turtle.pos()
            >>> tp
            (0.00,0.00)
            >>> turtle.teleport(60)
            >>> turtle.pos()
            (60.00,0.00)
            >>> turtle.teleport(y=10)
            >>> turtle.pos()
            (60.00,10.00)
            >>> turtle.teleport(20, 30)
            >>> turtle.pos()
            (20.00,30.00)
        """
        pendown = self.isdown()
        was_filling = self.filling()
        przy self._undo_sequence():
            jeśli pendown:
                self.pen(pendown=Fałsz)
            jeśli was_filling oraz nie fill_gap:
                self.end_fill()
            new_x = x jeśli x jest nie Nic inaczej self._position[0]
            new_y = y jeśli y jest nie Nic inaczej self._position[1]
            jeśli self.undobuffer:
                self.undobuffer.push(("teleport", self._position))
            self._position = Vec2D(new_x, new_y)
            self.pen(pendown=pendown)
            jeśli was_filling oraz nie fill_gap:
                self.begin_fill()

    definiuj clone(self):
        """Create and return a clone of the turtle.

        The clone has the same position, heading and turtle properties.

        Example:
            >>> leonel = Turtle()
            >>> marco = leonel.clone()
        """
        screen = self.screen
        self._newLine(self._drawing)

        turtle = self.turtle
        self.screen = Nic
        self.turtle = Nic  # too make self deepcopy-able

        q = deepcopy(self)

        self.screen = screen
        self.turtle = turtle

        q.screen = screen
        q.turtle = _TurtleImage(screen, self.turtle.shapeIndex)

        screen._turtles.append(q)
        ttype = screen._shapes[self.turtle.shapeIndex]._type
        jeśli ttype == "polygon":
            q.turtle._item = screen._createpoly()
        albo_jeśli ttype == "image":
            q.turtle._item = screen._createimage(screen._shapes["blank"]._data)
        albo_jeśli ttype == "compound":
            q.turtle._item = [screen._createpoly() dla item wewnątrz
                              screen._shapes[self.turtle.shapeIndex]._data]
        q.currentLineItem = screen._createline()
        q._update()
        zwróć q

    definiuj shape(self, name=Nic):
        """Set the turtle shape to the named shape.

        If name is not given, return the name of the current shape. The
        shape must exist in the TurtleScreen's shape list. Initially
        there are the following shapes: "arrow", "turtle", "circle",
        "square", "triangle" and "classic". To add shapes, see the Screen
        method register_shape().

        Argument:
            name -- a string or None

        Example (for a Turtle instance named turtle):
            >>> turtle.shape()
            'classic'
            >>> turtle.shape("turtle")
            >>> turtle.shape()
            'turtle'
        """
        jeśli name jest Nic:
            zwróć self.turtle.shapeIndex
        jeśli nie name wewnątrz self.screen.getshapes():
            podnieś TurtleGraphicsError("Nie ma kształtu o nazwie %s" % name)
        self.turtle._setshape(name)
        self._update()

    definiuj shapesize(self, stretch_wid=Nic, stretch_len=Nic, outline=Nic):
        """Return or set the turtle's stretch factors and outline width.

        Aliases: shapesize | turtlesize

        If no arguments are given, return the current values. Otherwise
        set resizemode to "user", so that the turtle is displayed
        stretched according to its stretch factors:

          - stretch_wid: the stretch factor perpendicular to the turtle's
            heading
          - stretch_len: the stretch factor in the direction of the
            turtle's heading
          - outline: the width of the shape's outline

        For example, shapesize(2, 1) makes the turtle twice as wide
        without changing its length. If only stretch_wid is given,
        stretch_len is set to the same value.

        Arguments:
            stretch_wid -- a positive number or None
            stretch_len -- a positive number or None
            outline -- a positive number or None

        Example (for a Turtle instance named turtle):
            >>> turtle.shapesize()
            (1.0, 1.0, 1)
            >>> turtle.resizemode("user")
            >>> turtle.shapesize(5, 5, 12)
            >>> turtle.shapesize()
            (5, 5, 12)
            >>> turtle.shapesize(outline=8)
            >>> turtle.shapesize()
            (5, 5, 8)
        """
        jeśli stretch_wid jest stretch_len jest outline jest Nic:
            stretch_wid, stretch_len = self._stretchfactor
            zwróć stretch_wid, stretch_len, self._outlinewidth
        jeśli stretch_wid == 0 albo stretch_len == 0:
            podnieś TurtleGraphicsError("stretch_wid/stretch_len nie mogą być zerowe")
        jeśli stretch_wid jest nie Nic:
            jeśli stretch_len jest Nic:
                stretchfactor = stretch_wid, stretch_wid
            inaczej:
                stretchfactor = stretch_wid, stretch_len
        albo_jeśli stretch_len jest nie Nic:
            stretchfactor = self._stretchfactor[0], stretch_len
        inaczej:
            stretchfactor = self._stretchfactor
        jeśli outline jest Nic:
            outline = self._outlinewidth
        self.pen(resizemode="user",
                 stretchfactor=stretchfactor, outline=outline)

    definiuj shearfactor(self, shear=Nic):
        """Return or set the current shear factor.

        Shearing slants the turtle shape, like the slant of italic
        letters. The shear factor says how much it is slanted: 0 is not
        slanted at all, and the larger the number, the stronger the
        slant. Negative numbers slant the other way. If shear is not
        given, return the current shear factor. Otherwise slant the
        turtle shape accordingly and set resizemode to "user". The
        turtle's heading does not change. Precisely, the shear factor is
        the tangent of the shear angle.

        Argument:
            shear -- a number or None

        Example (for a Turtle instance named turtle):
            >>> turtle.shape("circle")
            >>> turtle.shapesize(5,2)
            >>> turtle.shearfactor(0.5)
            >>> turtle.shearfactor()
            0.5
        """
        jeśli shear jest Nic:
            zwróć self._shearfactor
        self.pen(resizemode="user", shearfactor=shear)

    definiuj tiltangle(self, angle=Nic):
        """Return or set the current tilt angle.

        The tilt angle is the angle between the direction the turtle shape
        points in and the direction the turtle moves in. Normally the
        shape points in the direction of movement, so the tilt angle is
        0. If angle is given, turn the turtle shape to that tilt angle, no
        matter what it was before, and set resizemode to "user". The
        turtle's heading does not change. If angle is not given, return
        the current tilt angle.

        Argument:
            angle -- a number or None

        Example (for a Turtle instance named turtle):
            >>> turtle.shape("circle")
            >>> turtle.shapesize(5, 2)
            >>> turtle.tiltangle()
            0.0
            >>> turtle.tiltangle(45)
            >>> turtle.tiltangle()
            45.0
            >>> stamp_id = turtle.stamp()
            >>> turtle.fd(50)
            >>> turtle.tiltangle(-45)
            >>> turtle.tiltangle()
            315.0
            >>> stamp_id = turtle.stamp()
            >>> turtle.fd(50)
        """
        jeśli angle jest Nic:
            tilt = -math.degrees(self._tilt) * self._angleOrient
            zwróć (tilt / self._degreesPerAU) % self._fullcircle
        inaczej:
            tilt = -angle * self._degreesPerAU * self._angleOrient
            tilt = math.radians(tilt) % math.tau
            self.pen(resizemode="user", tilt=tilt)

    definiuj tilt(self, angle):
        """Turn the turtle shape by angle from its current tilt angle.

        The turtle's heading does not change, so the turtle keeps moving
        in the same direction. See tiltangle().

        Argument:
            angle -- a number

        Example (for a Turtle instance named turtle):
            >>> turtle.shape("circle")
            >>> turtle.shapesize(5,2)
            >>> turtle.tilt(30)
            >>> turtle.fd(50)
            >>> turtle.tilt(30)
            >>> turtle.fd(50)
        """
        self.tiltangle(angle + self.tiltangle())

    definiuj shapetransform(self, t11=Nic, t12=Nic, t21=Nic, t22=Nic):
        """Return or set the transformation matrix of the turtle shape.

        The matrix combines the stretch factors, the shear factor and the
        tilt angle of the turtle shape into four numbers: t11 and t12 form
        its first row, t21 and t22 its second. If none of them are given,
        return the current matrix as a tuple of four numbers. Otherwise
        set the given elements and update the stretch factors, shear
        factor and tilt angle accordingly. t11 * t22 - t12 * t21 must not
        be zero, otherwise an error is raised.

        Arguments:
            t11 -- a number or None
            t12 -- a number or None
            t21 -- a number or None
            t22 -- a number or None

        Example (for a Turtle instance named turtle):
            >>> turtle.shape("square")
            >>> turtle.shapesize(4,2)
            >>> turtle.shearfactor(-0.5)
            >>> turtle.shapetransform()
            (4.0, -1.0, -0.0, 2.0)
        """
        jeśli t11 jest t12 jest t21 jest t22 jest Nic:
            zwróć self._shapetrafo
        m11, m12, m21, m22 = self._shapetrafo
        jeśli t11 jest nie Nic: m11 = t11
        jeśli t12 jest nie Nic: m12 = t12
        jeśli t21 jest nie Nic: m21 = t21
        jeśli t22 jest nie Nic: m22 = t22
        jeśli t11 * t22 - t12 * t21 == 0:
            podnieś TurtleGraphicsError("nieprawidłowa macierz transformacji kształtu: nie może być osobliwa")
        self._shapetrafo = (m11, m12, m21, m22)
        alfa = math.atan2(-m21, m11) % math.tau
        sa, ca = math.sin(alfa), math.cos(alfa)
        a11, a12, a21, a22 = (ca*m11 - sa*m21, ca*m12 - sa*m22,
                              sa*m11 + ca*m21, sa*m12 + ca*m22)
        self._stretchfactor = a11, a22
        self._shearfactor = a12/a22
        self._tilt = alfa
        self.pen(resizemode="user")


    definiuj _polytrafo(self, poly):
        """Computes transformed polygon shapes from a shape
        according to current position and heading.
        """
        screen = self.screen
        p0, p1 = self._position
        e0, e1 = self._orient
        e = Vec2D(e0, e1 * screen.yscale / screen.xscale)
        e0, e1 = (1.0 / bezwzględna(e)) * e
        zwróć [(p0+(e1*x+e0*y)/screen.xscale, p1+(-e0*x+e1*y)/screen.yscale)
                                                           dla (x, y) wewnątrz poly]

    definiuj get_shapepoly(self):
        """Return the points that form the outline of the current turtle shape
        as a tuple of (x, y) coordinate pairs.

        These points can be used to define a new shape or parts of a
        compound shape.

        Example (for a Turtle instance named turtle):
            >>> turtle.shape("square")
            >>> turtle.shapetransform(4, -1, 0, 2)
            >>> turtle.get_shapepoly()
            ((50, -20), (30, 20), (-50, 20), (-30, -20))
        """
        shape = self.screen._shapes[self.turtle.shapeIndex]
        jeśli shape._type == "polygon":
            zwróć self._getshapepoly(shape._data, shape._type == "compound")

    definiuj _getshapepoly(self, polygon, compound=Fałsz):
        """Calculate transformed shape polygon according to resizemode
        and shapetransform.
        """
        jeśli self._resizemode == "user" albo compound:
            t11, t12, t21, t22 = self._shapetrafo
        albo_jeśli self._resizemode == "auto":
            l = maksimum(1, self._pensize/5.0)
            t11, t12, t21, t22 = l, 0, 0, l
        albo_jeśli self._resizemode == "noresize":
            zwróć polygon
        zwróć krotka((t11*x + t12*y, t21*x + t22*y) dla (x, y) wewnątrz polygon)

    definiuj _drawturtle(self):
        """Draw the turtle according to its shape, resizemode, stretch
        factors and tilt, or hide it if it is not shown.
        """
        screen = self.screen
        shape = screen._shapes[self.turtle.shapeIndex]
        ttype = shape._type
        titem = self.turtle._item
        jeśli self._shown oraz screen._updatecounter == 0 oraz screen._tracing > 0:
            self._hidden_from_screen = Fałsz
            tshape = shape._data
            jeśli ttype == "polygon":
                jeśli self._resizemode == "noresize": w = 1
                albo_jeśli self._resizemode == "auto": w = self._pensize
                inaczej: w =self._outlinewidth
                shape = self._polytrafo(self._getshapepoly(tshape))
                fc, oc = self._fillcolor, self._pencolor
                screen._drawpoly(titem, shape, fill=fc, outline=oc,
                                                      width=w, top=Prawda)
            albo_jeśli ttype == "image":
                screen._drawimage(titem, self._position, tshape)
            albo_jeśli ttype == "compound":
                dla item, (poly, fc, oc) wewnątrz spakuj(titem, tshape):
                    poly = self._polytrafo(self._getshapepoly(poly, Prawda))
                    screen._drawpoly(item, poly, fill=self._cc(fc),
                                     outline=self._cc(oc), width=self._outlinewidth, top=Prawda)
        inaczej:
            jeśli self._hidden_from_screen:
                zwróć
            jeśli ttype == "polygon":
                screen._drawpoly(titem, ((0, 0), (0, 0), (0, 0)), "", "")
            albo_jeśli ttype == "image":
                screen._drawimage(titem, self._position,
                                          screen._shapes["blank"]._data)
            albo_jeśli ttype == "compound":
                dla item wewnątrz titem:
                    screen._drawpoly(item, ((0, 0), (0, 0), (0, 0)), "", "")
            self._hidden_from_screen = Prawda

##############################  stamp stuff  ###############################

    definiuj stamp(self):
        """Stamp a copy of the turtle shape onto the canvas and return its id.

        The stamp is placed at the current turtle position. The returned
        id can be used to delete the stamp with clearstamp().

        Example (for a Turtle instance named turtle):
            >>> turtle.color("blue")
            >>> stamp_id = turtle.stamp()
            >>> turtle.fd(50)
        """
        screen = self.screen
        shape = screen._shapes[self.turtle.shapeIndex]
        ttype = shape._type
        tshape = shape._data
        jeśli ttype == "polygon":
            stitem = screen._createpoly()
            jeśli self._resizemode == "noresize":
                w = 1
            albo_jeśli self._resizemode == "auto":
                w = self._pensize
            inaczej:
                w =self._outlinewidth
            shape = self._polytrafo(self._getshapepoly(tshape))
            fc, oc = self._fillcolor, self._pencolor
            screen._drawpoly(stitem, shape, fill=fc, outline=oc,
                                                  width=w, top=Prawda)
        albo_jeśli ttype == "image":
            stitem = screen._createimage("")
            screen._drawimage(stitem, self._position, tshape)
        albo_jeśli ttype == "compound":
            stitem = []
            dla element wewnątrz tshape:
                item = screen._createpoly()
                stitem.append(item)
            stitem = krotka(stitem)
            dla item, (poly, fc, oc) wewnątrz spakuj(stitem, tshape):
                poly = self._polytrafo(self._getshapepoly(poly, Prawda))
                screen._drawpoly(item, poly, fill=self._cc(fc),
                                 outline=self._cc(oc), width=self._outlinewidth, top=Prawda)
        self.stampItems.append(stitem)
        jeśli self.undobuffer:
            self.undobuffer.push(("stamp", stitem))
        zwróć stitem

    definiuj _clearstamp(self, stampid):
        """Does the work for clearstamp() and clearstamps()."""
        jeśli stampid wewnątrz self.stampItems:
            jeśli jest_instancją(stampid, krotka):
                dla subitem wewnątrz stampid:
                    self.screen._delete(subitem)
            inaczej:
                self.screen._delete(stampid)
            self.stampItems.remove(stampid)
        # Delete stampitem from undobuffer if necessary
        # if clearstamp is called directly.
        jeśli self.undobuffer:
            self.undobuffer.remove(("stamp", stampid))

    definiuj clearstamp(self, stampid):
        """Delete the stamp with the given stampid.

        stampid must be the return value of a previous stamp() call.

        Argument:
            stampid -- an integer

        Example (for a Turtle instance named turtle):
            >>> turtle.color("blue")
            >>> astamp = turtle.stamp()
            >>> turtle.fd(50)
            >>> turtle.clearstamp(astamp)
        """
        self._clearstamp(stampid)
        self._update()

    definiuj clearstamps(self, n=Nic):
        """Delete all or the first or last n of the turtle's stamps.

        If n is not given, delete all stamps. If n is positive, delete the
        first n stamps. If n is negative, delete the last n stamps, so -2
        deletes the last two.

        Argument:
            n -- an integer or None

        Example (for a Turtle instance named turtle):
            >>> for i in range(8):
            ...     unused_stamp_id = turtle.stamp()
            ...     turtle.fd(30)
            ...
            >>> turtle.clearstamps(2)
            >>> turtle.clearstamps(-2)
            >>> turtle.clearstamps()
        """
        jeśli n jest Nic:
            toDelete = self.stampItems[:]
        albo_jeśli n >= 0:
            toDelete = self.stampItems[:n]
        inaczej:
            toDelete = self.stampItems[n:]
        dla item wewnątrz toDelete:
            self._clearstamp(item)
        self._update()

    definiuj _goto(self, end):
        """Move the pen to the point end, thereby drawing a line
        if pen is down. All other methods for turtle movement depend
        on this one.
        """
        ## Version with undo-stuff
        go_modes = ( self._drawing,
                     self._pencolor,
                     self._pensize,
                     jest_instancją(self._fillpath, lista))
        screen = self.screen
        undo_entry = ("go", self._position, end, go_modes,
                      (self.currentLineItem,
                      self.currentLine[:],
                      screen._pointlist(self.currentLineItem),
                      self.items[:])
                      )
        jeśli self.undobuffer:
            self.undobuffer.push(undo_entry)
        start = self._position
        jeśli self._speed oraz screen._tracing == 1:
            diff = (end-start)
            diffsq = (diff[0]*screen.xscale)**2 + (diff[1]*screen.yscale)**2
            nhops = 1+liczba_całkowita((diffsq**0.5)/(3*(1.1**self._speed)*self._speed))
            delta = diff * (1.0/nhops)
            dla n wewnątrz zakres(1, nhops):
                jeśli n == 1:
                    top = Prawda
                inaczej:
                    top = Fałsz
                self._position = start + delta * n
                jeśli self._drawing:
                    screen._drawline(self.drawingLineItem,
                                     (start, self._position),
                                     self._pencolor, self._pensize, top)
                self._update()
            jeśli self._drawing:
                screen._drawline(self.drawingLineItem, ((0, 0), (0, 0)),
                                               fill="", width=self._pensize)
        # Turtle now at end,
        jeśli self._drawing: # now update currentLine
            self.currentLine.append(end)
        jeśli jest_instancją(self._fillpath, lista):
            self._fillpath.append(end)
        ######    vererbung!!!!!!!!!!!!!!!!!!!!!!
        self._position = end
        jeśli self._creatingPoly:
            self._poly.append(end)
        jeśli długość(self.currentLine) > 42: # 42! answer to the ultimate question
                                       # of life, the universe and everything
            self._newLine()
        self._update() #count=True)

    definiuj _undogoto(self, entry):
        """Reverse a _goto(). Used for undo()."""
        old, new, go_modes, coodata = entry
        drawing, pc, ps, filling = go_modes
        cLI, cL, pl, items = coodata
        screen = self.screen
        jeśli bezwzględna(self._position - new) > 0.5:
            # XXX(Stan): Figure out what on earth this is.
            wyświetl ("undogoto: HALLO-DA-STIMMT-WAS-NICHT!")
        # restore former situation
        self.currentLineItem = cLI
        self.currentLine = cL

        jeśli pl == [(0, 0), (0, 0)]:
            usepc = ""
        inaczej:
            usepc = pc
        screen._drawline(cLI, pl, fill=usepc, width=ps)

        todelete = [i dla i wewnątrz self.items jeśli (i nie wewnątrz items) oraz
                                       (screen._type(i) == "line")]
        dla i wewnątrz todelete:
            screen._delete(i)
            self.items.remove(i)

        start = old
        jeśli self._speed oraz screen._tracing == 1:
            diff = old - new
            diffsq = (diff[0]*screen.xscale)**2 + (diff[1]*screen.yscale)**2
            nhops = 1+liczba_całkowita((diffsq**0.5)/(3*(1.1**self._speed)*self._speed))
            delta = diff * (1.0/nhops)
            dla n wewnątrz zakres(1, nhops):
                jeśli n == 1:
                    top = Prawda
                inaczej:
                    top = Fałsz
                self._position = new + delta * n
                jeśli drawing:
                    screen._drawline(self.drawingLineItem,
                                     (start, self._position),
                                     pc, ps, top)
                self._update()
            jeśli drawing:
                screen._drawline(self.drawingLineItem, ((0, 0), (0, 0)),
                                               fill="", width=ps)
        # Turtle now at position old,
        self._position = old
        ##  if undo is done during creating a polygon, the last vertex
        ##  will be deleted. if the polygon is entirely deleted,
        ##  creatingPoly will be set to False.
        ##  Polygons created before the last one will not be affected by undo()
        jeśli self._creatingPoly:
            jeśli długość(self._poly) > 0:
                self._poly.pop()
            jeśli self._poly == []:
                self._creatingPoly = Fałsz
                self._poly = Nic
        jeśli filling:
            jeśli self._fillpath == []:
                self._fillpath = Nic
                wyświetl("Unwahrscheinlich in _undogoto!")
            albo_jeśli self._fillpath jest nie Nic:
                self._fillpath.pop()
        self._update() #count=True)

    definiuj _rotate(self, angle):
        """Turn the turtle counterclockwise by angle."""
        jeśli self.undobuffer:
            self.undobuffer.push(("rot", angle, self._degreesPerAU))
        angle *= self._degreesPerAU
        neworient = self._orient.rotate(angle)
        tracing = self.screen._tracing
        jeśli tracing == 1 oraz self._speed > 0:
            anglevel = 3.0 * self._speed
            steps = 1 + liczba_całkowita(bezwzględna(angle)/anglevel)
            delta = 1.0*angle/steps
            dla _ wewnątrz zakres(steps):
                self._orient = self._orient.rotate(delta)
                self._update()
        self._orient = neworient
        self._update()

    definiuj _newLine(self, usePos=Prawda):
        """Closes the current line item and starts a new one.

        If the current line becomes too long, animation performance (via _drawline)
        can slow down considerably.
        """
        jeśli długość(self.currentLine) > 1:
            self.screen._drawline(self.currentLineItem, self.currentLine,
                                      self._pencolor, self._pensize)
            self.currentLineItem = self.screen._createline()
            self.items.append(self.currentLineItem)
        inaczej:
            self.screen._drawline(self.currentLineItem, top=Prawda)
        self.currentLine = []
        jeśli usePos:
            self.currentLine = [self._position]

    definiuj filling(self):
        """Return True if the turtle is filling, False otherwise.

        Example (for a Turtle instance named turtle):
            >>> turtle.begin_fill()
            >>> if turtle.filling():
            ...     turtle.pensize(5)
            ... else:
            ...     turtle.pensize(3)
        """
        zwróć jest_instancją(self._fillpath, lista)

    @contextmanager
    definiuj fill(self):
        """Fill the shape drawn in the with block.

        Example (for a Turtle instance named turtle):
            >>> turtle.color("black", "red")
            >>> with turtle.fill():
            ...     turtle.circle(80)

        fill() is a context manager, so using it is the same as calling
        begin_fill() before the block and end_fill() after it:
            >>> turtle.color("black", "red")
            >>> turtle.begin_fill()
            >>> turtle.circle(80)
            >>> turtle.end_fill()
        """
        self.begin_fill()
        spróbuj:
            wydaj
        w_końcu:
            self.end_fill()

    definiuj begin_fill(self):
        """Call just before drawing a shape to be filled.

        The shape is filled by the next call to end_fill().

        Example (for a Turtle instance named turtle):
            >>> turtle.color("black", "red")
            >>> turtle.begin_fill()
            >>> turtle.circle(80)
            >>> turtle.end_fill()
        """
        jeśli nie self.filling():
            self._fillitem = self.screen._createpoly()
            self.items.append(self._fillitem)
        self._fillpath = [self._position]
        self._newLine()
        jeśli self.undobuffer:
            self.undobuffer.push(("beginfill", self._fillitem))
        self._update()

    definiuj end_fill(self):
        """Fill the shape drawn after the last call to begin_fill().

        If the shape crosses itself or several shapes overlap, whether the
        overlapping parts are filled depends on the operating system, the
        type of overlap and how many there are.

        Example (for a Turtle instance named turtle):
            >>> turtle.color("black", "red")
            >>> turtle.begin_fill()
            >>> turtle.circle(80)
            >>> turtle.end_fill()
        """
        jeśli self.filling():
            jeśli długość(self._fillpath) > 2:
                self.screen._drawpoly(self._fillitem, self._fillpath,
                                      fill=self._fillcolor)
                jeśli self.undobuffer:
                    self.undobuffer.push(("dofill", self._fillitem))
            self._fillitem = self._fillpath = Nic
            self._update()

    definiuj dot(self, size=Nic, *color):
        """Draw a circular dot with diameter size, using color.

        If size is not given, the larger of pensize + 4 and 2 * pensize is
        used. If color is not given, the current pencolor is used.

        Arguments:
            size -- a positive integer or None
            color -- a colorstring or a numeric color tuple

        Example (for a Turtle instance named turtle):
            >>> turtle.home()
            >>> turtle.dot()
            >>> turtle.fd(50); turtle.dot(20, "blue"); turtle.fd(50)
        """
        jeśli nie color:
            jeśli jest_instancją(size, (tekst, krotka)):
                color = self._colorstr(size)
                size = self._pensize + maksimum(self._pensize, 4)
            inaczej:
                color = self._pencolor
                jeśli nie size:
                    size = self._pensize + maksimum(self._pensize, 4)
        inaczej:
            jeśli size jest Nic:
                size = self._pensize + maksimum(self._pensize, 4)
            color = self._colorstr(color)
        # If screen were to gain a dot function, see GH #104218.
        pen = self.pen()
        przy self._undo_sequence():
            spróbuj:
                jeśli self.resizemode() == 'auto':
                    self.ht()
                self.pendown()
                self.pensize(size)
                self.pencolor(color)
                self.forward(0)
            w_końcu:
                self.pen(pen)

    definiuj _write(self, txt, align, font):
        """Performs the writing for write()."""
        item, end = self.screen._write(self._position, txt, align, font,
                                                          self._pencolor)
        self._update()
        self.items.append(item)
        jeśli self.undobuffer:
            self.undobuffer.push(("wri", item))
        zwróć end

    definiuj write(self, arg, move=Fałsz, align="left", font=("Arial", 8, "normal")):
        """Write text at the current turtle position.

        The text is the string representation of arg. align is one of
        the strings "left", "center" or "right" and says how the text is
        placed relative to the turtle position. font is a triple of font
        name, font size and font type. If move is True, the pen is moved
        to the bottom-right corner of the text.

        Arguments:
            arg -- an object
            move -- a boolean
            align -- a string
            font -- a tuple of a string, an integer and a string

        Example (for a Turtle instance named turtle):
            >>> turtle.write("Home = ", True, align="center")
            >>> turtle.write((0,0), True)
        """
        przy self._undo_sequence():
            end = self._write(tekst(arg), align.lower(), font)
            jeśli move:
                x, y = self.pos()
                self.setpos(end, y)

    @contextmanager
    definiuj poly(self):
        """Record the vertices of a polygon drawn in the with block.

        The first and last vertices will be connected.

        Example (for a Turtle instance named turtle):
            >>> with turtle.poly():
            ...     turtle.forward(100)
            ...     turtle.right(60)
            ...     turtle.forward(100)

        poly() is a context manager, so using it is the same as calling
        begin_poly() before the block and end_poly() after it:
            >>> turtle.begin_poly()
            >>> turtle.forward(100)
            >>> turtle.right(60)
            >>> turtle.forward(100)
            >>> turtle.end_poly()
        """
        self.begin_poly()
        spróbuj:
            wydaj
        w_końcu:
            self.end_poly()

    definiuj begin_poly(self):
        """Start recording the vertices of a polygon.

        The current turtle position is the first vertex of the polygon.
        """
        self._poly = [self._position]
        self._creatingPoly = Prawda

    definiuj end_poly(self):
        """Stop recording the vertices of a polygon.

        The current turtle position is the last vertex of the polygon.
        This will be connected with the first vertex.
        """
        self._creatingPoly = Fałsz

    definiuj get_poly(self):
        """Return the last recorded polygon.

        Example (for a Turtle instance named turtle):
            >>> turtle.home()
            >>> turtle.begin_poly()
            >>> turtle.fd(100)
            >>> turtle.left(20)
            >>> turtle.fd(30)
            >>> turtle.left(60)
            >>> turtle.fd(50)
            >>> turtle.end_poly()
            >>> p = turtle.get_poly()
            >>> register_shape("myFavouriteShape", p)
        """
        # Check if there are any poly?
        jeśli self._poly jest nie Nic:
            zwróć krotka(self._poly)

    definiuj getscreen(self):
        """Return the TurtleScreen object the turtle is drawing on.

        So TurtleScreen-methods can be called for that object.

        Example (for a Turtle instance named turtle):
            >>> ts = turtle.getscreen()
            >>> ts
            <turtle.TurtleScreen object at ...>
            >>> ts.bgcolor("pink")
        """
        zwróć self.screen

    definiuj getturtle(self):
        """Return the Turtle object itself.

        Aliases: getturtle | getpen

        Call getturtle() to get the turtle used by functions such as
        forward() and left().

        Example:
            >>> pet = getturtle()
            >>> pet.fd(50)
            >>> pet
            <turtle.Turtle object at 0x...>
        """
        zwróć self

    getpen = getturtle


    ################################################################
    ### screen oriented methods recurring to methods of TurtleScreen
    ################################################################

    definiuj _delay(self, delay=Nic):
        """Set the delay which determines the speed of turtle animation."""
        zwróć self.screen.delay(delay)

    definiuj onclick(self, fun, btn=1, add=Nic):
        """Bind fun to mouse-click events on this turtle.

        fun is called with the coordinates of the clicked point on the
        canvas. If fun is None, existing bindings are removed. btn is the
        number of the mouse button and defaults to 1, the left mouse
        button. If add is True, a new binding is added, otherwise it
        replaces a previous binding.

        Arguments:
            fun -- a function with two arguments or None
            btn -- an integer
            add -- a boolean or None

        Example for the anonymous turtle, that is, the procedural way:
            >>> def turn(x, y):
            ...     left(180)
            ...
            >>> onclick(turn)  # Now clicking into the turtle will turn it.
            >>> onclick(None)  # event-binding will be removed
        """
        self.screen._onclick(self.turtle._item, fun, btn, add)
        self._update()

    definiuj onrelease(self, fun, btn=1, add=Nic):
        """Bind fun to mouse-button-release events on this turtle.

        fun is called with the coordinates of the point on the canvas
        where the mouse button is released. If fun is None, existing
        bindings are removed. btn is the number of the mouse button and
        defaults to 1, the left mouse button. If add is True, a new
        binding is added, otherwise it replaces a previous binding.

        Arguments:
            fun -- a function with two arguments or None
            btn -- an integer
            add -- a boolean or None

        Example (for a MyTurtle instance named joe):
            >>> class MyTurtle(Turtle):
            ...     def glow(self,x,y):
            ...         self.fillcolor("red")
            ...
            ...     def unglow(self,x,y):
            ...         self.fillcolor("")
            ...
            >>> joe = MyTurtle()
            >>> joe.onclick(joe.glow)
            >>> joe.onrelease(joe.unglow)

        Clicking on joe turns its fill color red, releasing the mouse button
        turns it transparent again.
        """
        self.screen._onrelease(self.turtle._item, fun, btn, add)
        self._update()

    definiuj ondrag(self, fun, btn=1, add=Nic):
        """Bind fun to mouse-move events on this turtle.

        fun is called with the coordinates of the mouse pointer on the
        canvas. If fun is None, existing bindings are removed. btn is the
        number of the mouse button and defaults to 1, the left mouse
        button. If add is True, a new binding is added, otherwise it
        replaces a previous binding. Every sequence of mouse-move events on
        a turtle is preceded by a mouse-click event on that turtle.

        Arguments:
            fun -- a function with two arguments or None
            btn -- an integer
            add -- a boolean or None

        Example (for a Turtle instance named turtle):
            >>> turtle.ondrag(turtle.goto)

        Clicking and dragging the turtle then moves it across the screen,
        drawing by hand if the pen is down.
        """
        self.screen._ondrag(self.turtle._item, fun, btn, add)


    definiuj _undo(self, action, data):
        """Does the main part of the work for undo()."""
        jeśli self.undobuffer jest Nic:
            zwróć
        jeśli action == "rot":
            angle, degPAU = data
            self._rotate(-angle*degPAU/self._degreesPerAU)
            self.undobuffer.pop()
        albo_jeśli action == "stamp":
            stitem = data[0]
            self.clearstamp(stitem)
        albo_jeśli action == "go":
            self._undogoto(data)
        albo_jeśli action == "teleport":
            self._position = data[0]
            self._update()
        albo_jeśli action wewnątrz ["wri", "dot"]:
            item = data[0]
            self.screen._delete(item)
            self.items.remove(item)
        albo_jeśli action == "dofill":
            item = data[0]
            self.screen._drawpoly(item, ((0, 0),(0, 0),(0, 0)),
                                  fill="", outline="")
        albo_jeśli action == "beginfill":
            item = data[0]
            self._fillitem = self._fillpath = Nic
            jeśli item wewnątrz self.items:
                self.screen._delete(item)
                self.items.remove(item)
        albo_jeśli action == "pen":
            TPen.pen(self, data[0])
            self.undobuffer.pop()

    definiuj undo(self):
        """Undo the last turtle action.

        Calling undo() repeatedly undoes one action at a time. The number
        of actions that can be undone is set by the size of the undo
        buffer, see setundobuffer().

        Example (for a Turtle instance named turtle):
            >>> for i in range(4):
            ...     turtle.fd(50); turtle.lt(80)
            ...
            >>> for i in range(8):
            ...     turtle.undo()
            ...
        """
        jeśli self.undobuffer jest Nic:
            zwróć
        item = self.undobuffer.pop()
        action = item[0]
        data = item[1:]
        jeśli action == "seq":
            dopóki data:
                item = data.pop()
                self._undo(item[0], item[1:])
        inaczej:
            self._undo(action, data)

    turtlesize = shapesize

RawPen = RawTurtle

###  Screen - Singleton  ########################

definiuj Screen():
    """Return the single screen object.

    If it does not exist yet, create it. Otherwise return the existing one.
    """
    jeśli Turtle._screen jest Nic:
        Turtle._screen = _Screen()
    zwróć Turtle._screen

klasa _Screen(TurtleScreen):

    _root = Nic
    _canvas = Nic
    _title = _CFG["title"]

    definiuj __init__(self):
        jeśli _Screen._root jest Nic:
            _Screen._root = self._root = _Root()
            self._root.title(_Screen._title)
            self._root.ondestroy(self._destroy)
        jeśli _Screen._canvas jest Nic:
            width = _CFG["width"]
            height = _CFG["height"]
            canvwidth = _CFG["canvwidth"]
            canvheight = _CFG["canvheight"]
            leftright = _CFG["leftright"]
            topbottom = _CFG["topbottom"]
            self._root.setupcanvas(width, height, canvwidth, canvheight)
            _Screen._canvas = self._root._getcanvas()
            TurtleScreen.__init__(self, _Screen._canvas)
            self.setup(width, height, leftright, topbottom)

    definiuj setup(self, width=_CFG["width"], height=_CFG["height"],
              startx=_CFG["leftright"], starty=_CFG["topbottom"]):
        """Set the size and position of the main window.

        width and height are the size of the window. As integers they are
        sizes in pixels, as floats they are fractions of the screen, so
        0.5 is half the screen. The defaults are 50% of the screen width
        and 75% of its height.

        startx and starty are the position of the window. If positive,
        they are the distance in pixels from the left and top edges of the
        screen, if negative from the right and bottom edges. If None, the
        window is centered in that direction.

        The default values of all arguments are stored in the
        configuration dictionary and can be changed with a turtle.cfg file.

        Arguments:
            width -- an integer or a float
            height -- an integer or a float
            startx -- an integer or None
            starty -- an integer or None

        Example (for a Screen instance named screen):
            >>> screen.setup(width=200, height=200, startx=0, starty=0)
            >>> # sets window to 200x200 pixels, in upper left of screen
            >>> screen.setup(width=0.75, height=0.5)
            >>> # sets window to 75% of screen by 50% of screen and centers
        """
        jeśli nie ma_atrybut(self._root, "set_geometry"):
            zwróć
        sw = self._root.win_width()
        sh = self._root.win_height()
        jeśli jest_instancją(width, liczba_zmiennoprzecinkowa) oraz 0 <= width <= 1:
            width = sw*width
        jeśli startx jest Nic:
            startx = (sw - width) / 2
        jeśli jest_instancją(height, liczba_zmiennoprzecinkowa) oraz 0 <= height <= 1:
            height = sh*height
        jeśli starty jest Nic:
            starty = (sh - height) / 2
        self._root.set_geometry(width, height, startx, starty)
        self.update()

    definiuj title(self, titlestring):
        """Set the title of the turtle window to titlestring.

        The title is shown in the title bar of the turtle graphics window.
        This is a method of the Screen class. It is not available for
        TurtleScreen objects.

        Argument:
            titlestring -- a string

        Example (for a Screen instance named screen):
            >>> screen.title("Welcome to the turtle zoo!")
        """
        jeśli _Screen._root jest nie Nic:
            _Screen._root.title(titlestring)
        _Screen._title = titlestring

    definiuj _destroy(self):
        root = self._root
        jeśli root jest _Screen._root:
            Turtle._pen = Nic
            Turtle._screen = Nic
            _Screen._root = Nic
            _Screen._canvas = Nic
        TurtleScreen._RUNNING = Fałsz
        root.destroy()

    definiuj bye(self):
        """Close the turtle graphics window."""
        self._destroy()

    definiuj exitonclick(self):
        """Bind bye() to mouse clicks on the screen and start the event loop.

        Clicking on the screen then closes the turtle graphics window. If
        the configuration value using_IDLE is True, the event loop is not
        started, see mainloop().

        This is a method of the Screen class. It is not available for
        TurtleScreen objects.
        """
        definiuj exitGracefully(x, y):
            """Screen.bye() with two dummy-parameters"""
            self.bye()
        self.onclick(exitGracefully)
        jeśli _CFG["using_IDLE"]:
            zwróć
        spróbuj:
            mainloop()
        wyjąwszy BłądAtrybutu:
            wyjdź(0)

klasa Turtle(RawTurtle):
    """RawTurtle auto-creating (scrolled) canvas.

    When a Turtle object is created or a function derived from some
    Turtle method is called a TurtleScreen object is automatically created.
    """
    _pen = Nic
    _screen = Nic

    definiuj __init__(self,
                 shape=_CFG["shape"],
                 undobuffersize=_CFG["undobuffersize"],
                 visible=_CFG["visible"]):
        jeśli Turtle._screen jest Nic:
            Turtle._screen = Screen()
        RawTurtle.__init__(self, Turtle._screen,
                           shape=shape,
                           undobuffersize=undobuffersize,
                           visible=visible)

Pen = Turtle

definiuj write_docstringdict(filename="turtle_docstringdict"):
    """Write the docstring dictionary to a Python script.

    The dictionary is written to the file filename.py. It is intended to
    serve as a template for translating the docstrings into different
    languages. This function has to be called explicitly. It is not used
    by the turtle graphics classes.

    Argument:
        filename -- a string
    """
    docsdict = {}

    dla methodname wewnątrz _tg_screen_functions:
        key = "_Screen."+methodname
        docsdict[key] = oblicz(key).__doc__
    dla methodname wewnątrz _tg_turtle_functions:
        key = "Turtle."+methodname
        docsdict[key] = oblicz(key).__doc__

    przy otwórz("%s.py" % filename,"w") jako f:
        keys = posortuj(x dla x wewnątrz docsdict
                      jeśli x.split('.')[1] nie wewnątrz _alias_list)
        f.write('docsdict = {\n\n')
        dla key wewnątrz keys[:-1]:
            f.write('%s :\n' % reprezentacja(key))
            f.write('        """%s\n""",\n\n' % docsdict[key])
        key = keys[-1]
        f.write('%s :\n' % reprezentacja(key))
        f.write('        """%s\n"""\n\n' % docsdict[key])
        f.write("}\n")
        f.close()

definiuj read_docstrings(lang):
    """Read in docstrings from a language-specific docstring dictionary.

    Transfer docstrings, translated to lang, from a dictionary-file
    to the methods of classes Screen and Turtle and - in revised form -
    to the corresponding functions.
    """
    modname = "turtle_docstringdict_%(language)s" % {'language':lang.lower()}
    module = __import__(modname)
    docsdict = module.docsdict
    dla key wewnątrz docsdict:
        spróbuj:
#            eval(key).im_func.__doc__ = docsdict[key]
            oblicz(key).__doc__ = docsdict[key]
        wyjąwszy Wyjątek:
            wyświetl("Bad docstring-entry: %s" % key)

_LANGUAGE = _CFG["language"]

spróbuj:
    jeśli _LANGUAGE != "english":
        read_docstrings(_LANGUAGE)
wyjąwszy BłądImportu:
    wyświetl("Cannot find docsdict for", _LANGUAGE)
wyjąwszy Wyjątek:
    wyświetl ("Unknown Error when trying to import %s-docstring-dictionary" %
                                                                  _LANGUAGE)


definiuj getmethparlist(ob):
    """Get strings describing the arguments for the given object.

    Returns a pair of strings representing function parameter lists
    including parentheses.  The first string is suitable for use in
    function definition and the second is suitable for use in function
    call.  The "self" parameter is not included.
    """
    orig_sig = inspect.signature(ob)
    # bit of a hack for methods - turn it into a function
    # but we drop the "self" param.
    # Try and build one for Python defined functions
    func_sig = orig_sig.replace(
        parameters=lista(orig_sig.parameters.values())[1:],
    )

    call_args = []
    dla param wewnątrz func_sig.parameters.values():
        match param.kind:
            case (
                inspect.Parameter.POSITIONAL_ONLY
                | inspect.Parameter.POSITIONAL_OR_KEYWORD
            ):
                call_args.append(param.name)
            case inspect.Parameter.VAR_POSITIONAL:
                call_args.append(f'*{param.name}')
            case inspect.Parameter.KEYWORD_ONLY:
                call_args.append(f'{param.name}={param.name}')
            case inspect.Parameter.VAR_KEYWORD:
                call_args.append(f'**{param.name}')
            case _:
                podnieś BłądWykonania('nieobsługiwany rodzaj parametru', param.kind)
    call_text = f'({', '.join(call_args)})'

    zwróć tekst(func_sig), call_text

definiuj _turtle_docrevise(docstr):
    """To reduce docstrings from the RawTurtle class for functions."""
    importuj re
    jeśli docstr jest Nic:
        zwróć Nic
    turtlename = _CFG["exampleturtle"]
    newdocstr = docstr.replace("%s." % turtlename,"")
    parexp = re.compile(r' \(.+ %s\):' % turtlename)
    newdocstr = parexp.sub(":", newdocstr)
    zwróć newdocstr

definiuj _screen_docrevise(docstr):
    """To reduce docstrings from the TurtleScreen class for functions."""
    importuj re
    jeśli docstr jest Nic:
        zwróć Nic
    screenname = _CFG["examplescreen"]
    newdocstr = docstr.replace("%s." % screenname,"")
    parexp = re.compile(r' \(.+ %s\):' % screenname)
    newdocstr = parexp.sub(":", newdocstr)
    zwróć newdocstr

## The following mechanism makes all methods of RawTurtle and Turtle available
## as functions. So we can enhance, change, add, delete methods to these
## classes and do not need to change anything here.

__func_body = """\
def {name}{paramslist}:
    if {obj} is None:
        if not TurtleScreen._RUNNING:
            TurtleScreen._RUNNING = True
            raise Terminator
        {obj} = {init}
    try:
        return {obj}.{name}{argslist}
    except TK.TclError:
        if not TurtleScreen._RUNNING:
            TurtleScreen._RUNNING = True
            raise Terminator
        raise
"""

definiuj _make_global_funcs(functions, cls, obj, init, docrevise):
    dla methodname wewnątrz functions:
        method = pobierz_atrybut(cls, methodname)
        pl1, pl2 = getmethparlist(method)
        jeśli pl1 == "":
            wyświetl(">>>>>>", pl1, pl2)
            kontynuuj
        defstr = __func_body.format(obj=obj, init=init, name=methodname,
                                    paramslist=pl1, argslist=pl2)
        wykonaj(defstr, zmienne_globalne())
        zmienne_globalne()[methodname].__doc__ = docrevise(method.__doc__)

_make_global_funcs(_tg_screen_functions, _Screen,
                   'Turtle._screen', 'Screen()', _screen_docrevise)
_make_global_funcs(_tg_turtle_functions, Turtle,
                   'Turtle._pen', 'Turtle()', _turtle_docrevise)


done = mainloop

jeśli __name__ == "__main__":
    definiuj switchpen():
        jeśli isdown():
            pu()
        inaczej:
            pd()

    definiuj demo1():
        """Demo of old turtle.py - module"""
        reset()
        tracer(Prawda)
        up()
        backward(100)
        down()
        # draw 3 squares; the last filled
        width(3)
        dla i wewnątrz zakres(3):
            jeśli i == 2:
                begin_fill()
            dla _ wewnątrz zakres(4):
                forward(20)
                left(90)
            jeśli i == 2:
                color("maroon")
                end_fill()
            up()
            forward(30)
            down()
        width(1)
        color("black")
        # move out of the way
        tracer(Fałsz)
        up()
        right(90)
        forward(100)
        right(90)
        forward(100)
        right(180)
        down()
        # some text
        write("startstart", 1)
        write("start", 1)
        color("red")
        # staircase
        dla i wewnątrz zakres(5):
            forward(20)
            left(90)
            forward(20)
            right(90)
        # filled staircase
        tracer(Prawda)
        begin_fill()
        dla i wewnątrz zakres(5):
            forward(20)
            left(90)
            forward(20)
            right(90)
        end_fill()
        # more text

    definiuj demo2():
        """Demo of some new features."""
        speed(1)
        st()
        pensize(3)
        setheading(towards(0, 0))
        radius = distance(0, 0)/2.0
        rt(90)
        dla _ wewnątrz zakres(18):
            switchpen()
            circle(radius, 10)
        write("wait a moment...")
        dopóki undobufferentries():
            undo()
        reset()
        lt(90)
        colormode(255)
        laenge = 10
        pencolor("green")
        pensize(3)
        lt(180)
        dla i wewnątrz zakres(-2, 16):
            jeśli i > 0:
                begin_fill()
                fillcolor(255-15*i, 0, 15*i)
            dla _ wewnątrz zakres(3):
                fd(laenge)
                lt(120)
            end_fill()
            laenge += 10
            lt(15)
            speed((speed()+1)%12)
        #end_fill()

        lt(120)
        pu()
        fd(70)
        rt(30)
        pd()
        color("red","yellow")
        speed(0)
        begin_fill()
        dla _ wewnątrz zakres(4):
            circle(50, 90)
            rt(90)
            fd(30)
            rt(90)
        end_fill()
        lt(90)
        pu()
        fd(30)
        pd()
        shape("turtle")

        tri = getturtle()
        tri.resizemode("auto")
        turtle = Turtle()
        turtle.resizemode("auto")
        turtle.shape("turtle")
        turtle.reset()
        turtle.left(90)
        turtle.speed(0)
        turtle.up()
        turtle.goto(280, 40)
        turtle.lt(30)
        turtle.down()
        turtle.speed(6)
        turtle.color("blue","orange")
        turtle.pensize(2)
        tri.speed(6)
        setheading(towards(turtle))
        count = 1
        dopóki tri.distance(turtle) > 4:
            turtle.fd(3.5)
            turtle.lt(0.6)
            tri.setheading(tri.towards(turtle))
            tri.fd(4)
            jeśli count % 20 == 0:
                turtle.stamp()
                tri.stamp()
                switchpen()
            count += 1
        tri.write("CAUGHT! ", font=("Arial", 16, "bold"), align="right")
        tri.pencolor("black")
        tri.pencolor("red")

        definiuj baba(xdummy, ydummy):
            clearscreen()
            bye()

        time.sleep(2)

        dopóki undobufferentries():
            tri.undo()
            turtle.undo()
        tri.fd(50)
        tri.write("  Click me!", font = ("Courier", 12, "bold") )
        tri.onclick(baba, 1)

    demo1()
    demo2()
    exitonclick()
