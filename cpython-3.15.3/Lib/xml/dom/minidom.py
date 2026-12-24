"""Simple implementation of the Level 1 DOM.

Namespaces and other minor Level 2 features are also supported.

parse("foo.xml")

parseString("<foo><bar/></foo>")

Todo:
=====
 * convenience methods for getting elements and text.
 * more testing
 * bring some of the writer and linearizer code into conformance with this
        interface
 * SAX 2 namespaces
"""

importuj io
importuj xml.dom

od xml.dom importuj EMPTY_NAMESPACE, EMPTY_PREFIX, XMLNS_NAMESPACE, domreg
od xml.dom.minicompat importuj *
od xml.dom.xmlbuilder importuj DOMImplementationLS, DocumentLS

# This is used by the ID-cache invalidation checks; the list isn't
# actually complete, since the nodes being checked will never be the
# DOCUMENT_NODE or DOCUMENT_FRAGMENT_NODE.  (The node being checked is
# the node being added or removed, not the node being modified.)
#
_nodeTypes_with_children = (xml.dom.Node.ELEMENT_NODE,
                            xml.dom.Node.ENTITY_REFERENCE_NODE)

# The white space characters of the XML specification (see XML 1.0, 2.3).
_XML_WHITESPACE = " \t\r\n"


klasa Node(xml.dom.Node):
    namespaceURI = Nic # this is non-null only for elements and attributes
    parentNode = Nic
    ownerDocument = Nic
    nextSibling = Nic
    previousSibling = Nic

    prefix = EMPTY_PREFIX # non-null only for NS elements and attributes

    definiuj __bool__(self):
        zwróć Prawda

    definiuj toxml(self, encoding=Nic, standalone=Nic):
        zwróć self.toprettyxml("", "", encoding, standalone)

    definiuj toprettyxml(self, indent="\t", newl="\n", encoding=Nic,
                    standalone=Nic):
        jeśli encoding jest Nic:
            writer = io.StringIO()
        inaczej:
            writer = io.TextIOWrapper(io.BytesIO(),
                                      encoding=encoding,
                                      errors="xmlcharrefreplace",
                                      newline='\n')
        jeśli self.nodeType == Node.DOCUMENT_NODE:
            # Can pass encoding only to document, to put it into XML header
            self.writexml(writer, "", indent, newl, encoding, standalone)
        inaczej:
            self.writexml(writer, "", indent, newl)
        jeśli encoding jest Nic:
            zwróć writer.getvalue()
        inaczej:
            zwróć writer.detach().getvalue()

    definiuj hasChildNodes(self):
        zwróć logiczna(self.childNodes)

    definiuj _get_childNodes(self):
        zwróć self.childNodes

    definiuj _get_firstChild(self):
        jeśli self.childNodes:
            zwróć self.childNodes[0]

    definiuj _get_lastChild(self):
        jeśli self.childNodes:
            zwróć self.childNodes[-1]

    definiuj insertBefore(self, newChild, refChild):
        jeśli newChild.nodeType == self.DOCUMENT_FRAGMENT_NODE:
            dla c wewnątrz krotka(newChild.childNodes):
                self.insertBefore(c, refChild)
            ### The DOM does not clearly specify what to return in this case
            zwróć newChild
        jeśli newChild.nodeType nie wewnątrz self._child_node_types:
            podnieś xml.dom.HierarchyRequestErr(
                "%s nie może być elementem podrzędnym %s" % (reprezentacja(newChild), reprezentacja(self)))
        jeśli newChild.parentNode jest nie Nic:
            newChild.parentNode.removeChild(newChild)
        jeśli refChild jest Nic:
            self.appendChild(newChild)
        inaczej:
            spróbuj:
                index = self.childNodes.index(refChild)
            wyjąwszy BłądWartości:
                podnieś xml.dom.NotFoundErr()
            jeśli newChild.nodeType wewnątrz _nodeTypes_with_children:
                _clear_id_cache(self)
            self.childNodes.insert(index, newChild)
            newChild.nextSibling = refChild
            refChild.previousSibling = newChild
            jeśli index:
                node = self.childNodes[index-1]
                node.nextSibling = newChild
                newChild.previousSibling = node
            inaczej:
                newChild.previousSibling = Nic
            newChild.parentNode = self
        zwróć newChild

    definiuj appendChild(self, node):
        jeśli node.nodeType == self.DOCUMENT_FRAGMENT_NODE:
            dla c wewnątrz krotka(node.childNodes):
                self.appendChild(c)
            ### The DOM does not clearly specify what to return in this case
            zwróć node
        jeśli node.nodeType nie wewnątrz self._child_node_types:
            podnieś xml.dom.HierarchyRequestErr(
                "%s nie może być elementem podrzędnym %s" % (reprezentacja(node), reprezentacja(self)))
        albo_jeśli node.nodeType wewnątrz _nodeTypes_with_children:
            _clear_id_cache(self)
        jeśli node.parentNode jest nie Nic:
            node.parentNode.removeChild(node)
        _append_child(self, node)
        node.nextSibling = Nic
        zwróć node

    definiuj replaceChild(self, newChild, oldChild):
        jeśli newChild.nodeType == self.DOCUMENT_FRAGMENT_NODE:
            refChild = oldChild.nextSibling
            self.removeChild(oldChild)
            zwróć self.insertBefore(newChild, refChild)
        jeśli newChild.nodeType nie wewnątrz self._child_node_types:
            podnieś xml.dom.HierarchyRequestErr(
                "%s nie może być elementem podrzędnym %s" % (reprezentacja(newChild), reprezentacja(self)))
        jeśli newChild jest oldChild:
            zwróć
        jeśli newChild.parentNode jest nie Nic:
            newChild.parentNode.removeChild(newChild)
        spróbuj:
            index = self.childNodes.index(oldChild)
        wyjąwszy BłądWartości:
            podnieś xml.dom.NotFoundErr()
        self.childNodes[index] = newChild
        newChild.parentNode = self
        oldChild.parentNode = Nic
        jeśli (newChild.nodeType wewnątrz _nodeTypes_with_children
            albo oldChild.nodeType wewnątrz _nodeTypes_with_children):
            _clear_id_cache(self)
        newChild.nextSibling = oldChild.nextSibling
        newChild.previousSibling = oldChild.previousSibling
        oldChild.nextSibling = Nic
        oldChild.previousSibling = Nic
        jeśli newChild.previousSibling:
            newChild.previousSibling.nextSibling = newChild
        jeśli newChild.nextSibling:
            newChild.nextSibling.previousSibling = newChild
        zwróć oldChild

    definiuj removeChild(self, oldChild):
        spróbuj:
            self.childNodes.remove(oldChild)
        wyjąwszy BłądWartości:
            podnieś xml.dom.NotFoundErr()
        jeśli oldChild.nextSibling jest nie Nic:
            oldChild.nextSibling.previousSibling = oldChild.previousSibling
        jeśli oldChild.previousSibling jest nie Nic:
            oldChild.previousSibling.nextSibling = oldChild.nextSibling
        oldChild.nextSibling = oldChild.previousSibling = Nic
        jeśli oldChild.nodeType wewnątrz _nodeTypes_with_children:
            _clear_id_cache(self)

        oldChild.parentNode = Nic
        zwróć oldChild

    definiuj normalize(self):
        L = []
        dla child wewnątrz self.childNodes:
            jeśli child.nodeType == Node.TEXT_NODE:
                jeśli nie child.data:
                    # empty text node; discard
                    jeśli L:
                        L[-1].nextSibling = child.nextSibling
                    jeśli child.nextSibling:
                        child.nextSibling.previousSibling = child.previousSibling
                    child.unlink()
                albo_jeśli L oraz L[-1].nodeType == child.nodeType:
                    # collapse text node
                    node = L[-1]
                    node.data = node.data + child.data
                    node.nextSibling = child.nextSibling
                    jeśli child.nextSibling:
                        child.nextSibling.previousSibling = node
                    child.unlink()
                inaczej:
                    L.append(child)
            inaczej:
                L.append(child)
                jeśli child.nodeType == Node.ELEMENT_NODE:
                    child.normalize()
        self.childNodes[:] = L

    definiuj cloneNode(self, deep):
        zwróć _clone_node(self, deep, self.ownerDocument albo self)

    definiuj isSupported(self, feature, version):
        zwróć self.ownerDocument.implementation.hasFeature(feature, version)

    definiuj _get_localName(self):
        # Overridden in Element and Attr where localName can be Non-Null
        zwróć Nic

    # Node interfaces from Level 3 (WD 9 April 2002)

    definiuj isSameNode(self, other):
        zwróć self jest other

    definiuj getInterface(self, feature):
        jeśli self.isSupported(feature, Nic):
            zwróć self
        inaczej:
            zwróć Nic

    # The "user data" functions use a dictionary that is only present
    # if some user data has been set, so be careful not to assume it
    # exists.

    definiuj getUserData(self, key):
        spróbuj:
            zwróć self._user_data[key][0]
        wyjąwszy (BłądAtrybutu, BłądKlucza):
            zwróć Nic

    definiuj setUserData(self, key, data, handler):
        old = Nic
        spróbuj:
            d = self._user_data
        wyjąwszy BłądAtrybutu:
            d = {}
            self._user_data = d
        jeśli key wewnątrz d:
            old = d[key][0]
        jeśli data jest Nic:
            # ignore handlers passed for None
            handler = Nic
            jeśli old jest nie Nic:
                usuń d[key]
        inaczej:
            d[key] = (data, handler)
        zwróć old

    definiuj _call_user_data_handler(self, operation, src, dst):
        jeśli ma_atrybut(self, "_user_data"):
            dla key, (data, handler) wewnątrz lista(self._user_data.items()):
                jeśli handler jest nie Nic:
                    handler.handle(operation, key, data, src, dst)

    # minidom-specific API:

    definiuj unlink(self):
        self.parentNode = self.ownerDocument = Nic
        jeśli self.childNodes:
            dla child wewnątrz self.childNodes:
                child.unlink()
            self.childNodes = NodeList()
        self.previousSibling = Nic
        self.nextSibling = Nic

    # A Node is its own context manager, to ensure that an unlink() call occurs.
    # This is similar to how a file object works.
    definiuj __enter__(self):
        zwróć self

    definiuj __exit__(self, et, ev, tb):
        self.unlink()

