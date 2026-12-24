"""Parse a Python module and describe its classes and functions.

Parse enough of a Python file to recognize imports and class and
function definitions, and to find out the superclasses of a class.

The interface consists of a single function:
    readmodule_ex(module, path=None)
where module is the name of a Python module, and path is an optional
list of directories where the module is to be searched.  If present,
path is prepended to the system search path sys.path.  The return value
is a dictionary.  The keys of the dictionary are the names of the
classes and functions defined in the module (including classes that are
defined via the from XXX import YYY construct).  The values are
instances of classes Class and Function.  One special key/value pair is
present for packages: the key '__path__' has a list as its value which
contains the package search path.

Classes and Functions have a common superclass: _Object.  Every instance
has the following attributes:
    module  -- name of the module;
    name    -- name of the object;
    file    -- file in which the object is defined;
    lineno  -- line in the file where the object's definition starts;
    end_lineno -- line in the file where the object's definition ends;
    parent  -- parent of this object, if any;
    children -- nested objects contained in this object.
The 'children' attribute is a dictionary mapping names to objects.

Instances of Function describe functions with the attributes from _Object,
plus the following:
    is_async -- if a function is defined with an 'async' prefix

Instances of Class describe classes with the attributes from _Object,
plus the following:
    super   -- list of super classes (Class instances if possible);
    methods -- mapping of method names to beginning line numbers.
If the name of a super class is not recognized, the corresponding
entry in the list of super classes is not a class instance but a
string giving the name of the super class.  Since import statements
are recognized and imported modules are scanned as well, this
shouldn't happen often.
"""

importuj ast
importuj sys
importuj importlib.util

__all__ = ["readmodule", "readmodule_ex", "Class", "Function"]

_modules = {}  # Initialize cache of modules we've seen.


klasa _Object:
    "Information about Python class or function."
    definiuj __init__(self, module, name, file, lineno, end_lineno, parent):
        self.module = module
        self.name = name
        self.file = file
        self.lineno = lineno
        self.end_lineno = end_lineno
        self.parent = parent
        self.children = {}
        jeśli parent jest nie Nic:
            parent.children[name] = self


# Odd Function and Class signatures are for back-compatibility.
klasa Function(_Object):
    "Information about a Python function, including methods."
    definiuj __init__(self, module, name, file, lineno,
                 parent=Nic, is_async=Fałsz, *, end_lineno=Nic):
        nadklasa().__init__(module, name, file, lineno, end_lineno, parent)
        self.is_async = is_async
        jeśli jest_instancją(parent, Class):
            parent.methods[name] = lineno


klasa Class(_Object):
    "Information about a Python class."
    definiuj __init__(self, module, name, super_, file, lineno,
                 parent=Nic, *, end_lineno=Nic):
        nadklasa().__init__(module, name, file, lineno, end_lineno, parent)
        self.super = super_ albo []
        self.methods = {}


# These 2 functions are used in these tests
# Lib/test/test_pyclbr, Lib/idlelib/idle_test/test_browser.py
definiuj _nest_function(ob, func_name, lineno, end_lineno, is_async=Fałsz):
    "Return a Function after nesting within ob."
    zwróć Function(ob.module, func_name, ob.file, lineno,
                    parent=ob, is_async=is_async, end_lineno=end_lineno)

definiuj _nest_class(ob, class_name, lineno, end_lineno, super=Nic):
    "Return a Class after nesting within ob."
    zwróć Class(ob.module, class_name, super, ob.file, lineno,
                 parent=ob, end_lineno=end_lineno)


definiuj readmodule(module, path=Nic):
    """Return Class objects for the top-level classes in module.

    This is the original interface, before Functions were added.
    """

    res = {}
    dla key, value wewnątrz _readmodule(module, path albo []).items():
        jeśli jest_instancją(value, Class):
            res[key] = value
    zwróć res

definiuj readmodule_ex(module, path=Nic):
    """Return a dictionary with all functions and classes in module.

    Search for module in PATH + sys.path.
    If possible, include imported superclasses.
    Do this by reading source, without importing (and executing) it.
    """
    zwróć _readmodule(module, path albo [])


definiuj _readmodule(module, path, inpackage=Nic):
    """Do the hard work for readmodule[_ex].

    If inpackage is given, it must be the dotted name of the package in
    which we are searching for a submodule, and then PATH must be the
    package search path; otherwise, we are searching for a top-level
    module, and path is combined with sys.path.
    """
    # Compute the full module name (prepending inpackage if set).
    jeśli inpackage jest nie Nic:
        fullmodule = "%s.%s" % (inpackage, module)
    inaczej:
        fullmodule = module

    # Check in the cache.
    jeśli fullmodule wewnątrz _modules:
        zwróć _modules[fullmodule]

    # Initialize the dict for this module's contents.
    tree = {}

    # Check if it is a built-in module; we don't do much for these.
    jeśli module wewnątrz sys.builtin_module_names oraz inpackage jest Nic:
        _modules[module] = tree
        zwróć tree

    # Check for a dotted module name.
    i = module.rfind('.')
    jeśli i >= 0:
        package = module[:i]
        submodule = module[i+1:]
        parent = _readmodule(package, path, inpackage)
        jeśli inpackage jest nie Nic:
            package = "%s.%s" % (inpackage, package)
        jeśli nie '__path__' wewnątrz parent:
            podnieś BłądImportu('Brak pakietu o nazwie {}'.format(package))
        zwróć _readmodule(submodule, parent['__path__'], package)

    # Search the path for the module.
    jeśli inpackage jest nie Nic:
        search_path = path
    inaczej:
        search_path = path + sys.path
    spec = importlib.util._find_spec_from_path(fullmodule, search_path)
    jeśli spec jest Nic:
        podnieś NieZnalezionoModułu(f"brak modułu o nazwie {fullmodule!r}", name=fullmodule)
    _modules[fullmodule] = tree
    # Is module a package?
    jeśli spec.submodule_search_locations jest nie Nic:
        tree['__path__'] = spec.submodule_search_locations
    spróbuj:
        source = spec.loader.get_source(fullmodule)
    wyjąwszy (BłądAtrybutu, BłądImportu):
        # If module is not Python source, we cannot do anything.
        zwróć tree
    inaczej:
        jeśli source jest Nic:
            zwróć tree

    fname = spec.loader.get_filename(fullmodule)
    zwróć _create_tree(fullmodule, path, fname, source, tree, inpackage)


