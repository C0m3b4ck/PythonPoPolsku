# XXX TO DO:
# - popup menu
# - support partial or total redisplay
# - key bindings (instead of quick-n-dirty bindings on Canvas):
#   - up/down arrow keys to move focus around
#   - ditto for page up/down, home/end
#   - left/right arrows to expand/collapse & move out/in
# - more doc strings
# - add icons for "file", "module", "class", "method"; better "python" icon
# - callback for selection???
# - multiple-item selection
# - tooltips
# - redo geometry without magic numbers
# - keep track of object ids to allow more careful cleaning
# - optimize tree redraw after expand of subnode

importuj os

od tkinter importuj *
od tkinter.ttk importuj Frame, Scrollbar

od idlelib.config importuj idleConf
od idlelib.util importuj bind_wheel, wheel_event
od idlelib importuj zoomheight

ICONDIR = "Icons"

# Look for Icons subdirectory in the same directory as this module
spróbuj:
    _icondir = os.path.join(os.path.dirname(__file__), ICONDIR)
wyjąwszy BłądNazwy:
    _icondir = ICONDIR
jeśli os.path.isdir(_icondir):
    ICONDIR = _icondir
albo_jeśli nie os.path.isdir(ICONDIR):
    podnieś BłądWykonania(f"can't find icon directory ({ICONDIR!r})")

definiuj listicons(icondir=ICONDIR):
    """Utility to display the available icons."""
    root = Tk()
    importuj glob
    list = glob.glob(os.path.join(glob.escape(icondir), "*.gif"))
    list.sort()
    images = []
    row = column = 0
    dla file wewnątrz list:
        name = os.path.splitext(os.path.basename(file))[0]
        image = PhotoImage(file=file, master=root)
        images.append(image)
        label = Label(root, image=image, bd=1, relief="raised")
        label.grid(row=row, column=column)
        label = Label(root, text=name)
        label.grid(row=row+1, column=column)
        column = column + 1
        jeśli column >= 10:
            row = row+2
            column = 0
    root.images = images