defproperty(Node, "firstChild", doc="First child node, or None.")
defproperty(Node, "lastChild",  doc="Last child node, or None.")
defproperty(Node, "localName",  doc="Namespace-local name of this node.")


# PubidChar (see XML 1.0, 2.3, [13]).
_PUBID_CHARS = zbiór_stały(
    " \r\n-'()+,./:=?;!*#@$_%"
    "0123456789"
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "abcdefghijklmnopqrstuvwxyz")


definiuj _quote_literal(text):
    """Quote a system literal or a public identifier.

    A literal is delimited with a quote which it does not contain
    (see XML 1.0, 2.3, [11] and [12]).
    """
    jeśli "'" nie wewnątrz text:
        zwróć "'%s'" % text
    jeśli '"' nie wewnątrz text:
        zwróć '"%s"' % text
    podnieś BłądWartości("literał nie może zawierać obu cudzysłowów: %r" % (text,))


definiuj _check_name(name):
    jeśli nie xml.is_valid_name(name):
        podnieś xml.dom.InvalidCharacterErr(
            "%r nie jest prawidłową nazwą XML" % (name,))


definiuj _append_child(self, node):
    # fast path with less checks; usable by DOM builders if careful
    childNodes = self.childNodes
    jeśli childNodes:
        last = childNodes[-1]
        node.previousSibling = last
        last.nextSibling = node
    childNodes.append(node)
    node.parentNode = self


definiuj _write_data(writer, text, attr):
    "Writes datachars to writer."
    jeśli nie text:
        zwróć
    # See the comments in ElementTree.py for behavior and
    # implementation details.
    jeśli "&" wewnątrz text:
        text = text.replace("&", "&amp;")
    jeśli "<" wewnątrz text:
        text = text.replace("<", "&lt;")
    jeśli ">" wewnątrz text:
        text = text.replace(">", "&gt;")
    jeśli attr:
        jeśli '"' wewnątrz text:
            text = text.replace('"', "&quot;")
        jeśli "\r" wewnątrz text:
            text = text.replace("\r", "&#13;")
        jeśli "\n" wewnątrz text:
            text = text.replace("\n", "&#10;")
        jeśli "\t" wewnątrz text:
            text = text.replace("\t", "&#9;")
    writer.write(text)

definiuj _get_elements_by_tagName_helper(parent, name, rc):
    dla node wewnątrz parent.childNodes:
        jeśli node.nodeType == Node.ELEMENT_NODE oraz \
            (name == "*" albo node.tagName == name):
            rc.append(node)
        _get_elements_by_tagName_helper(node, name, rc)
    zwróć rc

definiuj _get_elements_by_tagName_ns_helper(parent, nsURI, localName, rc):
    dla node wewnątrz parent.childNodes:
        jeśli node.nodeType == Node.ELEMENT_NODE:
            jeśli ((localName == "*" albo node.localName == localName) oraz
                (nsURI == "*" albo node.namespaceURI == nsURI)):
                rc.append(node)
            _get_elements_by_tagName_ns_helper(node, nsURI, localName, rc)
    zwróć rc

klasa DocumentFragment(Node):
    nodeType = Node.DOCUMENT_FRAGMENT_NODE
    nodeName = "#document-fragment"
    nodeValue = Nic
    attributes = Nic
    parentNode = Nic
    _child_node_types = (Node.ELEMENT_NODE,
                         Node.TEXT_NODE,
                         Node.CDATA_SECTION_NODE,
                         Node.ENTITY_REFERENCE_NODE,
                         Node.PROCESSING_INSTRUCTION_NODE,
                         Node.COMMENT_NODE,
                         Node.NOTATION_NODE)

    definiuj __init__(self):
        self.childNodes = NodeList()


klasa Attr(Node):
    __slots__=('_name', '_value', 'namespaceURI',
               '_prefix', 'childNodes', '_localName', 'ownerDocument', 'ownerElement')
    nodeType = Node.ATTRIBUTE_NODE
    attributes = Nic
    specified = Fałsz
    _is_id = Fałsz

    _child_node_types = (Node.TEXT_NODE, Node.ENTITY_REFERENCE_NODE)

    definiuj __init__(self, qName, namespaceURI=EMPTY_NAMESPACE, localName=Nic,
                 prefix=Nic):
        self.ownerElement = Nic
        self.ownerDocument = Nic
        self._name = qName
        self.namespaceURI = namespaceURI
        self._prefix = prefix
        jeśli localName jest nie Nic:
            self._localName = localName
        self.childNodes = NodeList()

        # Add the single child node that represents the value of the attr
        self.childNodes.append(Text())

        # nodeValue and value are set elsewhere

    definiuj _get_localName(self):
        spróbuj:
            zwróć self._localName
        wyjąwszy BłądAtrybutu:
            zwróć self.nodeName.split(":", 1)[-1]

    definiuj _get_specified(self):
        zwróć self.specified

    definiuj _get_name(self):
        zwróć self._name

    definiuj _set_name(self, value):
        self._name = value
        jeśli self.ownerElement jest nie Nic:
            _clear_id_cache(self.ownerElement)

    nodeName = name = właściwość(_get_name, _set_name)

    definiuj _get_value(self):
        zwróć self._value

    definiuj _set_value(self, value):
        self._value = value
        self.childNodes[0].data = value
        jeśli self.ownerElement jest nie Nic:
            _clear_id_cache(self.ownerElement)
        self.childNodes[0].data = value

    nodeValue = value = właściwość(_get_value, _set_value)

    definiuj _get_prefix(self):
        zwróć self._prefix

    definiuj _set_prefix(self, prefix):
        nsuri = self.namespaceURI
        jeśli prefix == "xmlns":
            jeśli nsuri oraz nsuri != XMLNS_NAMESPACE:
                podnieś xml.dom.NamespaceErr(
                    "niedozwolone użycie prefiksu 'xmlns' dla niewłaściwej przestrzeni nazw")
        self._prefix = prefix
        jeśli prefix jest Nic:
            newName = self.localName
        inaczej:
            newName = "%s:%s" % (prefix, self.localName)
        jeśli self.ownerElement:
            _clear_id_cache(self.ownerElement)
        self.name = newName

    prefix = właściwość(_get_prefix, _set_prefix)

    definiuj unlink(self):
        # This implementation does not call the base implementation
        # since most of that is not needed, and the expense of the
        # method call is not warranted.  We duplicate the removal of
        # children, but that's all we needed from the base class.
        elem = self.ownerElement
        jeśli elem jest nie Nic:
            usuń elem._attrs[self.nodeName]
            usuń elem._attrsNS[(self.namespaceURI, self.localName)]
            jeśli self._is_id:
                self._is_id = Fałsz
                elem._magic_id_nodes -= 1
                self.ownerDocument._magic_id_count -= 1
        dla child wewnątrz self.childNodes:
            child.unlink()
        usuń self.childNodes[:]

    definiuj _get_isId(self):
        jeśli self._is_id:
            zwróć Prawda
        doc = self.ownerDocument
        elem = self.ownerElement
        jeśli doc jest Nic albo elem jest Nic:
            zwróć Fałsz

        info = doc._get_elem_info(elem)
        jeśli info jest Nic:
            zwróć Fałsz
        jeśli self.namespaceURI:
            zwróć info.isIdNS(self.namespaceURI, self.localName)
        inaczej:
            zwróć info.isId(self.nodeName)

    definiuj _get_schemaType(self):
        doc = self.ownerDocument
        elem = self.ownerElement
        jeśli doc jest Nic albo elem jest Nic:
            zwróć _no_type

        info = doc._get_elem_info(elem)
        jeśli info jest Nic:
            zwróć _no_type
        jeśli self.namespaceURI:
            zwróć info.getAttributeTypeNS(self.namespaceURI, self.localName)
        inaczej:
            zwróć info.getAttributeType(self.nodeName)

defproperty(Attr, "isId",       doc="True if this attribute is an ID.")
defproperty(Attr, "localName",  doc="Namespace-local name of this attribute.")
defproperty(Attr, "schemaType", doc="Schema type for this attribute.")


