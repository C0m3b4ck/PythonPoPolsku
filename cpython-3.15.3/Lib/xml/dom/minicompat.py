"""Python version compatibility support for minidom.

This module contains internal implementation details and
should not be imported; use xml.dom.minidom instead.
"""

# This module should only be imported using "import *".
#
# The following names are defined:
#
#   NodeList      -- lightest possible NodeList implementation
#
#   EmptyNodeList -- lightest possible NodeList that is guaranteed to
#                    remain empty (immutable)
#
#   StringTypes   -- tuple of defined string types
#
#   defproperty   -- function used in conjunction with GetattrMagic;
#                    using these together is needed to make them work
#                    as efficiently as possible in both Python 2.2+
#                    and older versions.  For example:
#
#                        class MyClass(GetattrMagic):
#                            def _get_myattr(self):
#                                return something
#
#                        defproperty(MyClass, "myattr",
#                                    "return some value")
#
#                    For Python 2.2 and newer, this will construct a
#                    property object on the class, which avoids
#                    needing to override __getattr__().  It will only
#                    work for read-only attributes.
#
#                    For older versions of Python, inheriting from
#                    GetattrMagic will use the traditional
#                    __getattr__() hackery to achieve the same effect,
#                    but less efficiently.
#
#                    defproperty() should be used for each version of
#                    the relevant _get_<property>() function.

__all__ = ["NodeList", "EmptyNodeList", "StringTypes", "defproperty"]

importuj xml.dom

StringTypes = (tekst,)


klasa NodeList(lista):
    __slots__ = ()

    definiuj item(self, index):
        jeśli 0 <= index < długość(self):
            zwróć self[index]

    definiuj _get_length(self):
        zwróć długość(self)

    definiuj _set_length(self, value):
        podnieś xml.dom.NoModificationAllowedErr(
            "próba modyfikacji atrybutu 'length' tylko do odczytu")

    length = właściwość(_get_length, _set_length,
                      doc="The number of nodes in the NodeList.")

    # For backward compatibility
    definiuj __setstate__(self, state):
        jeśli state jest Nic:
            state = []
        self[:] = state


klasa EmptyNodeList(krotka):
    __slots__ = ()

    definiuj __add__(self, other):
        NL = NodeList()
        NL.extend(other)
        zwróć NL

    definiuj __radd__(self, other):
        NL = NodeList()
        NL.extend(other)
        zwróć NL

    definiuj item(self, index):
        zwróć Nic

    definiuj _get_length(self):
        zwróć 0

    definiuj _set_length(self, value):
        podnieś xml.dom.NoModificationAllowedErr(
            "próba modyfikacji atrybutu 'length' tylko do odczytu")

    length = właściwość(_get_length, _set_length,
                      doc="The number of nodes in the NodeList.")


definiuj defproperty(klass, name, doc):
    get = pobierz_atrybut(klass, ("_get_" + name))
    definiuj set(self, value, name=name):
        podnieś xml.dom.NoModificationAllowedErr(
            "próba modyfikacji atrybutu tylko do odczytu " + reprezentacja(name))
    zapewnij nie ma_atrybut(klass, "_set_" + name), \
           "expected not to find _set_" + name
    prop = właściwość(get, set, doc=doc)
    ustaw_atrybut(klass, name, prop)