klasa _ModuleBrowser(ast.NodeVisitor):
    definiuj __init__(self, module, path, file, tree, inpackage):
        self.path = path
        self.tree = tree
        self.file = file
        self.module = module
        self.inpackage = inpackage
        self.stack = []

    definiuj visit_ClassDef(self, node):
        bases = []
        dla base wewnątrz node.bases:
            name = ast.unparse(base)
            jeśli name wewnątrz self.tree:
                # We know this super class.
                bases.append(self.tree[name])
            albo_jeśli długość(names := name.split(".")) > 1:
                # Super class form is module.class:
                # look in module for class.
                *_, module, class_ = names
                jeśli module wewnątrz _modules:
                    bases.append(_modules[module].get(class_, name))
            inaczej:
                bases.append(name)

        parent = self.stack[-1] jeśli self.stack inaczej Nic
        class_ = Class(self.module, node.name, bases, self.file, node.lineno,
                       parent=parent, end_lineno=node.end_lineno)
        jeśli parent jest Nic:
            self.tree[node.name] = class_
        self.stack.append(class_)
        self.generic_visit(node)
        self.stack.pop()

    definiuj visit_FunctionDef(self, node, *, is_async=Fałsz):
        parent = self.stack[-1] jeśli self.stack inaczej Nic
        function = Function(self.module, node.name, self.file, node.lineno,
                            parent, is_async, end_lineno=node.end_lineno)
        jeśli parent jest Nic:
            self.tree[node.name] = function
        self.stack.append(function)
        self.generic_visit(node)
        self.stack.pop()

    definiuj visit_AsyncFunctionDef(self, node):
        self.visit_FunctionDef(node, is_async=Prawda)

    definiuj visit_Import(self, node):
        jeśli node.col_offset != 0:
            zwróć

        dla module wewnątrz node.names:
            spróbuj:
                spróbuj:
                    _readmodule(module.name, self.path, self.inpackage)
                wyjąwszy BłądImportu:
                    _readmodule(module.name, [])
            wyjąwszy (BłądImportu, BłądSkładni):
                # If we can't find or parse the imported module,
                # too bad -- don't die here.
                kontynuuj

    definiuj visit_ImportFrom(self, node):
        jeśli node.col_offset != 0:
            zwróć
        spróbuj:
            module = "." * node.level
            jeśli node.module:
                module += node.module
            module = _readmodule(module, self.path, self.inpackage)
        wyjąwszy (BłądImportu, BłądSkładni):
            zwróć

        dla name wewnątrz node.names:
            jeśli name.name wewnątrz module:
                self.tree[name.asname albo name.name] = module[name.name]
            albo_jeśli name.name == "*":
                dla import_name, import_value wewnątrz module.items():
                    jeśli import_name.startswith("_"):
                        kontynuuj
                    self.tree[import_name] = import_value


definiuj _create_tree(fullmodule, path, fname, source, tree, inpackage):
    mbrowser = _ModuleBrowser(fullmodule, path, fname, tree, inpackage)
    mbrowser.visit(ast.parse(source))
    zwróć mbrowser.tree


definiuj _main():
    "Print module output (default this file) for quick visual check."
    importuj os
    spróbuj:
        mod = sys.argv[1]
    wyjąwszy:
        mod = __file__
    jeśli os.path.exists(mod):
        path = [os.path.dirname(mod)]
        mod = os.path.basename(mod)
        jeśli mod.lower().endswith(".py"):
            mod = mod[:-3]
    inaczej:
        path = []
    tree = readmodule_ex(mod, path)
    lineno_key = lambda a: pobierz_atrybut(a, 'lineno', 0)
    objs = posortuj(tree.values(), key=lineno_key, reverse=Prawda)
    indent_level = 2
    dopóki objs:
        obj = objs.pop()
        jeśli jest_instancją(obj, lista):
            # Value is a __path__ key.
            kontynuuj
        jeśli nie ma_atrybut(obj, 'indent'):
            obj.indent = 0

        jeśli jest_instancją(obj, _Object):
            new_objs = posortuj(obj.children.values(),
                              key=lineno_key, reverse=Prawda)
            dla ob wewnątrz new_objs:
                ob.indent = obj.indent + indent_level
            objs.extend(new_objs)
        jeśli jest_instancją(obj, Class):
            wyświetl("{}class {} {} {}"
                  .format(' ' * obj.indent, obj.name, obj.super, obj.lineno))
        albo_jeśli jest_instancją(obj, Function):
            wyświetl("{}def {} {}".format(' ' * obj.indent, obj.name, obj.lineno))

jeśli __name__ == "__main__":
    _main()