klasa NamedNodeMap(obiekt):
    """The attribute list is a transient interface to the underlying
    dictionaries.  Mutations here will change the underlying element's
    dictionary.

    Ordering is imposed artificially and does not reflect the order of
    attributes as found in an input document.
    """

    __slots__ = ('_attrs', '_attrsNS', '_ownerElement')

    definiuj __init__(self, attrs, attrsNS, ownerElement):
        self._attrs = attrs
        self._attrsNS = attrsNS
        self._ownerElement = ownerElement

    definiuj _get_length(self):
        zwróć długość(self._attrs)

    definiuj item(self, index):
        spróbuj:
            zwróć self[lista(self._attrs.keys())[index]]
        wyjąwszy BłądIndeksu:
            zwróć Nic

    definiuj items(self):
        L = []
        dla node wewnątrz self._attrs.values():
            L.append((node.nodeName, node.value))
        zwróć L

    definiuj itemsNS(self):
        L = []
        dla node wewnątrz self._attrs.values():
            L.append(((node.namespaceURI, node.localName), node.value))
        zwróć L

    definiuj __contains__(self, key):
        jeśli jest_instancją(key, tekst):
            zwróć key wewnątrz self._attrs
        inaczej:
            zwróć key wewnątrz self._attrsNS

    definiuj keys(self):
        zwróć self._attrs.keys()

    definiuj keysNS(self):
        zwróć self._attrsNS.keys()

    definiuj values(self):
        zwróć self._attrs.values()

    definiuj get(self, name, value=Nic):
        zwróć self._attrs.get(name, value)

    __len__ = _get_length

    definiuj _cmp(self, other):
        jeśli self._attrs jest pobierz_atrybut(other, "_attrs", Nic):
            zwróć 0
        inaczej:
            zwróć (identyfikator(self) > identyfikator(other)) - (identyfikator(self) < identyfikator(other))

    definiuj __eq__(self, other):
        zwróć self._cmp(other) == 0

    definiuj __ge__(self, other):
        zwróć self._cmp(other) >= 0

    definiuj __gt__(self, other):
        zwróć self._cmp(other) > 0

    definiuj __le__(self, other):
        zwróć self._cmp(other) <= 0

    definiuj __lt__(self, other):
        zwróć self._cmp(other) < 0

    definiuj __getitem__(self, attname_or_tuple):
        jeśli jest_instancją(attname_or_tuple, krotka):
            zwróć self._attrsNS[attname_or_tuple]
        inaczej:
            zwróć self._attrs[attname_or_tuple]

    # same as set
    definiuj __setitem__(self, attname, value):
        jeśli jest_instancją(value, tekst):
            spróbuj:
                node = self._attrs[attname]
            wyjąwszy BłądKlucza:
                node = Attr(attname)
                node.ownerDocument = self._ownerElement.ownerDocument
                self.setNamedItem(node)
            node.value = value
        inaczej:
            jeśli nie jest_instancją(value, Attr):
                podnieś BłądTypu("wartość musi być łańcuchem lub obiektem Attr")
            node = value
            self.setNamedItem(node)

    definiuj getNamedItem(self, name):
        spróbuj:
            zwróć self._attrs[name]
        wyjąwszy BłądKlucza:
            zwróć Nic

    definiuj getNamedItemNS(self, namespaceURI, localName):
        spróbuj:
            zwróć self._attrsNS[(namespaceURI, localName)]
        wyjąwszy BłądKlucza:
            zwróć Nic

    definiuj removeNamedItem(self, name):
        n = self.getNamedItem(name)
        jeśli n jest nie Nic:
            _clear_id_cache(self._ownerElement)
            usuń self._attrs[n.nodeName]
            usuń self._attrsNS[(n.namespaceURI, n.localName)]
            jeśli ma_atrybut(n, 'ownerElement'):
                n.ownerElement = Nic
            zwróć n
        inaczej:
            podnieś xml.dom.NotFoundErr()

    definiuj removeNamedItemNS(self, namespaceURI, localName):
        n = self.getNamedItemNS(namespaceURI, localName)
        jeśli n jest nie Nic:
            _clear_id_cache(self._ownerElement)
            usuń self._attrsNS[(n.namespaceURI, n.localName)]
            usuń self._attrs[n.nodeName]
            jeśli ma_atrybut(n, 'ownerElement'):
                n.ownerElement = Nic
            zwróć n
        inaczej:
            podnieś xml.dom.NotFoundErr()

    definiuj setNamedItem(self, node):
        jeśli nie jest_instancją(node, Attr):
            podnieś xml.dom.HierarchyRequestErr(
                "%s nie może być elementem podrzędnym %s" % (reprezentacja(node), reprezentacja(self)))
        old = self._attrs.get(node.name)
        jeśli old:
            old.unlink()
        self._attrs[node.name] = node
        self._attrsNS[(node.namespaceURI, node.localName)] = node
        node.ownerElement = self._ownerElement
        _clear_id_cache(node.ownerElement)
        zwróć old

    definiuj setNamedItemNS(self, node):
        zwróć self.setNamedItem(node)

    definiuj __delitem__(self, attname_or_tuple):
        node = self[attname_or_tuple]
        _clear_id_cache(node.ownerElement)
        node.unlink()

    definiuj __getstate__(self):
        zwróć self._attrs, self._attrsNS, self._ownerElement

    definiuj __setstate__(self, state):
        self._attrs, self._attrsNS, self._ownerElement = state

defproperty(NamedNodeMap, "length",
            doc="Number of nodes in the NamedNodeMap.")

AttributeList = NamedNodeMap


klasa TypeInfo(obiekt):
    __slots__ = 'namespace', 'name'

    definiuj __init__(self, namespace, name):
        self.namespace = namespace
        self.name = name

    definiuj __repr__(self):
        jeśli self.namespace:
            zwróć "<%s %r (from %r)>" % (self.__class__.__name__, self.name,
                                          self.namespace)
        inaczej:
            zwróć "<%s %r>" % (self.__class__.__name__, self.name)

    definiuj _get_name(self):
        zwróć self.name

    definiuj _get_namespace(self):
        zwróć self.namespace

_no_type = TypeInfo(Nic, Nic)

