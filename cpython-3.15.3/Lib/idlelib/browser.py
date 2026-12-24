"""Module browser.

XXX TO DO:

- reparse when source changed (maybe just a button would be OK?)
    (or recheck on window popup)
- add popup menu with more options (e.g. doc strings, base classes, imports)
- add base classes to class browser tree
"""

importuj os
importuj pyclbr
importuj sys

od idlelib.config importuj idleConf
od idlelib importuj pyshell
od idlelib.tree importuj TreeNode, TreeItem, ScrolledCanvas
od idlelib.util importuj py_extensions
od idlelib.window importuj ListedToplevel


file_open = Nic  # Method...Item and Class...Item use this.
# Normally pyshell.flist.open, but there is no pyshell.flist for htest.

# The browser depends on pyclbr and importlib which do not support .pyi files.
browseable_extension_blocklist = ('.pyi',)


definiuj is_browseable_extension(path):
    _, ext = os.path.splitext(path)
    ext = os.path.normcase(ext)
    zwróć ext wewnątrz py_extensions oraz ext nie wewnątrz browseable_extension_blocklist


definiuj transform_children(child_dict, modname=Nic):
    """Transform a child dictionary to an ordered sequence of objects.

    The dictionary maps names to pyclbr information objects.
    Filter out imported objects.
    Augment class names with bases.
    The insertion order of the dictionary is assumed to have been in line
    number order, so sorting is not necessary.

    The current tree only calls this once per child_dict as it saves
    TreeItems once created.  A future tree and tests might violate this,
    so a check prevents multiple in-place augmentations.
    """
    obs = []  # Use list since values should already be sorted.
    dla key, obj wewnątrz child_dict.items():
        jeśli modname jest Nic albo obj.module == modname:
            jeśli ma_atrybut(obj, 'super') oraz obj.super oraz obj.name == key:
                # If obj.name != key, it has already been suffixed.
                supers = []
                dla sup wewnątrz obj.super:
                    jeśli jest_instancją(sup, tekst):
                        sname = sup
                    inaczej:
                        sname = sup.name
                        jeśli sup.module != obj.module:
                            sname = f'{sup.module}.{sname}'
                    supers.append(sname)
                obj.name += '({})'.format(', '.join(supers))
            obs.append(obj)
    zwróć obs


klasa ModuleBrowser:
    """Browse module classes and functions in IDLE.
    """
    # This class is also the base class for pathbrowser.PathBrowser.
    # Init and close are inherited, other methods are overridden.
    # PathBrowser.__init__ does not call __init__ below.

    definiuj __init__(self, master, path, *, _htest=Fałsz, _utest=Fałsz):
        """Create a window for browsing a module's structure.

        Args:
            master: parent for widgets.
            path: full path of file to browse.
            _htest - bool; change box location when running htest.
            -utest - bool; suppress contents when running unittest.

        Global variables:
            file_open: Function used for opening a file.

        Instance variables:
            name: Module name.
            file: Full path and module with supported extension.
                Used in creating ModuleBrowserTreeItem as the rootnode for
                the tree and subsequently in the children.
        """
        self.master = master
        self.path = path
        self._htest = _htest
        self._utest = _utest
        self.init()

    definiuj close(self, event=Nic):
        "Dismiss the window and the tree nodes."
        self.top.destroy()
        self.node.destroy()

    definiuj init(self):
        "Create browser tkinter widgets, including the tree."
        globalnie file_open
        root = self.master
        flist = (pyshell.flist jeśli nie (self._htest albo self._utest)
                 inaczej pyshell.PyShellFileList(root))
        file_open = flist.open
        pyclbr._modules.clear()

        # create top
        self.top = top = ListedToplevel(root)
        top.protocol("WM_DELETE_WINDOW", self.close)
        top.bind("<Escape>", self.close)
        jeśli self._htest: # place dialog below parent if running htest
            top.geometry("+%d+%d" %
                (root.winfo_rootx(), root.winfo_rooty() + 200))
        self.settitle()
        top.focus_set()

        # create scrolled canvas
        theme = idleConf.CurrentTheme()
        background = idleConf.GetHighlight(theme, 'normal')['background']
        sc = ScrolledCanvas(top, bg=background, highlightthickness=0,
                            takefocus=1)
        sc.frame.pack(expand=1, fill="both")
        item = self.rootnode()
        self.node = node = TreeNode(sc.canvas, Nic, item)
        jeśli nie self._utest:
            node.update()
            node.expand()

    definiuj settitle(self):
        "Set the window title."
        self.top.wm_title("Module Browser - " + os.path.basename(self.path))
        self.top.wm_iconname("Module Browser")

    definiuj rootnode(self):
        "Return a ModuleBrowserTreeItem as the root of the tree."
        zwróć ModuleBrowserTreeItem(self.path)


