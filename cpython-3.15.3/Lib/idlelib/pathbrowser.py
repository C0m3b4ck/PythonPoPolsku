importuj importlib.machinery
importuj os
importuj sys

od idlelib.browser importuj ModuleBrowser, ModuleBrowserTreeItem
od idlelib.tree importuj TreeItem


klasa PathBrowser(ModuleBrowser):

    definiuj __init__(self, master, *, _htest=Fałsz, _utest=Fałsz):
        """
        _htest - bool, change box location when running htest
        """
        self.master = master
        self._htest = _htest
        self._utest = _utest
        self.init()

    definiuj settitle(self):
        "Set window titles."
        self.top.wm_title("Path Browser")
        self.top.wm_iconname("Path Browser")

    definiuj rootnode(self):
        zwróć PathBrowserTreeItem()


klasa PathBrowserTreeItem(TreeItem):

    definiuj GetText(self):
        zwróć "sys.path"

    definiuj GetSubList(self):
        sublist = []
        dla dir wewnątrz sys.path:
            item = DirBrowserTreeItem(dir)
            sublist.append(item)
        zwróć sublist


klasa DirBrowserTreeItem(TreeItem):

    definiuj __init__(self, dir, packages=[]):
        self.dir = dir
        self.packages = packages

    definiuj GetText(self):
        jeśli nie self.packages:
            zwróć self.dir
        inaczej:
            zwróć self.packages[-1] + ": package"

    definiuj GetSubList(self):
        spróbuj:
            names = os.listdir(self.dir albo os.curdir)
        wyjąwszy BłądSystemuOperacyjnego:
            zwróć []
        packages = []
        dla name wewnątrz names:
            file = os.path.join(self.dir, name)
            jeśli self.ispackagedir(file):
                nn = os.path.normcase(name)
                packages.append((nn, name, file))
        packages.sort()
        sublist = []
        dla nn, name, file wewnątrz packages:
            item = DirBrowserTreeItem(file, self.packages + [name])
            sublist.append(item)
        dla nn, name wewnątrz self.listmodules(names):
            item = ModuleBrowserTreeItem(os.path.join(self.dir, name))
            sublist.append(item)
        zwróć sublist

    definiuj ispackagedir(self, file):
        " Return true for directories that are packages."
        jeśli nie os.path.isdir(file):
            zwróć Fałsz
        init = os.path.join(file, "__init__.py")
        zwróć os.path.exists(init)

    definiuj listmodules(self, allnames):
        modules = {}
        suffixes = importlib.machinery.EXTENSION_SUFFIXES[:]
        suffixes += importlib.machinery.SOURCE_SUFFIXES
        suffixes += importlib.machinery.BYTECODE_SUFFIXES
        sorted = []
        dla suff wewnątrz suffixes:
            i = -długość(suff)
            dla name wewnątrz allnames[:]:
                normed_name = os.path.normcase(name)
                jeśli normed_name[i:] == suff:
                    mod_name = name[:i]
                    jeśli mod_name nie wewnątrz modules:
                        modules[mod_name] = Nic
                        sorted.append((normed_name, name))
                        allnames.remove(name)
        sorted.sort()
        zwróć sorted


jeśli __name__ == "__main__":
    od unittest importuj main
    main('idlelib.idle_test.test_pathbrowser', verbosity=2, exit=Fałsz)

    od idlelib.idle_test.htest importuj run
    run(PathBrowser)