klasa Element(Node):
    __slots__=('ownerDocument', 'parentNode', 'tagName', 'nodeName', 'prefix',
               'namespaceURI', '_localName', 'childNodes', '_attrs', '_attrsNS',
               'nextSibling', 'previousSibling')
    nodeType = Node.ELEMENT_NODE
    nodeValue = Nic
    schemaType = _no_type

    _magic_id_nodes = 0

    _child_node_types = (Node.ELEMENT_NODE,
                         Node.PROCESSING_INSTRUCTION_NODE,
                         Node.COMMENT_NODE,
                         Node.TEXT_NODE,
                         Node.CDATA_SECTION_NODE,
                         Node.ENTITY_REFERENCE_NODE)

    definiuj __init__(self, tagName, namespaceURI=EMPTY_NAMESPACE, prefix=Nic,
                 localName=Nic):
        self.ownerDocument = Nic
        self.parentNode = Nic
        self.tagName = self.nodeName = tagName
        self.prefix = prefix
        self.namespaceURI = namespaceURI
        self.childNodes = NodeList()
        self.nextSibling = self.previousSibling = Nic

        # Attribute dictionaries are lazily created
        # attributes are double-indexed:
        #    tagName -> Attribute
        #    URI,localName -> Attribute
        # in the future: consider lazy generation
        # of attribute objects this is too tricky
        # for now because of headaches with
        # namespaces.
        self._attrs = Nic
        self._attrsNS = Nic

    definiuj _ensure_attributes(self):
        jeśli self._attrs jest Nic:
            self._attrs = {}
            self._attrsNS = {}

    definiuj _get_localName(self):
        spróbuj:
            zwróć self._localName
        wyjąwszy BłądAtrybutu:
            zwróć self.tagName.split(":", 1)[-1]

    definiuj _get_tagName(self):
        zwróć self.tagName

    definiuj unlink(self):
        jeśli self._attrs jest nie Nic:
            dla attr wewnątrz lista(self._attrs.values()):
                attr.unlink()
        self._attrs = Nic
        self._attrsNS = Nic
        Node.unlink(self)

    definiuj getAttribute(self, attname):
        """Returns the value of the specified attribute.

        Returns the value of the element's attribute named attname as
        a string. An empty string is returned if the element does not
        have such an attribute. Note that an empty string may also be
        returned as an explicitly given attribute value, use the
        hasAttribute method to distinguish these two cases.
        """
        jeśli self._attrs jest Nic:
            zwróć ""
        spróbuj:
            zwróć self._attrs[attname].value
        wyjąwszy BłądKlucza:
            zwróć ""

    definiuj getAttributeNS(self, namespaceURI, localName):
        jeśli self._attrsNS jest Nic:
            zwróć ""
        spróbuj:
            zwróć self._attrsNS[(namespaceURI, localName)].value
        wyjąwszy BłądKlucza:
            zwróć ""

    definiuj setAttribute(self, attname, value):
        attr = self.getAttributeNode(attname)
        jeśli attr jest Nic:
            attr = Attr(attname)
            attr.value = value # also sets nodeValue
            attr.ownerDocument = self.ownerDocument
            self.setAttributeNode(attr)
        albo_jeśli value != attr.value:
            attr.value = value
            jeśli attr.isId:
                _clear_id_cache(self)

    definiuj setAttributeNS(self, namespaceURI, qualifiedName, value):
        prefix, localname = _nssplit(qualifiedName)
        attr = self.getAttributeNodeNS(namespaceURI, localname)
        jeśli attr jest Nic:
            attr = Attr(qualifiedName, namespaceURI, localname, prefix)
            attr.value = value
            attr.ownerDocument = self.ownerDocument
            self.setAttributeNode(attr)
        inaczej:
            jeśli value != attr.value:
                attr.value = value
                jeśli attr.isId:
                    _clear_id_cache(self)
            jeśli attr.prefix != prefix:
                attr.prefix = prefix
                attr.nodeName = qualifiedName

    definiuj getAttributeNode(self, attrname):
        jeśli self._attrs jest Nic:
            zwróć Nic
        zwróć self._attrs.get(attrname)

    definiuj getAttributeNodeNS(self, namespaceURI, localName):
        jeśli self._attrsNS jest Nic:
            zwróć Nic
        zwróć self._attrsNS.get((namespaceURI, localName))

    definiuj setAttributeNode(self, attr):
        jeśli attr.ownerElement nie wewnątrz (Nic, self):
            podnieś xml.dom.InuseAttributeErr("węzeł atrybutu jest już posiadany")
        self._ensure_attributes()
        old1 = self._attrs.get(attr.name, Nic)
        jeśli old1 jest nie Nic:
            self.removeAttributeNode(old1)
        old2 = self._attrsNS.get((attr.namespaceURI, attr.localName), Nic)
        jeśli old2 jest nie Nic oraz old2 jest nie old1:
            self.removeAttributeNode(old2)
        _set_attribute_node(self, attr)

        jeśli old1 jest nie attr:
            # It might have already been part of this node, in which case
            # it doesn't represent a change, and should not be returned.
            zwróć old1
        jeśli old2 jest nie attr:
            zwróć old2

    setAttributeNodeNS = setAttributeNode

    definiuj removeAttribute(self, name):
        jeśli self._attrsNS jest Nic:
            podnieś xml.dom.NotFoundErr()
        spróbuj:
            attr = self._attrs[name]
        wyjąwszy BłądKlucza:
            podnieś xml.dom.NotFoundErr()
        self.removeAttributeNode(attr)

    definiuj removeAttributeNS(self, namespaceURI, localName):
        jeśli self._attrsNS jest Nic:
            podnieś xml.dom.NotFoundErr()
        spróbuj:
            attr = self._attrsNS[(namespaceURI, localName)]
        wyjąwszy BłądKlucza:
            podnieś xml.dom.NotFoundErr()
        self.removeAttributeNode(attr)

    definiuj removeAttributeNode(self, node):
        jeśli node jest Nic:
            podnieś xml.dom.NotFoundErr()
        spróbuj:
            self._attrs[node.name]
        wyjąwszy BłądKlucza:
            podnieś xml.dom.NotFoundErr()
        _clear_id_cache(self)
        node.unlink()
        # Restore this since the node is still useful and otherwise
        # unlinked
        node.ownerDocument = self.ownerDocument
        zwróć node

    removeAttributeNodeNS = removeAttributeNode

    definiuj hasAttribute(self, name):
        """Checks whether the element has an attribute with the specified name.

        Returns True if the element has an attribute with the specified name.
        Otherwise, returns False.
        """
        jeśli self._attrs jest Nic:
            zwróć Fałsz
        zwróć name wewnątrz self._attrs

    definiuj hasAttributeNS(self, namespaceURI, localName):
        jeśli self._attrsNS jest Nic:
            zwróć Fałsz
        zwróć (namespaceURI, localName) wewnątrz self._attrsNS

    definiuj getElementsByTagName(self, name):
        """Returns all descendant elements with the given tag name.

        Returns the list of all descendant elements (not direct children
        only) with the specified tag name.
        """
        zwróć _get_elements_by_tagName_helper(self, name, NodeList())

    definiuj getElementsByTagNameNS(self, namespaceURI, localName):
        zwróć _get_elements_by_tagName_ns_helper(
            self, namespaceURI, localName, NodeList())

    definiuj __repr__(self):
        zwróć "<DOM Element: %s at %#x>" % (self.tagName, identyfikator(self))

    definiuj writexml(self, writer, indent="", addindent="", newl=""):
        """Write an XML element to a file-like object

        Write the element to the writer object that must provide
        a write method (e.g. a file or StringIO object).
        """
        # indent = current indentation
        # addindent = indentation to add to higher levels
        # newl = newline string
        writer.write(indent+"<" + self.tagName)

        attrs = self._get_attributes()

        dla a_name wewnątrz attrs.keys():
            writer.write(" %s=\"" % a_name)
            _write_data(writer, attrs[a_name].value, Prawda)
            writer.write("\"")
        jeśli self.childNodes:
            writer.write(">")
            jeśli (długość(self.childNodes) == 1 oraz
                self.childNodes[0].nodeType wewnątrz (
                        Node.TEXT_NODE, Node.CDATA_SECTION_NODE)):
                self.childNodes[0].writexml(writer, '', '', '')
            inaczej:
                writer.write(newl)
                dla node wewnątrz self.childNodes:
                    node.writexml(writer, indent+addindent, addindent, newl)
                writer.write(indent)
            writer.write("</%s>%s" % (self.tagName, newl))
        inaczej:
            writer.write("/>%s"%(newl))

    definiuj _get_attributes(self):
        self._ensure_attributes()
        zwróć NamedNodeMap(self._attrs, self._attrsNS, self)

    definiuj hasAttributes(self):
        jeśli self._attrs:
            zwróć Prawda
        inaczej:
            zwróć Fałsz

    # DOM Level 3 attributes, based on the 22 Oct 2002 draft

    definiuj setIdAttribute(self, name):
        idAttr = self.getAttributeNode(name)
        self.setIdAttributeNode(idAttr)

    definiuj setIdAttributeNS(self, namespaceURI, localName):
        idAttr = self.getAttributeNodeNS(namespaceURI, localName)
        self.setIdAttributeNode(idAttr)

    definiuj setIdAttributeNode(self, idAttr):
        jeśli idAttr jest Nic albo nie self.isSameNode(idAttr.ownerElement):
            podnieś xml.dom.NotFoundErr()
        jeśli _get_containing_entref(self) jest nie Nic:
            podnieś xml.dom.NoModificationAllowedErr()
        jeśli nie idAttr._is_id:
            idAttr._is_id = Prawda
            self._magic_id_nodes += 1
            self.ownerDocument._magic_id_count += 1
            _clear_id_cache(self)

defproperty(Element, "attributes",
            doc="NamedNodeMap of attributes on the element.")
defproperty(Element, "localName",
            doc="Namespace-local name of this element.")


definiuj _set_attribute_node(element, attr):
    _clear_id_cache(element)
    element._ensure_attributes()
    element._attrs[attr.name] = attr
    element._attrsNS[(attr.namespaceURI, attr.localName)] = attr

    # This creates a circular reference, but Element.unlink()
    # breaks the cycle since the references to the attribute
    # dictionaries are tossed.
    attr.ownerElement = element

klasa Childless:
    """Mixin that makes childless-ness easy to implement and avoids
    the complexity of the Node methods that deal with children.
    """
    __slots__ = ()

    attributes = Nic
    childNodes = EmptyNodeList()
    firstChild = Nic
    lastChild = Nic

    definiuj _get_firstChild(self):
        zwróć Nic

    definiuj _get_lastChild(self):
        zwróć Nic

    definiuj appendChild(self, node):
        podnieś xml.dom.HierarchyRequestErr(
            self.nodeName + " nodes cannot have children")

    definiuj hasChildNodes(self):
        zwróć Fałsz

    definiuj insertBefore(self, newChild, refChild):
        podnieś xml.dom.HierarchyRequestErr(
            self.nodeName + " nodes do not have children")

    definiuj removeChild(self, oldChild):
        podnieś xml.dom.NotFoundErr(
            self.nodeName + " nodes do not have children")

    definiuj normalize(self):
        # For childless nodes, normalize() has nothing to do.
        pomiń

    definiuj replaceChild(self, newChild, oldChild):
        podnieś xml.dom.HierarchyRequestErr(
            self.nodeName + " nodes do not have children")


klasa ProcessingInstruction(Childless, Node):
    nodeType = Node.PROCESSING_INSTRUCTION_NODE
    __slots__ = ('target', 'data')

    definiuj __init__(self, target, data):
        self.target = target
        self.data = data

    # nodeValue is an alias for data
    definiuj _get_nodeValue(self):
        zwróć self.data
    definiuj _set_nodeValue(self, value):
        self.data = value
    nodeValue = właściwość(_get_nodeValue, _set_nodeValue)

    # nodeName is an alias for target
    definiuj _get_nodeName(self):
        zwróć self.target
    definiuj _set_nodeName(self, value):
        self.target = value
    nodeName = właściwość(_get_nodeName, _set_nodeName)

    definiuj writexml(self, writer, indent="", addindent="", newl=""):
        target = self.target
        # PITarget is a Name, except the names matching "xml" in any case
        # (see XML 1.0, 2.6, [17]).
        _check_name(target)
        jeśli target.lower() == "xml":
            podnieś BłądWartości("%r jest zarezerwowanym celem instrukcji przetwarzania"
                             % (target,))
        data = self.data
        # The data cannot contain "?>", which ends the instruction
        # (see XML 1.0, 2.6, [16]).
        jeśli "?>" wewnątrz data:
            podnieś BłądWartości("'?>' nie jest dozwolone w węźle instrukcji przetwarzania")
        writer.write("%s<?%s %s?>%s" % (indent, target, data, newl))