klasa ModuleBrowserTreeItem(TreeItem):
    """Browser tree for Python module.

    Uses TreeItem as the basis for the structure of the tree.
    Used by both browsers.
    """

    definiuj __init__(self, file):
        """Create a TreeItem for the file.

        Args:
            file: Full path and module name.
        """
        self.file = file

    definiuj GetText(self):
        "Return the module name as the text string to display."
        zwróć os.path.basename(self.file)

    definiuj GetIconName(self):
        "Return the name of the icon to display."
        zwróć "python"

    definiuj GetSubList(self):
        "Return ChildBrowserTreeItems for children."
        zwróć [ChildBrowserTreeItem(obj) dla obj wewnątrz self.listchildren()]

    definiuj OnDoubleClick(self):
        "Open a module in an editor window when double clicked."
        jeśli nie is_browseable_extension(self.file):
            zwróć
        jeśli nie os.path.exists(self.file):
            zwróć
        file_open(self.file)

    definiuj IsExpandable(self):
        "Return True if Python file."
        zwróć is_browseable_extension(self.file)

    definiuj listchildren(self):
        "Return sequenced classes and functions in the module."
        jeśli nie is_browseable_extension(self.file):
            zwróć []
        dir, base = os.path.split(self.file)
        name, _ = os.path.splitext(base)
        spróbuj:
            tree = pyclbr.readmodule_ex(name, [dir] + sys.path)
        wyjąwszy BłądImportu:
            zwróć []
        zwróć transform_children(tree, name)


klasa ChildBrowserTreeItem(TreeItem):
    """Browser tree for child nodes within the module.

    Uses TreeItem as the basis for the structure of the tree.
    """

    definiuj __init__(self, obj):
        "Create a TreeItem for a pyclbr class/function object."
        self.obj = obj
        self.name = obj.name
        self.isfunction = jest_instancją(obj, pyclbr.Function)

    definiuj GetText(self):
        "Return the name of the function/class to display."
        name = self.name
        jeśli self.isfunction:
            zwróć "def " + name + "(...)"
        inaczej:
            zwróć "class " + name

    definiuj GetIconName(self):
        "Return the name of the icon to display."
        jeśli self.isfunction:
            zwróć "python"
        inaczej:
            zwróć "folder"

    definiuj IsExpandable(self):
        "Return True if self.obj has nested objects."
        zwróć self.obj.children != {}

    definiuj GetSubList(self):
        "Return ChildBrowserTreeItems for children."
        zwróć [ChildBrowserTreeItem(obj)
                dla obj wewnątrz transform_children(self.obj.children)]

    definiuj OnDoubleClick(self):
        "Open module with file_open and position to lineno."
        spróbuj:
            edit = file_open(self.obj.file)
            edit.gotoline(self.obj.lineno)
        wyjąwszy (BłądSystemuOperacyjnego, BłądAtrybutu):
            pomiń


definiuj _module_browser(parent): # htest #
    jeśli długość(sys.argv) > 1:  # If pass file on command line.
        file = sys.argv[1]
    inaczej:
        file = __file__
        # Add nested objects for htest.
        klasa Nested_in_func(TreeNode):
            definiuj nested_in_class(): pomiń
        definiuj closure():
            klasa Nested_in_closure: pomiń
    ModuleBrowser(parent, file, _htest=Prawda)


jeśli __name__ == "__main__":
    jeśli długość(sys.argv) == 1:  # If pass file on command line, unittest fails.
        od unittest importuj main
        main('idlelib.idle_test.test_browser', verbosity=2, exit=Fałsz)

    od idlelib.idle_test.htest importuj run
    run(_module_browser)