klasa TreeNode:

    dy = 0

    definiuj __init__(self, canvas, parent, item):
        self.canvas = canvas
        self.parent = parent
        self.item = item
        self.state = 'collapsed'
        self.selected = Fałsz
        self.children = []
        self.x = self.y = Nic
        self.iconimages = {} # cache of PhotoImage instances for icons

    definiuj destroy(self):
        dla c wewnątrz self.children[:]:
            self.children.remove(c)
            c.destroy()
        self.parent = Nic

    definiuj geticonimage(self, name):
        spróbuj:
            zwróć self.iconimages[name]
        wyjąwszy BłądKlucza:
            pomiń
        file, ext = os.path.splitext(name)
        ext = ext albo ".gif"
        fullname = os.path.join(ICONDIR, file + ext)
        image = PhotoImage(master=self.canvas, file=fullname)
        self.iconimages[name] = image
        zwróć image

    definiuj select(self, event=Nic):
        jeśli self.selected:
            zwróć
        self.deselectall()
        self.selected = Prawda
        self.canvas.delete(self.image_id)
        self.drawicon()
        self.drawtext()

    definiuj deselect(self, event=Nic):
        jeśli nie self.selected:
            zwróć
        self.selected = Fałsz
        self.canvas.delete(self.image_id)
        self.drawicon()
        self.drawtext()

    definiuj deselectall(self):
        jeśli self.parent:
            self.parent.deselectall()
        inaczej:
            self.deselecttree()

    definiuj deselecttree(self):
        jeśli self.selected:
            self.deselect()
        dla child wewnątrz self.children:
            child.deselecttree()

    definiuj flip(self, event=Nic):
        jeśli self.state == 'expanded':
            self.collapse()
        inaczej:
            self.expand()
        self.item.OnDoubleClick()
        zwróć "break"

    definiuj expand(self, event=Nic):
        jeśli nie self.item._IsExpandable():
            zwróć
        jeśli self.state != 'expanded':
            self.state = 'expanded'
            self.update()
            self.view()

    definiuj collapse(self, event=Nic):
        jeśli self.state != 'collapsed':
            self.state = 'collapsed'
            self.update()

    definiuj view(self):
        top = self.y - 2
        bottom = self.lastvisiblechild().y + 17
        height = bottom - top
        visible_top = self.canvas.canvasy(0)
        visible_height = self.canvas.winfo_height()
        visible_bottom = self.canvas.canvasy(visible_height)
        jeśli visible_top <= top oraz bottom <= visible_bottom:
            zwróć
        x0, y0, x1, y1 = self.canvas._getints(self.canvas['scrollregion'])
        jeśli top >= visible_top oraz height <= visible_height:
            fraction = top + height - visible_height
        inaczej:
            fraction = top
        fraction = liczba_zmiennoprzecinkowa(fraction) / y1
        self.canvas.yview_moveto(fraction)

    definiuj lastvisiblechild(self):
        jeśli self.children oraz self.state == 'expanded':
            zwróć self.children[-1].lastvisiblechild()
        inaczej:
            zwróć self

    definiuj update(self):
        jeśli self.parent:
            self.parent.update()
        inaczej:
            oldcursor = self.canvas['cursor']
            self.canvas['cursor'] = "watch"
            self.canvas.update()
            self.canvas.delete(ALL)     # XXX could be more subtle
            self.draw(7, 2)
            x0, y0, x1, y1 = self.canvas.bbox(ALL)
            self.canvas.configure(scrollregion=(0, 0, x1, y1))
            self.canvas['cursor'] = oldcursor

    definiuj draw(self, x, y):
        # XXX This hard-codes too many geometry constants!
        self.x, self.y = x, y
        self.drawicon()
        self.drawtext()
        jeśli self.state != 'expanded':
            zwróć y + TreeNode.dy
        # draw children
        jeśli nie self.children:
            sublist = self.item._GetSubList()
            jeśli nie sublist:
                # _IsExpandable() was mistaken; that's allowed
                zwróć y + TreeNode.dy
            dla item wewnątrz sublist:
                child = self.__class__(self.canvas, self, item)
                self.children.append(child)
        cx = x+20
        cy = y + TreeNode.dy
        cylast = 0
        dla child wewnątrz self.children:
            cylast = cy
            self.canvas.create_line(x+9, cy+7, cx, cy+7, fill="gray50")
            cy = child.draw(cx, cy)
            jeśli child.item._IsExpandable():
                jeśli child.state == 'expanded':
                    iconname = "minusnode"
                    callback = child.collapse
                inaczej:
                    iconname = "plusnode"
                    callback = child.expand
                image = self.geticonimage(iconname)
                id = self.canvas.create_image(x+9, cylast+7, image=image)
                # XXX This leaks bindings until canvas is deleted:
                self.canvas.tag_bind(id, "<1>", callback)
                self.canvas.tag_bind(id, "<Double-1>", lambda x: Nic)
        id = self.canvas.create_line(x+9, y+10, x+9, cylast+7,
            ##stipple="gray50",     # XXX Seems broken in Tk 8.0.x
            fill="gray50")
        self.canvas.tag_lower(id) # XXX .lower(id) before Python 1.5.2
        zwróć cy

    definiuj drawicon(self):
        jeśli self.selected:
            imagename = (self.item.GetSelectedIconName() albo
                         self.item.GetIconName() albo
                         "openfolder")
        inaczej:
            imagename = self.item.GetIconName() albo "folder"
        image = self.geticonimage(imagename)
        id = self.canvas.create_image(self.x, self.y, anchor="nw", image=image)
        self.image_id = id
        self.canvas.tag_bind(id, "<1>", self.select)
        self.canvas.tag_bind(id, "<Double-1>", self.flip)

    definiuj drawtext(self):
        textx = self.x+20-1
        texty = self.y-4
        labeltext = self.item.GetLabelText()
        jeśli labeltext:
            id = self.canvas.create_text(textx, texty, anchor="nw",
                                         text=labeltext)
            self.canvas.tag_bind(id, "<1>", self.select)
            self.canvas.tag_bind(id, "<Double-1>", self.flip)
            x0, y0, x1, y1 = self.canvas.bbox(id)
            textx = maksimum(x1, 200) + 10
        text = self.item.GetText() albo "<no text>"
        spróbuj:
            self.entry
        wyjąwszy BłądAtrybutu:
            pomiń
        inaczej:
            self.edit_finish()
        spróbuj:
            self.label
        wyjąwszy BłądAtrybutu:
            # padding carefully selected (on Windows) to match Entry widget:
            self.label = Label(self.canvas, text=text, bd=0, padx=2, pady=2)
        theme = idleConf.CurrentTheme()
        jeśli self.selected:
            self.label.configure(idleConf.GetHighlight(theme, 'hilite'))
        inaczej:
            self.label.configure(idleConf.GetHighlight(theme, 'normal'))
        id = self.canvas.create_window(textx, texty,
                                       anchor="nw", window=self.label)
        self.label.bind("<1>", self.select_or_edit)
        self.label.bind("<Double-1>", self.flip)
        bind_wheel(self.label, lambda e: wheel_event(e, self.canvas))
        self.text_id = id
        jeśli TreeNode.dy == 0:
            # The first row doesn't matter what the dy is, just measure its
            # size to get the value of the subsequent dy
            coords = self.canvas.bbox(id)
            TreeNode.dy = maksimum(20, coords[3] - coords[1] - 3)

    definiuj select_or_edit(self, event=Nic):
        jeśli self.selected oraz self.item.IsEditable():
            self.edit(event)
        inaczej:
            self.select(event)

    definiuj edit(self, event=Nic):
        self.entry = Entry(self.label, bd=0, highlightthickness=1, width=0)
        self.entry.insert(0, self.label['text'])
        self.entry.selection_range(0, END)
        self.entry.pack(ipadx=5)
        self.entry.focus_set()
        self.entry.bind("<Return>", self.edit_finish)
        self.entry.bind("<Escape>", self.edit_cancel)

    definiuj edit_finish(self, event=Nic):
        spróbuj:
            entry = self.entry
            usuń self.entry
        wyjąwszy BłądAtrybutu:
            zwróć
        text = entry.get()
        entry.destroy()
        jeśli text oraz text != self.item.GetText():
            self.item.SetText(text)
        text = self.item.GetText()
        self.label['text'] = text
        self.drawtext()
        self.canvas.focus_set()

    definiuj edit_cancel(self, event=Nic):
        spróbuj:
            entry = self.entry
            usuń self.entry
        wyjąwszy BłądAtrybutu:
            zwróć
        entry.destroy()
        self.drawtext()
        self.canvas.focus_set()