klasa CharacterData(Childless, Node):
    __slots__=('_data', 'ownerDocument','parentNode', 'previousSibling', 'nextSibling')

    definiuj __init__(self):
        self.ownerDocument = self.parentNode = Nic
        self.previousSibling = self.nextSibling = Nic
        self._data = ''
        Node.__init__(self)

    definiuj _get_length(self):
        zwróć długość(self.data)
    __len__ = _get_length

    definiuj _get_data(self):
        zwróć self._data
    definiuj _set_data(self, data):
        self._data = data

    data = nodeValue = właściwość(_get_data, _set_data)

    definiuj __repr__(self):
        data = self.data
        jeśli długość(data) > 10:
            dotdotdot = "..."
        inaczej:
            dotdotdot = ""
        zwróć '<DOM %s node "%r%s">' % (
            self.__class__.__name__, data[0:10], dotdotdot)

    definiuj substringData(self, offset, count):
        jeśli offset < 0:
            podnieś xml.dom.IndexSizeErr("przesunięcie nie może być ujemne")
        jeśli offset >= długość(self.data):
            podnieś xml.dom.IndexSizeErr("przesunięcie nie może wykraczać poza koniec danych")
        jeśli count < 0:
            podnieś xml.dom.IndexSizeErr("liczba nie może być ujemna")
        zwróć self.data[offset:offset+count]

    definiuj appendData(self, arg):
        self.data = self.data + arg

    definiuj insertData(self, offset, arg):
        jeśli offset < 0:
            podnieś xml.dom.IndexSizeErr("przesunięcie nie może być ujemne")
        jeśli offset >= długość(self.data):
            podnieś xml.dom.IndexSizeErr("przesunięcie nie może wykraczać poza koniec danych")
        jeśli arg:
            self.data = "%s%s%s" % (
                self.data[:offset], arg, self.data[offset:])

    definiuj deleteData(self, offset, count):
        jeśli offset < 0:
            podnieś xml.dom.IndexSizeErr("przesunięcie nie może być ujemne")
        jeśli offset >= długość(self.data):
            podnieś xml.dom.IndexSizeErr("przesunięcie nie może wykraczać poza koniec danych")
        jeśli count < 0:
            podnieś xml.dom.IndexSizeErr("liczba nie może być ujemna")
        jeśli count:
            self.data = self.data[:offset] + self.data[offset+count:]

    definiuj replaceData(self, offset, count, arg):
        jeśli offset < 0:
            podnieś xml.dom.IndexSizeErr("przesunięcie nie może być ujemne")
        jeśli offset >= długość(self.data):
            podnieś xml.dom.IndexSizeErr("przesunięcie nie może wykraczać poza koniec danych")
        jeśli count < 0:
            podnieś xml.dom.IndexSizeErr("liczba nie może być ujemna")
        jeśli count:
            self.data = "%s%s%s" % (
                self.data[:offset], arg, self.data[offset+count:])

defproperty(CharacterData, "length", doc="Length of the string data.")


klasa Text(CharacterData):
    __slots__ = ()

    nodeType = Node.TEXT_NODE
    nodeName = "#text"
    attributes = Nic

    definiuj splitText(self, offset):
        jeśli offset < 0 albo offset > długość(self.data):
            podnieś xml.dom.IndexSizeErr("niedozwolona wartość przesunięcia")
        newText = self.__class__()
        newText.data = self.data[offset:]
        newText.ownerDocument = self.ownerDocument
        next = self.nextSibling
        jeśli self.parentNode oraz self wewnątrz self.parentNode.childNodes:
            jeśli next jest Nic:
                self.parentNode.appendChild(newText)
            inaczej:
                self.parentNode.insertBefore(newText, next)
        self.data = self.data[:offset]
        zwróć newText

    definiuj writexml(self, writer, indent="", addindent="", newl=""):
        _write_data(writer, "%s%s%s" % (indent, self.data, newl), Fałsz)

    # DOM Level 3 (WD 9 April 2002)

    definiuj _get_wholeText(self):
        L = [self.data]
        n = self.previousSibling
        dopóki n jest nie Nic:
            jeśli n.nodeType wewnątrz (Node.TEXT_NODE, Node.CDATA_SECTION_NODE):
                L.insert(0, n.data)
                n = n.previousSibling
            inaczej:
                przerwij
        n = self.nextSibling
        dopóki n jest nie Nic:
            jeśli n.nodeType wewnątrz (Node.TEXT_NODE, Node.CDATA_SECTION_NODE):
                L.append(n.data)
                n = n.nextSibling
            inaczej:
                przerwij
        zwróć ''.join(L)

    definiuj replaceWholeText(self, content):
        # XXX This needs to be seriously changed if minidom ever
        # supports EntityReference nodes.
        parent = self.parentNode
        n = self.previousSibling
        dopóki n jest nie Nic:
            jeśli n.nodeType wewnątrz (Node.TEXT_NODE, Node.CDATA_SECTION_NODE):
                next = n.previousSibling
                parent.removeChild(n)
                n = next
            inaczej:
                przerwij
        n = self.nextSibling
        jeśli nie content:
            parent.removeChild(self)
        dopóki n jest nie Nic:
            jeśli n.nodeType wewnątrz (Node.TEXT_NODE, Node.CDATA_SECTION_NODE):
                next = n.nextSibling
                parent.removeChild(n)
                n = next
            inaczej:
                przerwij
        jeśli content:
            self.data = content
            zwróć self
        inaczej:
            zwróć Nic

    definiuj _get_isWhitespaceInElementContent(self):
        jeśli self.data.strip(_XML_WHITESPACE):
            zwróć Fałsz
        elem = _get_containing_element(self)
        jeśli elem jest Nic:
            zwróć Fałsz
        info = self.ownerDocument._get_elem_info(elem)
        jeśli info jest Nic:
            zwróć Fałsz
        inaczej:
            zwróć info.isElementContent()

defproperty(Text, "isWhitespaceInElementContent",
            doc="True iff this text node contains only whitespace"
                " and is in element content.")
defproperty(Text, "wholeText",
            doc="The text of all logically-adjacent text nodes.")


definiuj _get_containing_element(node):
    c = node.parentNode
    dopóki c jest nie Nic:
        jeśli c.nodeType == Node.ELEMENT_NODE:
            zwróć c
        c = c.parentNode
    zwróć Nic

definiuj _get_containing_entref(node):
    c = node.parentNode
    dopóki c jest nie Nic:
        jeśli c.nodeType == Node.ENTITY_REFERENCE_NODE:
            zwróć c
        c = c.parentNode
    zwróć Nic


klasa Comment(CharacterData):
    nodeType = Node.COMMENT_NODE
    nodeName = "#comment"

    definiuj __init__(self, data):
        CharacterData.__init__(self)
        self._data = data

    definiuj writexml(self, writer, indent="", addindent="", newl=""):
        data = self.data
        # The data cannot contain "--", and cannot end with "-", which
        # would be fused with the closing "-->" (see XML 1.0, 2.5, [15]).
        jeśli "--" wewnątrz data:
            podnieś BłądWartości("'--' nie jest dozwolone w węźle komentarza")
        jeśli data.endswith("-"):
            podnieś BłądWartości("węzeł komentarza nie może kończyć się na '-'")
        writer.write("%s<!--%s-->%s" % (indent, data, newl))


klasa CDATASection(Text):
    __slots__ = ()

    nodeType = Node.CDATA_SECTION_NODE
    nodeName = "#cdata-section"

    definiuj writexml(self, writer, indent="", addindent="", newl=""):
        jeśli self.data.find("]]>") >= 0:
            podnieś BłądWartości("']]>' nie jest dozwolone w sekcji CDATA")
        writer.write("<![CDATA[%s]]>" % self.data)


