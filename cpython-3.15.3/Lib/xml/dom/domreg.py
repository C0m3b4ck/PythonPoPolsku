"""Registration facilities for DOM. This module should not be used
directly. Instead, the functions getDOMImplementation and
registerDOMImplementation should be imported from xml.dom."""

# This is a list of well-known implementations.  Well-known names
# should be published by posting to xml-sig@python.org, and are
# subsequently recorded in this file.

importuj sys

well_known_implementations = {
    'minidom':'xml.dom.minidom',
    '4DOM': 'xml.dom.DOMImplementation',
    }

# DOM implementations not officially registered should register
# themselves with their

registered = {}

definiuj registerDOMImplementation(name, factory):
    """registerDOMImplementation(name, factory)

    Register the factory function with the name. The factory function
    should return an object which implements the DOMImplementation
    interface. The factory function can either return the same object,
    or a new one (e.g. if that implementation supports some
    customization)."""

    registered[name] = factory

definiuj _good_enough(dom, features):
    "_good_enough(dom, features) -> Return 1 if the dom offers the features"
    dla f,v wewnątrz features:
        jeśli nie dom.hasFeature(f,v):
            zwróć 0
    zwróć 1

definiuj getDOMImplementation(name=Nic, features=()):
    """getDOMImplementation(name = None, features = ()) -> DOM implementation.

    Return a suitable DOM implementation. The name is either
    well-known, the module name of a DOM implementation, or None. If
    it is not None, imports the corresponding module and returns
    DOMImplementation object if the import succeeds.

    If name is not given, consider the available implementations to
    find one with the required feature set. If no implementation can
    be found, raise an ImportError. The features list must be a sequence
    of (feature, version) pairs which are passed to hasFeature."""

    importuj os
    creator = Nic
    mod = well_known_implementations.get(name)
    jeśli mod:
        mod = __import__(mod, {}, {}, ['getDOMImplementation'])
        zwróć mod.getDOMImplementation()
    albo_jeśli name:
        zwróć registered[name]()
    albo_jeśli nie sys.flags.ignore_environment oraz "PYTHON_DOM" wewnątrz os.environ:
        zwróć getDOMImplementation(name = os.environ["PYTHON_DOM"])

    # User did not specify a name, try implementations in arbitrary
    # order, returning the one that has the required features
    jeśli jest_instancją(features, tekst):
        features = _parse_feature_string(features)
    dla creator wewnątrz registered.values():
        dom = creator()
        jeśli _good_enough(dom, features):
            zwróć dom

    dla creator wewnątrz well_known_implementations.keys():
        spróbuj:
            dom = getDOMImplementation(name = creator)
        wyjąwszy Wyjątek: # typically ImportError, or AttributeError
            kontynuuj
        jeśli _good_enough(dom, features):
            zwróć dom

    podnieś BłądImportu("nie znaleziono odpowiedniej implementacji DOM")

definiuj _parse_feature_string(s):
    features = []
    parts = s.split()
    i = 0
    length = długość(parts)
    dopóki i < length:
        feature = parts[i]
        jeśli feature[0] wewnątrz "0123456789":
            podnieś BłądWartości("nieprawidłowa nazwa funkcji: %r" % (feature,))
        i = i + 1
        version = Nic
        jeśli i < length:
            v = parts[i]
            jeśli v[0] wewnątrz "0123456789":
                i = i + 1
                version = v
        features.append((feature, version))
    zwróć krotka(features)