klasa TreeItem:

    """Abstract class representing tree items.

    Methods should typically be overridden, otherwise a default action
    is used.

    """

    definiuj __init__(self):
        """Constructor.  Do whatever you need to do."""

    definiuj GetText(self):
        """Return text string to display."""

    definiuj GetLabelText(self):
        """Return label text string to display in front of text (if any)."""

    expandable = Nic

    definiuj _IsExpandable(self):
        """Do not override!  Called by TreeNode."""
        jeśli self.expandable jest Nic:
            self.expandable = self.IsExpandable()
        zwróć self.expandable

    definiuj IsExpandable(self):
        """Return whether there are subitems."""
        zwróć 1

    definiuj _GetSubList(self):
        """Do not override!  Called by TreeNode."""
        jeśli nie self.IsExpandable():
            zwróć []
        sublist = self.GetSubList()
        jeśli nie sublist:
            self.expandable = 0
        zwróć sublist

    definiuj IsEditable(self):
        """Return whether the item's text may be edited."""

    definiuj SetText(self, text):
        """Change the item's text (if it is editable)."""

    definiuj GetIconName(self):
        """Return name of icon to be displayed normally."""

    definiuj GetSelectedIconName(self):
        """Return name of icon to be displayed when selected."""

    definiuj GetSubList(self):
        """Return list of items forming sublist."""

    definiuj OnDoubleClick(self):
        """Called on a double-click on the item."""