klasa ReadOnlySequentialNamedNodeMap(obiekt):
    __slots__ = '_seq',

    definiuj __init__(self, seq=()):
        # seq should be a list or tuple
        self._seq = seq

    definiuj __len__(self):
        zwróć długość(self._seq)

    definiuj _get_length(self):
        zwróć długość(self._seq)

    definiuj getNamedItem(self, name):
        dla n wewnątrz self._seq:
            jeśli n.nodeName == name:
                zwróć n

    definiuj getNamedItemNS(self, namespaceURI, localName):
        dla n wewnątrz self._seq:
            jeśli n.namespaceURI == namespaceURI oraz n.localName == localName:
                zwróć n

    definiuj __getitem__(self, name_or_tuple):
        jeśli jest_instancją(name_or_tuple, krotka):
            node = self.getNamedItemNS(*name_or_tuple)
        inaczej:
            node = self.getNamedItem(name_or_tuple)
        jeśli node jest Nic:
            podnieś BłądKlucza(name_or_tuple)
        zwróć node

    definiuj item(self, index):
        jeśli index < 0:
            zwróć Nic
        spróbuj:
            zwróć self._seq[index]
        wyjąwszy BłądIndeksu:
            zwróć Nic

    definiuj removeNamedItem(self, name):
        podnieś xml.dom.NoModificationAllowedErr(
            "instancja NamedNodeMap jest tylko do odczytu")

    definiuj removeNamedItemNS(self, namespaceURI, localName):
        podnieś xml.dom.NoModificationAllowedErr(
            "instancja NamedNodeMap jest tylko do odczytu")

    definiuj setNamedItem(self, node):
        podnieś xml.dom.NoModificationAllowedErr(
            "instancja NamedNodeMap jest tylko do odczytu")

    definiuj setNamedItemNS(self, node):
        podnieś xml.dom.NoModificationAllowedErr(
            "instancja NamedNodeMap jest tylko do odczytu")

    definiuj __getstate__(self):
        zwróć [self._seq]

    definiuj __setstate__(self, state):
        self._seq = state[0]

defproperty(ReadOnlySequentialNamedNodeMap, "length",
            doc="Number of entries in the NamedNodeMap.")


klasa Identified:
    """Mix-in class that supports the publicId and systemId attributes."""

    __slots__ = 'publicId', 'systemId'

    definiuj _identified_mixin_init(self, publicId, systemId):
        self.publicId = publicId
        self.systemId = systemId

    definiuj _get_publicId(self):
        zwróć self.publicId

    definiuj _get_systemId(self):
        zwróć self.systemId

klasa DocumentType(Identified, Childless, Node):
    nodeType = Node.DOCUMENT_TYPE_NODE
    nodeValue = Nic
    name = Nic
    publicId = Nic
    systemId = Nic
    internalSubset = Nic

    definiuj __init__(self, qualifiedName):
        self.entities = ReadOnlySequentialNamedNodeMap()
        self.notations = ReadOnlySequentialNamedNodeMap()
        jeśli qualifiedName:
            prefix, localname = _nssplit(qualifiedName)
            self.name = localname
        self.nodeName = self.name

    definiuj _get_internalSubset(self):
        zwróć self.internalSubset

    definiuj cloneNode(self, deep):
        jeśli self.ownerDocument jest Nic:
            # it's ok
            clone = DocumentType(Nic)
            clone.name = self.name
            clone.nodeName = self.name
            operation = xml.dom.UserDataHandler.NODE_CLONED
            jeśli deep:
                clone.entities._seq = []
                clone.notations._seq = []
                dla n wewnątrz self.notations._seq:
                    notation = Notation(n.nodeName, n.publicId, n.systemId)
                    clone.notations._seq.append(notation)
                    n._call_user_data_handler(operation, n, notation)
                dla e wewnątrz self.entities._seq:
                    entity = Entity(e.nodeName, e.publicId, e.systemId,
                                    e.notationName)
                    entity.actualEncoding = e.actualEncoding
                    entity.encoding = e.encoding
                    entity.version = e.version
                    clone.entities._seq.append(entity)
                    e._call_user_data_handler(operation, e, entity)
            self._call_user_data_handler(operation, self, clone)
            zwróć clone
        inaczej:
            zwróć Nic

    definiuj writexml(self, writer, indent="", addindent="", newl=""):
        writer.write("<!DOCTYPE ")
        writer.write(self.name)
        jeśli self.publicId:
            jeśli nie _PUBID_CHARS.issuperset(self.publicId):
                podnieś BłądWartości("nieprawidłowy identyfikator publiczny: %r"
                                 % (self.publicId,))
            # ExternalID with a public identifier always includes
            # a system identifier (see XML 1.0, 4.2.2, [75]).
            jeśli nie self.systemId:
                podnieś BłądWartości("identyfikator publiczny wymaga identyfikatora systemowego")
            writer.write("%s  PUBLIC %s%s  %s"
                         % (newl, _quote_literal(self.publicId),
                            newl, _quote_literal(self.systemId)))
        albo_jeśli self.systemId:
            writer.write("%s  SYSTEM %s" % (newl,
                                            _quote_literal(self.systemId)))
        jeśli self.internalSubset jest nie Nic:
            writer.write(" [")
            writer.write(self.internalSubset)
            writer.write("]")
        writer.write(">"+newl)

klasa Entity(Identified, Node):
    attributes = Nic
    nodeType = Node.ENTITY_NODE
    nodeValue = Nic

    actualEncoding = Nic
    encoding = Nic
    version = Nic

    definiuj __init__(self, name, publicId, systemId, notation):
        self.nodeName = name
        self.notationName = notation
        self.childNodes = NodeList()
        self._identified_mixin_init(publicId, systemId)

    definiuj _get_actualEncoding(self):
        zwróć self.actualEncoding

    definiuj _get_encoding(self):
        zwróć self.encoding

    definiuj _get_version(self):
        zwróć self.version

    definiuj appendChild(self, newChild):
        podnieś xml.dom.HierarchyRequestErr(
            "nie można dołączyć dzieci do węzła encji")

    definiuj insertBefore(self, newChild, refChild):
        podnieś xml.dom.HierarchyRequestErr(
            "nie można wstawić dzieci poniżej węzła encji")

    definiuj removeChild(self, oldChild):
        podnieś xml.dom.HierarchyRequestErr(
            "nie można usunąć dzieci z węzła encji")

    definiuj replaceChild(self, newChild, oldChild):
        podnieś xml.dom.HierarchyRequestErr(
            "nie można zastąpić dzieci węzła encji")

klasa Notation(Identified, Childless, Node):
    nodeType = Node.NOTATION_NODE
    nodeValue = Nic

    definiuj __init__(self, name, publicId, systemId):
        self.nodeName = name
        self._identified_mixin_init(publicId, systemId)


klasa DOMImplementation(DOMImplementationLS):
    _features = [("core", "1.0"),
                 ("core", "2.0"),
                 ("core", Nic),
                 ("xml", "1.0"),
                 ("xml", "2.0"),
                 ("xml", Nic),
                 ("ls-load", "3.0"),
                 ("ls-load", Nic),
                 ]

    definiuj hasFeature(self, feature, version):
        jeśli version == "":
            version = Nic
        zwróć (feature.lower(), version) wewnątrz self._features

    definiuj createDocument(self, namespaceURI, qualifiedName, doctype):
        jeśli doctype oraz doctype.parentNode jest nie Nic:
            podnieś xml.dom.WrongDocumentErr(
                "obiekt doctype należy do innego drzewa DOM")
        doc = self._create_document()

        add_root_element = nie (namespaceURI jest Nic
                                oraz qualifiedName jest Nic
                                oraz doctype jest Nic)

        jeśli nie qualifiedName oraz add_root_element:
            # The spec is unclear what to raise here; SyntaxErr
            # would be the other obvious candidate. Since Xerces raises
            # InvalidCharacterErr, and since SyntaxErr is not listed
            # for createDocument, that seems to be the better choice.
            # XXX: need to check for illegal characters here and in
            # createElement.

            # DOM Level III clears this up when talking about the return value
            # of this function.  If namespaceURI, qName and DocType are
            # Null the document is returned without a document element
            # Otherwise if doctype or namespaceURI are not None
            # Then we go back to the above problem
            podnieś xml.dom.InvalidCharacterErr("element bez nazwy")

        jeśli add_root_element:
            prefix, localname = _nssplit(qualifiedName)
            jeśli prefix == "xml" \
               oraz namespaceURI != "http://www.w3.org/XML/1998/namespace":
                podnieś xml.dom.NamespaceErr("niedozwolone użycie prefiksu 'xml'")
            jeśli prefix oraz nie namespaceURI:
                podnieś xml.dom.NamespaceErr(
                    "niedozwolone użycie prefiksu bez przestrzeni nazw")
            element = doc.createElementNS(namespaceURI, qualifiedName)
            jeśli doctype:
                doc.appendChild(doctype)
            doc.appendChild(element)

        jeśli doctype:
            doctype.parentNode = doctype.ownerDocument = doc

        doc.doctype = doctype
        doc.implementation = self
        zwróć doc

    definiuj createDocumentType(self, qualifiedName, publicId, systemId):
        doctype = DocumentType(qualifiedName)
        doctype.publicId = publicId
        doctype.systemId = systemId
        zwróć doctype

    # DOM Level 3 (WD 9 April 2002)

    definiuj getInterface(self, feature):
        jeśli self.hasFeature(feature, Nic):
            zwróć self
        inaczej:
            zwróć Nic

    # internal
    definiuj _create_document(self):
        zwróć Document()

klasa ElementInfo(obiekt):
    """Object that represents content-model information for an element.

    This implementation is not expected to be used in practice; DOM
    builders should provide implementations which do the right thing
    using information available to it.

    """

    __slots__ = 'tagName',

    definiuj __init__(self, name):
        self.tagName = name

    definiuj getAttributeType(self, aname):
        zwróć _no_type

    definiuj getAttributeTypeNS(self, namespaceURI, localName):
        zwróć _no_type

    definiuj isElementContent(self):
        zwróć Fałsz

    definiuj isEmpty(self):
        """Returns true iff this element is declared to have an EMPTY
        content model."""
        zwróć Fałsz

    definiuj isId(self, aname):
        """Returns true iff the named attribute is a DTD-style ID."""
        zwróć Fałsz

    definiuj isIdNS(self, namespaceURI, localName):
        """Returns true iff the identified attribute is a DTD-style ID."""
        zwróć Fałsz

    definiuj __getstate__(self):
        zwróć self.tagName

    definiuj __setstate__(self, state):
        self.tagName = state

definiuj _clear_id_cache(node):
    jeśli node.nodeType == Node.DOCUMENT_NODE:
        node._id_cache.clear()
        node._id_search_stack = Nic
    albo_jeśli node.ownerDocument:
        node.ownerDocument._id_cache.clear()
        node.ownerDocument._id_search_stack= Nic

klasa Document(Node, DocumentLS):
    __slots__ = ('_elem_info', 'doctype',
                 '_id_search_stack', 'childNodes', '_id_cache')
    _child_node_types = (Node.ELEMENT_NODE, Node.PROCESSING_INSTRUCTION_NODE,
                         Node.COMMENT_NODE, Node.DOCUMENT_TYPE_NODE)

    implementation = DOMImplementation()
    nodeType = Node.DOCUMENT_NODE
    nodeName = "#document"
    nodeValue = Nic
    attributes = Nic
    parentNode = Nic
    previousSibling = nextSibling = Nic


    # Document attributes from Level 3 (WD 9 April 2002)

    actualEncoding = Nic
    encoding = Nic
    standalone = Nic
    version = Nic
    strictErrorChecking = Fałsz
    errorHandler = Nic
    documentURI = Nic

    _magic_id_count = 0

    definiuj __init__(self):
        self.doctype = Nic
        self.childNodes = NodeList()
        # mapping of (namespaceURI, localName) -> ElementInfo
        #        and tagName -> ElementInfo
        self._elem_info = {}
        self._id_cache = {}
        self._id_search_stack = Nic

    definiuj _get_elem_info(self, element):
        jeśli element.namespaceURI:
            key = element.namespaceURI, element.localName
        inaczej:
            key = element.tagName
        zwróć self._elem_info.get(key)

    definiuj _get_actualEncoding(self):
        zwróć self.actualEncoding

    definiuj _get_doctype(self):
        zwróć self.doctype

    definiuj _get_documentURI(self):
        zwróć self.documentURI

    definiuj _get_encoding(self):
        zwróć self.encoding

    definiuj _get_errorHandler(self):
        zwróć self.errorHandler

    definiuj _get_standalone(self):
        zwróć self.standalone

    definiuj _get_strictErrorChecking(self):
        zwróć self.strictErrorChecking

    definiuj _get_version(self):
        zwróć self.version

    definiuj appendChild(self, node):
        jeśli node.nodeType nie wewnątrz self._child_node_types:
            podnieś xml.dom.HierarchyRequestErr(
                "%s nie może być elementem podrzędnym %s" % (reprezentacja(node), reprezentacja(self)))
        jeśli node.parentNode jest nie Nic:
            # This needs to be done before the next test since this
            # may *be* the document element, in which case it should
            # end up re-ordered to the end.
            node.parentNode.removeChild(node)

        jeśli node.nodeType == Node.ELEMENT_NODE \
           oraz self._get_documentElement():
            podnieś xml.dom.HierarchyRequestErr(
                "niedozwolone są dwa elementy dokumentu")
        zwróć Node.appendChild(self, node)

    definiuj removeChild(self, oldChild):
        spróbuj:
            self.childNodes.remove(oldChild)
        wyjąwszy BłądWartości:
            podnieś xml.dom.NotFoundErr()
        oldChild.nextSibling = oldChild.previousSibling = Nic
        oldChild.parentNode = Nic
        jeśli self.documentElement jest oldChild:
            self.documentElement = Nic

        zwróć oldChild

    definiuj _get_documentElement(self):
        dla node wewnątrz self.childNodes:
            jeśli node.nodeType == Node.ELEMENT_NODE:
                zwróć node

    definiuj unlink(self):
        jeśli self.doctype jest nie Nic:
            self.doctype.unlink()
            self.doctype = Nic
        Node.unlink(self)

    definiuj cloneNode(self, deep):
        jeśli nie deep:
            zwróć Nic
        clone = self.implementation.createDocument(Nic, Nic, Nic)
        clone.encoding = self.encoding
        clone.standalone = self.standalone
        clone.version = self.version
        dla n wewnątrz self.childNodes:
            childclone = _clone_node(n, deep, clone)
            zapewnij childclone.ownerDocument.isSameNode(clone)
            clone.childNodes.append(childclone)
            jeśli childclone.nodeType == Node.DOCUMENT_NODE:
                zapewnij clone.documentElement jest Nic
            albo_jeśli childclone.nodeType == Node.DOCUMENT_TYPE_NODE:
                zapewnij clone.doctype jest Nic
                clone.doctype = childclone
            childclone.parentNode = clone
        self._call_user_data_handler(xml.dom.UserDataHandler.NODE_CLONED,
                                     self, clone)
        zwróć clone

    definiuj createDocumentFragment(self):
        d = DocumentFragment()
        d.ownerDocument = self
        zwróć d

    definiuj createElement(self, tagName):
        e = Element(tagName)
        e.ownerDocument = self
        zwróć e

    definiuj createTextNode(self, data):
        jeśli nie jest_instancją(data, tekst):
            podnieś BłądTypu("zawartość węzła musi być łańcuchem")
        t = Text()
        t.data = data
        t.ownerDocument = self
        zwróć t

    definiuj createCDATASection(self, data):
        jeśli nie jest_instancją(data, tekst):
            podnieś BłądTypu("zawartość węzła musi być łańcuchem")
        c = CDATASection()
        c.data = data
        c.ownerDocument = self
        zwróć c

    definiuj createComment(self, data):
        c = Comment(data)
        c.ownerDocument = self
        zwróć c

    definiuj createProcessingInstruction(self, target, data):
        p = ProcessingInstruction(target, data)
        p.ownerDocument = self
        zwróć p

    definiuj createAttribute(self, qName):
        a = Attr(qName)
        a.ownerDocument = self
        a.value = ""
        zwróć a

    definiuj createElementNS(self, namespaceURI, qualifiedName):
        prefix, localName = _nssplit(qualifiedName)
        e = Element(qualifiedName, namespaceURI, prefix)
        e.ownerDocument = self
        zwróć e

    definiuj createAttributeNS(self, namespaceURI, qualifiedName):
        prefix, localName = _nssplit(qualifiedName)
        a = Attr(qualifiedName, namespaceURI, localName, prefix)
        a.ownerDocument = self
        a.value = ""
        zwróć a

    # A couple of implementation-specific helpers to create node types
    # not supported by the W3C DOM specs:

    definiuj _create_entity(self, name, publicId, systemId, notationName):
        e = Entity(name, publicId, systemId, notationName)
        e.ownerDocument = self
        zwróć e

    definiuj _create_notation(self, name, publicId, systemId):
        n = Notation(name, publicId, systemId)
        n.ownerDocument = self
        zwróć n

    definiuj getElementById(self, id):
        jeśli id wewnątrz self._id_cache:
            zwróć self._id_cache[id]
        jeśli nie (self._elem_info albo self._magic_id_count):
            zwróć Nic

        stack = self._id_search_stack
        jeśli stack jest Nic:
            # we never searched before, or the cache has been cleared
            stack = [self.documentElement]
            self._id_search_stack = stack
        albo_jeśli nie stack:
            # Previous search was completed and cache is still valid;
            # no matching node.
            zwróć Nic

        result = Nic
        dopóki stack:
            node = stack.pop()
            # add child elements to stack for continued searching
            stack.extend([child dla child wewnątrz node.childNodes
                          jeśli child.nodeType wewnątrz _nodeTypes_with_children])
            # check this node
            info = self._get_elem_info(node)
            jeśli info:
                # We have to process all ID attributes before
                # returning in order to get all the attributes set to
                # be IDs using Element.setIdAttribute*().
                dla attr wewnątrz node.attributes.values():
                    jeśli attr.namespaceURI:
                        jeśli info.isIdNS(attr.namespaceURI, attr.localName):
                            self._id_cache[attr.value] = node
                            jeśli attr.value == id:
                                result = node
                            albo_jeśli nie node._magic_id_nodes:
                                przerwij
                    albo_jeśli info.isId(attr.name):
                        self._id_cache[attr.value] = node
                        jeśli attr.value == id:
                            result = node
                        albo_jeśli nie node._magic_id_nodes:
                            przerwij
                    albo_jeśli attr._is_id:
                        self._id_cache[attr.value] = node
                        jeśli attr.value == id:
                            result = node
                        albo_jeśli node._magic_id_nodes == 1:
                            przerwij
            albo_jeśli node._magic_id_nodes:
                dla attr wewnątrz node.attributes.values():
                    jeśli attr._is_id:
                        self._id_cache[attr.value] = node
                        jeśli attr.value == id:
                            result = node
            jeśli result jest nie Nic:
                przerwij
        zwróć result

    definiuj getElementsByTagName(self, name):
        zwróć _get_elements_by_tagName_helper(self, name, NodeList())

    definiuj getElementsByTagNameNS(self, namespaceURI, localName):
        zwróć _get_elements_by_tagName_ns_helper(
            self, namespaceURI, localName, NodeList())

    definiuj isSupported(self, feature, version):
        zwróć self.implementation.hasFeature(feature, version)

    definiuj importNode(self, node, deep):
        jeśli node.nodeType == Node.DOCUMENT_NODE:
            podnieś xml.dom.NotSupportedErr("nie można zaimportować węzłów dokumentu")
        albo_jeśli node.nodeType == Node.DOCUMENT_TYPE_NODE:
            podnieś xml.dom.NotSupportedErr("nie można zaimportować węzłów typu dokumentu")
        zwróć _clone_node(node, deep, self)

    definiuj writexml(self, writer, indent="", addindent="", newl="", encoding=Nic,
                 standalone=Nic):
        declarations = []

        jeśli encoding:
            declarations.append(f'encoding="{encoding}"')
        jeśli standalone jest nie Nic:
            declarations.append(f'standalone="{"yes" jeśli standalone inaczej "no"}"')

        writer.write(f'<?xml version="1.0" {" ".join(declarations)}?>{newl}')

        dla node wewnątrz self.childNodes:
            node.writexml(writer, indent, addindent, newl)

    # DOM Level 3 (WD 9 April 2002)

    definiuj renameNode(self, n, namespaceURI, name):
        jeśli n.ownerDocument jest nie self:
            podnieś xml.dom.WrongDocumentErr(
                "nie można zmieniać nazw węzłów z innych dokumentów;\noczekiwano %s,\notrzymano %s" % (self, n.ownerDocument))
        jeśli n.nodeType nie wewnątrz (Node.ELEMENT_NODE, Node.ATTRIBUTE_NODE):
            podnieś xml.dom.NotSupportedErr(
                "renameNode() dotyczy tylko węzłów elementów i atrybutów")
        jeśli namespaceURI != EMPTY_NAMESPACE:
            jeśli ':' wewnątrz name:
                prefix, localName = name.split(':', 1)
                jeśli (  prefix == "xmlns"
                      oraz namespaceURI != xml.dom.XMLNS_NAMESPACE):
                    podnieś xml.dom.NamespaceErr(
                        "niedozwolone użycie prefiksu 'xmlns'")
            inaczej:
                jeśli (  name == "xmlns"
                      oraz namespaceURI != xml.dom.XMLNS_NAMESPACE
                      oraz n.nodeType == Node.ATTRIBUTE_NODE):
                    podnieś xml.dom.NamespaceErr(
                        "niedozwolone użycie atrybutu 'xmlns'")
                prefix = Nic
                localName = name
        inaczej:
            prefix = Nic
            localName = Nic
        jeśli n.nodeType == Node.ATTRIBUTE_NODE:
            element = n.ownerElement
            jeśli element jest nie Nic:
                is_id = n._is_id
                element.removeAttributeNode(n)
        inaczej:
            element = Nic
        n.prefix = prefix
        n._localName = localName
        n.namespaceURI = namespaceURI
        n.nodeName = name
        jeśli n.nodeType == Node.ELEMENT_NODE:
            n.tagName = name
        inaczej:
            # attribute node
            n.name = name
            jeśli element jest nie Nic:
                element.setAttributeNode(n)
                jeśli is_id:
                    element.setIdAttributeNode(n)
        # It's not clear from a semantic perspective whether we should
        # call the user data handlers for the NODE_RENAMED event since
        # we're re-using the existing node.  The draft spec has been
        # interpreted as meaning "no, don't call the handler unless a
        # new node is created."
        zwróć n