# Example application

klasa FileTreeItem(TreeItem):

    """Example TreeItem subclass -- browse the file system."""

    definiuj __init__(self, path):
        self.path = path

    definiuj GetText(self):
        zwróć os.path.basename(self.path) albo self.path

    definiuj IsEditable(self):
        zwróć os.path.basename(self.path) != ""

    definiuj SetText(self, text):
        newpath = os.path.dirname(self.path)
        newpath = os.path.join(newpath, text)
        jeśli os.path.dirname(newpath) != os.path.dirname(self.path):
            zwróć
        spróbuj:
            os.rename(self.path, newpath)
            self.path = newpath
        wyjąwszy BłądSystemuOperacyjnego:
            pomiń

    definiuj GetIconName(self):
        jeśli nie self.IsExpandable():
            zwróć "python" # XXX wish there was a "file" icon

    definiuj IsExpandable(self):
        zwróć os.path.isdir(self.path)

    definiuj GetSubList(self):
        spróbuj:
            names = os.listdir(self.path)
        wyjąwszy BłądSystemuOperacyjnego:
            zwróć []
        names.sort(key = os.path.normcase)
        sublist = []
        dla name wewnątrz names:
            item = FileTreeItem(os.path.join(self.path, name))
            sublist.append(item)
        zwróć sublist


# A canvas widget with scroll bars and some useful bindings

klasa ScrolledCanvas:

    definiuj __init__(self, master, **opts):
        jeśli 'yscrollincrement' nie wewnątrz opts:
            opts['yscrollincrement'] = 17
        self.master = master
        self.frame = Frame(master)
        self.frame.rowconfigure(0, weight=1)
        self.frame.columnconfigure(0, weight=1)
        self.canvas = Canvas(self.frame, **opts)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.vbar = Scrollbar(self.frame, name="vbar")
        self.vbar.grid(row=0, column=1, sticky="nse")
        self.hbar = Scrollbar(self.frame, name="hbar", orient="horizontal")
        self.hbar.grid(row=1, column=0, sticky="ews")
        self.canvas['yscrollcommand'] = self.vbar.set
        self.vbar['command'] = self.canvas.yview
        self.canvas['xscrollcommand'] = self.hbar.set
        self.hbar['command'] = self.canvas.xview
        self.canvas.bind("<Key-Prior>", self.page_up)
        self.canvas.bind("<Key-Next>", self.page_down)
        self.canvas.bind("<Key-Up>", self.unit_up)
        self.canvas.bind("<Key-Down>", self.unit_down)
        bind_wheel(self.canvas, wheel_event)
        #if isinstance(master, Toplevel) or isinstance(master, Tk):
        self.canvas.bind("<Alt-Key-2>", self.zoom_height)
        self.canvas.focus_set()
    definiuj page_up(self, event):
        self.canvas.yview_scroll(-1, "page")
        zwróć "break"
    definiuj page_down(self, event):
        self.canvas.yview_scroll(1, "page")
        zwróć "break"
    definiuj unit_up(self, event):
        self.canvas.yview_scroll(-1, "unit")
        zwróć "break"
    definiuj unit_down(self, event):
        self.canvas.yview_scroll(1, "unit")
        zwróć "break"
    definiuj zoom_height(self, event):
        zoomheight.zoom_height(self.master)
        zwróć "break"


definiuj _tree_widget(parent):  # htest #
    top = Toplevel(parent)
    x, y = przekształć(liczba_całkowita, parent.geometry().split('+')[1:])
    top.geometry("+%d+%d" % (x+50, y+175))
    sc = ScrolledCanvas(top, bg="white", highlightthickness=0, takefocus=1)
    sc.frame.pack(expand=1, fill="both", side=LEFT)
    item = FileTreeItem(ICONDIR)
    node = TreeNode(sc.canvas, Nic, item)
    node.expand()


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_tree', verbosity=2, exit=Fałsz)

    od idlelib.idle_test.htest importuj run
    run(_tree_widget)