defproperty(Document, "documentElement",
            doc="Top-level element of this document.")


definiuj _clone_node(node, deep, newOwnerDocument):
    """
    Clone a node and give it the new owner document.
    Called by Node.cloneNode and Document.importNode
    """
    jeśli node.ownerDocument.isSameNode(newOwnerDocument):
        operation = xml.dom.UserDataHandler.NODE_CLONED
    inaczej:
        operation = xml.dom.UserDataHandler.NODE_IMPORTED
    jeśli node.nodeType == Node.ELEMENT_NODE:
        clone = newOwnerDocument.createElementNS(node.namespaceURI,
                                                 node.nodeName)
        dla attr wewnątrz node.attributes.values():
            clone.setAttributeNS(attr.namespaceURI, attr.nodeName, attr.value)
            a = clone.getAttributeNodeNS(attr.namespaceURI, attr.localName)
            a.specified = attr.specified

        jeśli deep:
            dla child wewnątrz node.childNodes:
                c = _clone_node(child, deep, newOwnerDocument)
                clone.appendChild(c)

    albo_jeśli node.nodeType == Node.DOCUMENT_FRAGMENT_NODE:
        clone = newOwnerDocument.createDocumentFragment()
        jeśli deep:
            dla child wewnątrz node.childNodes:
                c = _clone_node(child, deep, newOwnerDocument)
                clone.appendChild(c)

    albo_jeśli node.nodeType == Node.TEXT_NODE:
        clone = newOwnerDocument.createTextNode(node.data)
    albo_jeśli node.nodeType == Node.CDATA_SECTION_NODE:
        clone = newOwnerDocument.createCDATASection(node.data)
    albo_jeśli node.nodeType == Node.PROCESSING_INSTRUCTION_NODE:
        clone = newOwnerDocument.createProcessingInstruction(node.target,
                                                             node.data)
    albo_jeśli node.nodeType == Node.COMMENT_NODE:
        clone = newOwnerDocument.createComment(node.data)
    albo_jeśli node.nodeType == Node.ATTRIBUTE_NODE:
        clone = newOwnerDocument.createAttributeNS(node.namespaceURI,
                                                   node.nodeName)
        clone.specified = Prawda
        clone.value = node.value
    albo_jeśli node.nodeType == Node.DOCUMENT_TYPE_NODE:
        zapewnij node.ownerDocument jest nie newOwnerDocument
        operation = xml.dom.UserDataHandler.NODE_IMPORTED
        clone = newOwnerDocument.implementation.createDocumentType(
            node.name, node.publicId, node.systemId)
        clone.ownerDocument = newOwnerDocument
        jeśli deep:
            clone.entities._seq = []
            clone.notations._seq = []
            dla n wewnątrz node.notations._seq:
                notation = Notation(n.nodeName, n.publicId, n.systemId)
                notation.ownerDocument = newOwnerDocument
                clone.notations._seq.append(notation)
                jeśli ma_atrybut(n, '_call_user_data_handler'):
                    n._call_user_data_handler(operation, n, notation)
            dla e wewnątrz node.entities._seq:
                entity = Entity(e.nodeName, e.publicId, e.systemId,
                                e.notationName)
                entity.actualEncoding = e.actualEncoding
                entity.encoding = e.encoding
                entity.version = e.version
                entity.ownerDocument = newOwnerDocument
                clone.entities._seq.append(entity)
                jeśli ma_atrybut(e, '_call_user_data_handler'):
                    e._call_user_data_handler(operation, e, entity)
    inaczej:
        # Note the cloning of Document and DocumentType nodes is
        # implementation specific.  minidom handles those cases
        # directly in the cloneNode() methods.
        podnieś xml.dom.NotSupportedErr("nie można zklonować węzła %s" % reprezentacja(node))

    # Check for _call_user_data_handler() since this could conceivably
    # used with other DOM implementations (one of the FourThought
    # DOMs, perhaps?).
    jeśli ma_atrybut(node, '_call_user_data_handler'):
        node._call_user_data_handler(operation, node, clone)
    zwróć clone


definiuj _nssplit(qualifiedName):
    fields = qualifiedName.split(':', 1)
    jeśli długość(fields) == 2:
        zwróć fields
    inaczej:
        zwróć (Nic, fields[0])


definiuj _do_pulldom_parse(func, args, kwargs):
    events = func(*args, **kwargs)
    toktype, rootNode = events.getEvent()
    events.expandNode(rootNode)
    events.clear()
    zwróć rootNode

definiuj parse(file, parser=Nic, bufsize=Nic):
    """Parse a file into a DOM by filename or file object."""
    jeśli parser jest Nic oraz nie bufsize:
        od xml.dom importuj expatbuilder
        zwróć expatbuilder.parse(file)
    inaczej:
        od xml.dom importuj pulldom
        zwróć _do_pulldom_parse(pulldom.parse, (file,),
            {'parser': parser, 'bufsize': bufsize})

definiuj parseString(string, parser=Nic):
    """Parse a file into a DOM from a string."""
    jeśli parser jest Nic:
        od xml.dom importuj expatbuilder
        zwróć expatbuilder.parseString(string)
    inaczej:
        od xml.dom importuj pulldom
        zwróć _do_pulldom_parse(pulldom.parseString, (string,),
                                 {'parser': parser})

definiuj getDOMImplementation(features=Nic):
    jeśli features:
        jeśli jest_instancją(features, tekst):
            features = domreg._parse_feature_string(features)
        dla f, v wewnątrz features:
            jeśli nie Document.implementation.hasFeature(f, v):
                zwróć Nic
    zwróć Document.implementation
