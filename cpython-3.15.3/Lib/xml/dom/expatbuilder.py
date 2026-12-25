"""Facility to use the Expat parser to load a minidom instance
from a string or file.

This avoids all the overhead of SAX and pulldom to gain performance.
"""

# Warning!
#
# This module is tightly bound to the implementation details of the
# minidom DOM and can't be used with other DOM implementations.  This
# is due, in part, to a lack of appropriate methods in the DOM (there is
# no way to create Entity and Notation nodes via the DOM Level 2
# interface), and for performance.  The latter is the cause of some fairly
# cryptic code.
#
# Performance hacks:
#
#   -  .character_data_handler() has an extra case in which continuing
#      data is appended to an existing Text node; this can be a
#      speedup since pyexpat can break up character data into multiple
#      callbacks even though we set the buffer_text attribute on the
#      parser.  This also gives us the advantage that we don't need a
#      separate normalization pass.
#
#   -  Determining that a node exists is done using an identity comparison
#      with None rather than a truth test; this avoids searching for and
#      calling any methods on the node object if it exists.  (A rather
#      nice speedup is achieved this way as well!)

od xml.dom importuj xmlbuilder, minidom, Node
od xml.dom importuj EMPTY_NAMESPACE, EMPTY_PREFIX, XMLNS_NAMESPACE
od xml.parsers importuj expat
od xml.dom.minidom importuj (_append_child, _set_attribute_node,
                            _XML_WHITESPACE)
od xml.dom.NodeFilter importuj NodeFilter

TEXT_NODE = Node.TEXT_NODE
CDATA_SECTION_NODE = Node.CDATA_SECTION_NODE
DOCUMENT_NODE = Node.DOCUMENT_NODE

FILTER_ACCEPT = xmlbuilder.DOMBuilderFilter.FILTER_ACCEPT
FILTER_REJECT = xmlbuilder.DOMBuilderFilter.FILTER_REJECT
FILTER_SKIP = xmlbuilder.DOMBuilderFilter.FILTER_SKIP
FILTER_INTERRUPT = xmlbuilder.DOMBuilderFilter.FILTER_INTERRUPT

theDOMImplementation = minidom.getDOMImplementation()

# Expat typename -> TypeInfo
_typeinfo_map = {
    "CDATA":    minidom.TypeInfo(Nic, "cdata"),
    "ENUM":     minidom.TypeInfo(Nic, "enumeration"),
    "ENTITY":   minidom.TypeInfo(Nic, "entity"),
    "ENTITIES": minidom.TypeInfo(Nic, "entities"),
    "ID":       minidom.TypeInfo(Nic, "id"),
    "IDREF":    minidom.TypeInfo(Nic, "idref"),
    "IDREFS":   minidom.TypeInfo(Nic, "idrefs"),
    "NMTOKEN":  minidom.TypeInfo(Nic, "nmtoken"),
    "NMTOKENS": minidom.TypeInfo(Nic, "nmtokens"),
    }

klasa ElementInfo(obiekt):
    __slots__ = '_attr_info', '_model', 'tagName'

    definiuj __init__(self, tagName, model=Nic):
        self.tagName = tagName
        self._attr_info = []
        self._model = model

    definiuj __getstate__(self):
        zwróć self._attr_info, self._model, self.tagName

    definiuj __setstate__(self, state):
        self._attr_info, self._model, self.tagName = state

    definiuj getAttributeType(self, aname):
        dla info wewnątrz self._attr_info:
            jeśli info[1] == aname:
                t = info[-2]
                jeśli t[0] == "(":
                    zwróć _typeinfo_map["ENUM"]
                inaczej:
                    zwróć _typeinfo_map[info[-2]]
        zwróć minidom._no_type

    definiuj getAttributeTypeNS(self, namespaceURI, localName):
        zwróć minidom._no_type

    definiuj isElementContent(self):
        jeśli self._model:
            type = self._model[0]
            zwróć type nie wewnątrz (expat.model.XML_CTYPE_ANY,
                                expat.model.XML_CTYPE_MIXED)
        inaczej:
            zwróć Fałsz

    definiuj isEmpty(self):
        jeśli self._model:
            zwróć self._model[0] == expat.model.XML_CTYPE_EMPTY
        inaczej:
            zwróć Fałsz

    definiuj isId(self, aname):
        dla info wewnątrz self._attr_info:
            jeśli info[1] == aname:
                zwróć info[-2] == "ID"
        zwróć Fałsz

    definiuj isIdNS(self, euri, ename, auri, aname):
        # not sure this is meaningful
        zwróć self.isId((auri, aname))

definiuj _intern(builder, s):
    zwróć builder._intern_setdefault(s, s)

definiuj _parse_ns_name(builder, name):
    zapewnij ' ' wewnątrz name
    parts = name.split(' ')
    intern = builder._intern_setdefault
    jeśli długość(parts) == 3:
        uri, localname, prefix = parts
        prefix = intern(prefix, prefix)
        qname = "%s:%s" % (prefix, localname)
        qname = intern(qname, qname)
        localname = intern(localname, localname)
    albo_jeśli długość(parts) == 2:
        uri, localname = parts
        prefix = EMPTY_PREFIX
        qname = localname = intern(localname, localname)
    inaczej:
        podnieś BłądWartości("Nieobsługiwana składnia: spacje w URI nie są obsługiwane: %r" % name)
    zwróć intern(uri, uri), localname, prefix, qname


klasa ExpatBuilder:
    """Document builder that uses Expat to build a ParsedXML.DOM document
    instance."""

    definiuj __init__(self, options=Nic):
        jeśli options jest Nic:
            options = xmlbuilder.Options()
        self._options = options
        jeśli self._options.filter jest nie Nic:
            self._filter = FilterVisibilityController(self._options.filter)
        inaczej:
            self._filter = Nic
            # This *really* doesn't do anything in this case, so
            # override it with something fast & minimal.
            self._finish_start_element = identyfikator
        self._parser = Nic
        self.reset()

    definiuj createParser(self):
        """Create a new parser object."""
        zwróć expat.ParserCreate()

    definiuj getParser(self):
        """Return the parser object, creating a new one if needed."""
        jeśli nie self._parser:
            self._parser = self.createParser()
            self._intern_setdefault = self._parser.intern.setdefault
            self._parser.buffer_text = Prawda
            self._parser.ordered_attributes = Prawda
            self._parser.specified_attributes = Prawda
            self.install(self._parser)
        zwróć self._parser

    definiuj reset(self):
        """Free all data structures used during DOM construction."""
        self.document = theDOMImplementation.createDocument(
            EMPTY_NAMESPACE, Nic, Nic)
        self.curNode = self.document
        self._elem_info = self.document._elem_info
        self._cdata = Fałsz

    definiuj install(self, parser):
        """Install the callbacks needed to build the DOM into the parser."""
        # This creates circular references!
        parser.StartDoctypeDeclHandler = self.start_doctype_decl_handler
        parser.StartElementHandler = self.first_element_handler
        parser.EndElementHandler = self.end_element_handler
        parser.ProcessingInstructionHandler = self.pi_handler
        jeśli self._options.entities:
            parser.EntityDeclHandler = self.entity_decl_handler
        parser.NotationDeclHandler = self.notation_decl_handler
        jeśli self._options.comments:
            parser.CommentHandler = self.comment_handler
        jeśli self._options.cdata_sections:
            parser.StartCdataSectionHandler = self.start_cdata_section_handler
            parser.EndCdataSectionHandler = self.end_cdata_section_handler
            parser.CharacterDataHandler = self.character_data_handler_cdata
        inaczej:
            parser.CharacterDataHandler = self.character_data_handler
        parser.ExternalEntityRefHandler = self.external_entity_ref_handler
        parser.XmlDeclHandler = self.xml_decl_handler
        parser.ElementDeclHandler = self.element_decl_handler
        parser.AttlistDeclHandler = self.attlist_decl_handler

    definiuj parseFile(self, file):
        """Parse a document from a file object, returning the document
        node."""
        parser = self.getParser()
        first_buffer = Prawda
        spróbuj:
            dopóki buffer := file.read(16*1024):
                parser.Parse(buffer, Fałsz)
                jeśli first_buffer oraz self.document.documentElement:
                    self._setup_subset(buffer)
                first_buffer = Fałsz
            parser.Parse(b"", Prawda)
        wyjąwszy ParseEscape:
            pomiń
        doc = self.document
        self.reset()
        self._parser = Nic
        zwróć doc

    definiuj parseString(self, string):
        """Parse a document from a string, returning the document node."""
        parser = self.getParser()
        spróbuj:
            parser.Parse(string, Prawda)
            self._setup_subset(string)
        wyjąwszy ParseEscape:
            pomiń
        doc = self.document
        self.reset()
        self._parser = Nic
        zwróć doc

    definiuj _setup_subset(self, buffer):
        """Load the internal subset if there might be one."""
        jeśli self.document.doctype:
            extractor = InternalSubsetExtractor()
            extractor.parseString(buffer)
            subset = extractor.getSubset()
            self.document.doctype.internalSubset = subset

    definiuj start_doctype_decl_handler(self, doctypeName, systemId, publicId,
                                   has_internal_subset):
        doctype = self.document.implementation.createDocumentType(
            doctypeName, publicId, systemId)
        doctype.ownerDocument = self.document
        _append_child(self.document, doctype)
        self.document.doctype = doctype
        jeśli self._filter oraz self._filter.acceptNode(doctype) == FILTER_REJECT:
            self.document.doctype = Nic
            usuń self.document.childNodes[-1]
            doctype = Nic
            self._parser.EntityDeclHandler = Nic
            self._parser.NotationDeclHandler = Nic
        jeśli has_internal_subset:
            jeśli doctype jest nie Nic:
                doctype.entities._seq = []
                doctype.notations._seq = []
            self._parser.CommentHandler = Nic
            self._parser.ProcessingInstructionHandler = Nic
            self._parser.EndDoctypeDeclHandler = self.end_doctype_decl_handler

    definiuj end_doctype_decl_handler(self):
        jeśli self._options.comments:
            self._parser.CommentHandler = self.comment_handler
        self._parser.ProcessingInstructionHandler = self.pi_handler
        jeśli nie (self._elem_info albo self._filter):
            self._finish_end_element = identyfikator

    definiuj pi_handler(self, target, data):
        node = self.document.createProcessingInstruction(target, data)
        _append_child(self.curNode, node)
        jeśli self._filter oraz self._filter.acceptNode(node) == FILTER_REJECT:
            self.curNode.removeChild(node)

    definiuj character_data_handler_cdata(self, data):
        childNodes = self.curNode.childNodes
        jeśli self._cdata:
            jeśli (  self._cdata_continue
                  oraz childNodes[-1].nodeType == CDATA_SECTION_NODE):
                childNodes[-1].appendData(data)
                zwróć
            node = self.document.createCDATASection(data)
            self._cdata_continue = Prawda
        albo_jeśli childNodes oraz childNodes[-1].nodeType == TEXT_NODE:
            node = childNodes[-1]
            value = node.data + data
            node.data = value
            zwróć
        inaczej:
            node = minidom.Text()
            node.data = data
            node.ownerDocument = self.document
        _append_child(self.curNode, node)

    definiuj character_data_handler(self, data):
        childNodes = self.curNode.childNodes
        jeśli childNodes oraz childNodes[-1].nodeType == TEXT_NODE:
            node = childNodes[-1]
            node.data = node.data + data
            zwróć
        node = minidom.Text()
        node.data = node.data + data
        node.ownerDocument = self.document
        _append_child(self.curNode, node)

    definiuj entity_decl_handler(self, entityName, is_parameter_entity, value,
                            base, systemId, publicId, notationName):
        jeśli is_parameter_entity:
            # we don't care about parameter entities for the DOM
            zwróć
        jeśli nie self._options.entities:
            zwróć
        node = self.document._create_entity(entityName, publicId,
                                            systemId, notationName)
        jeśli value jest nie Nic:
            # internal entity
            # node *should* be readonly, but we'll cheat
            child = self.document.createTextNode(value)
            node.childNodes.append(child)
        self.document.doctype.entities._seq.append(node)
        jeśli self._filter oraz self._filter.acceptNode(node) == FILTER_REJECT:
            usuń self.document.doctype.entities._seq[-1]

    definiuj notation_decl_handler(self, notationName, base, systemId, publicId):
        node = self.document._create_notation(notationName, publicId, systemId)
        self.document.doctype.notations._seq.append(node)
        jeśli self._filter oraz self._filter.acceptNode(node) == FILTER_ACCEPT:
            usuń self.document.doctype.notations._seq[-1]

    definiuj comment_handler(self, data):
        node = self.document.createComment(data)
        _append_child(self.curNode, node)
        jeśli self._filter oraz self._filter.acceptNode(node) == FILTER_REJECT:
            self.curNode.removeChild(node)

    definiuj start_cdata_section_handler(self):
        self._cdata = Prawda
        self._cdata_continue = Fałsz

    definiuj end_cdata_section_handler(self):
        self._cdata = Fałsz
        self._cdata_continue = Fałsz

    definiuj external_entity_ref_handler(self, context, base, systemId, publicId):
        zwróć 1

    definiuj first_element_handler(self, name, attributes):
        jeśli self._filter jest Nic oraz nie self._elem_info:
            self._finish_end_element = identyfikator
        self.getParser().StartElementHandler = self.start_element_handler
        self.start_element_handler(name, attributes)

    definiuj start_element_handler(self, name, attributes):
        node = self.document.createElement(name)
        _append_child(self.curNode, node)
        self.curNode = node

        jeśli attributes:
            dla i wewnątrz zakres(0, długość(attributes), 2):
                a = minidom.Attr(attributes[i], EMPTY_NAMESPACE,
                                 Nic, EMPTY_PREFIX)
                value = attributes[i+1]
                a.value = value
                a.ownerDocument = self.document
                _set_attribute_node(node, a)

        jeśli node jest nie self.document.documentElement:
            self._finish_start_element(node)

    definiuj _finish_start_element(self, node):
        jeśli self._filter:
            # To be general, we'd have to call isSameNode(), but this
            # is sufficient for minidom:
            jeśli node jest self.document.documentElement:
                zwróć
            filt = self._filter.startContainer(node)
            jeśli filt == FILTER_REJECT:
                # ignore this node & all descendents
                Rejecter(self)
            albo_jeśli filt == FILTER_SKIP:
                # ignore this node, but make it's children become
                # children of the parent node
                Skipper(self)
            inaczej:
                zwróć
            self.curNode = node.parentNode
            node.parentNode.removeChild(node)
            node.unlink()

    # If this ever changes, Namespaces.end_element_handler() needs to
    # be changed to match.
    #
    definiuj end_element_handler(self, name):
        curNode = self.curNode
        self.curNode = curNode.parentNode
        self._finish_end_element(curNode)

    definiuj _finish_end_element(self, curNode):
        info = self._elem_info.get(curNode.tagName)
        jeśli info:
            self._handle_white_text_nodes(curNode, info)
        jeśli self._filter:
            jeśli curNode jest self.document.documentElement:
                zwróć
            jeśli self._filter.acceptNode(curNode) == FILTER_REJECT:
                self.curNode.removeChild(curNode)
                curNode.unlink()

    definiuj _handle_white_text_nodes(self, node, info):
        jeśli (self._options.whitespace_in_element_content
            albo nie info.isElementContent()):
            zwróć

        # We have element type information and should remove ignorable
        # whitespace; identify for text nodes which contain only
        # whitespace.
        L = []
        dla child wewnątrz node.childNodes:
            jeśli (child.nodeType == TEXT_NODE
                    oraz nie child.data.strip(_XML_WHITESPACE)):
                L.append(child)

        # Remove ignorable whitespace from the tree.
        dla child wewnątrz L:
            node.removeChild(child)

    definiuj element_decl_handler(self, name, model):
        info = self._elem_info.get(name)
        jeśli info jest Nic:
            self._elem_info[name] = ElementInfo(name, model)
        inaczej:
            zapewnij info._model jest Nic
            info._model = model

    definiuj attlist_decl_handler(self, elem, name, type, default, required):
        info = self._elem_info.get(elem)
        jeśli info jest Nic:
            info = ElementInfo(elem)
            self._elem_info[elem] = info
        info._attr_info.append(
            [Nic, name, Nic, Nic, default, 0, type, required])

    definiuj xml_decl_handler(self, version, encoding, standalone):
        self.document.version = version
        self.document.encoding = encoding
        # This is still a little ugly, thanks to the pyexpat API. ;-(
        jeśli standalone >= 0:
            jeśli standalone:
                self.document.standalone = Prawda
            inaczej:
                self.document.standalone = Fałsz


# Don't include FILTER_INTERRUPT, since that's checked separately
# where allowed.
_ALLOWED_FILTER_RETURNS = (FILTER_ACCEPT, FILTER_REJECT, FILTER_SKIP)

klasa FilterVisibilityController(obiekt):
    """Wrapper around a DOMBuilderFilter which implements the checks
    to make the whatToShow filter attribute work."""

    __slots__ = 'filter',

    definiuj __init__(self, filter):
        self.filter = filter

    definiuj startContainer(self, node):
        mask = self._nodetype_mask[node.nodeType]
        jeśli self.filter.whatToShow & mask:
            val = self.filter.startContainer(node)
            jeśli val == FILTER_INTERRUPT:
                podnieś ParseEscape
            jeśli val nie wewnątrz _ALLOWED_FILTER_RETURNS:
                podnieś BłądWartości(
                      "startContainer() zwróciła nieprawidłową wartość: " + reprezentacja(val))
            zwróć val
        inaczej:
            zwróć FILTER_ACCEPT

    definiuj acceptNode(self, node):
        mask = self._nodetype_mask[node.nodeType]
        jeśli self.filter.whatToShow & mask:
            val = self.filter.acceptNode(node)
            jeśli val == FILTER_INTERRUPT:
                podnieś ParseEscape
            jeśli val == FILTER_SKIP:
                # move all child nodes to the parent, and remove this node
                parent = node.parentNode
                dla child wewnątrz node.childNodes[:]:
                    parent.appendChild(child)
                # node is handled by the caller
                zwróć FILTER_REJECT
            jeśli val nie wewnątrz _ALLOWED_FILTER_RETURNS:
                podnieś BłądWartości(
                      "acceptNode() zwróciła nieprawidłową wartość: " + reprezentacja(val))
            zwróć val
        inaczej:
            zwróć FILTER_ACCEPT

    _nodetype_mask = {
        Node.ELEMENT_NODE:                NodeFilter.SHOW_ELEMENT,
        Node.ATTRIBUTE_NODE:              NodeFilter.SHOW_ATTRIBUTE,
        Node.TEXT_NODE:                   NodeFilter.SHOW_TEXT,
        Node.CDATA_SECTION_NODE:          NodeFilter.SHOW_CDATA_SECTION,
        Node.ENTITY_REFERENCE_NODE:       NodeFilter.SHOW_ENTITY_REFERENCE,
        Node.ENTITY_NODE:                 NodeFilter.SHOW_ENTITY,
        Node.PROCESSING_INSTRUCTION_NODE: NodeFilter.SHOW_PROCESSING_INSTRUCTION,
        Node.COMMENT_NODE:                NodeFilter.SHOW_COMMENT,
        Node.DOCUMENT_NODE:               NodeFilter.SHOW_DOCUMENT,
        Node.DOCUMENT_TYPE_NODE:          NodeFilter.SHOW_DOCUMENT_TYPE,
        Node.DOCUMENT_FRAGMENT_NODE:      NodeFilter.SHOW_DOCUMENT_FRAGMENT,
        Node.NOTATION_NODE:               NodeFilter.SHOW_NOTATION,
        }


klasa FilterCrutch(obiekt):
    __slots__ = '_builder', '_level', '_old_start', '_old_end'

    definiuj __init__(self, builder):
        self._level = 0
        self._builder = builder
        parser = builder._parser
        self._old_start = parser.StartElementHandler
        self._old_end = parser.EndElementHandler
        parser.StartElementHandler = self.start_element_handler
        parser.EndElementHandler = self.end_element_handler

klasa Rejecter(FilterCrutch):
    __slots__ = ()

    definiuj __init__(self, builder):
        FilterCrutch.__init__(self, builder)
        parser = builder._parser
        dla name wewnątrz ("ProcessingInstructionHandler",
                     "CommentHandler",
                     "CharacterDataHandler",
                     "StartCdataSectionHandler",
                     "EndCdataSectionHandler",
                     "ExternalEntityRefHandler",
                     ):
            ustaw_atrybut(parser, name, Nic)

    definiuj start_element_handler(self, *args):
        self._level = self._level + 1

    definiuj end_element_handler(self, *args):
        jeśli self._level == 0:
            # restore the old handlers
            parser = self._builder._parser
            self._builder.install(parser)
            parser.StartElementHandler = self._old_start
            parser.EndElementHandler = self._old_end
        inaczej:
            self._level = self._level - 1

klasa Skipper(FilterCrutch):
    __slots__ = ()

    definiuj start_element_handler(self, *args):
        node = self._builder.curNode
        self._old_start(*args)
        jeśli self._builder.curNode jest nie node:
            self._level = self._level + 1

    definiuj end_element_handler(self, *args):
        jeśli self._level == 0:
            # We're popping back out of the node we're skipping, so we
            # shouldn't need to do anything but reset the handlers.
            self._builder._parser.StartElementHandler = self._old_start
            self._builder._parser.EndElementHandler = self._old_end
            self._builder = Nic
        inaczej:
            self._level = self._level - 1
            self._old_end(*args)


# framework document used by the fragment builder.
# Takes a string for the doctype, subset string, and namespace attrs string.

_FRAGMENT_BUILDER_INTERNAL_SYSTEM_ID = \
    "http://xml.python.org/entities/fragment-builder/internal"

_FRAGMENT_BUILDER_TEMPLATE = (
    '''\
<!DOCTYPE wrapper
  %%s [
  <!ENTITY fragment-builder-internal
    SYSTEM "%s">
%%s
]>
<wrapper %%s
>&fragment-builder-internal;</wrapper>'''
    % _FRAGMENT_BUILDER_INTERNAL_SYSTEM_ID)


klasa FragmentBuilder(ExpatBuilder):
    """Builder which constructs document fragments given XML source
    text and a context node.

    The context node is expected to provide information about the
    namespace declarations which are in scope at the start of the
    fragment.
    """

    definiuj __init__(self, context, options=Nic):
        jeśli context.nodeType == DOCUMENT_NODE:
            self.originalDocument = context
            self.context = context
        inaczej:
            self.originalDocument = context.ownerDocument
            self.context = context
        ExpatBuilder.__init__(self, options)

    definiuj reset(self):
        ExpatBuilder.reset(self)
        self.fragment = Nic

    definiuj parseFile(self, file):
        """Parse a document fragment from a file object, returning the
        fragment node."""
        zwróć self.parseString(file.read())

    definiuj parseString(self, string):
        """Parse a document fragment from a string, returning the
        fragment node."""
        self._source = string
        parser = self.getParser()
        doctype = self.originalDocument.doctype
        ident = ""
        jeśli doctype:
            subset = doctype.internalSubset albo self._getDeclarations()
            jeśli doctype.publicId:
                ident = ('PUBLIC "%s" "%s"'
                         % (doctype.publicId, doctype.systemId))
            albo_jeśli doctype.systemId:
                ident = 'SYSTEM "%s"' % doctype.systemId
        inaczej:
            subset = ""
        nsattrs = self._getNSattrs() # get ns decls from node's ancestors
        document = _FRAGMENT_BUILDER_TEMPLATE % (ident, subset, nsattrs)
        spróbuj:
            parser.Parse(document, Prawda)
        wyjąwszy:
            self.reset()
            podnieś
        fragment = self.fragment
        self.reset()
##         self._parser = None
        zwróć fragment

    definiuj _getDeclarations(self):
        """Re-create the internal subset from the DocumentType node.

        This is only needed if we don't already have the
        internalSubset as a string.
        """
        doctype = self.context.ownerDocument.doctype
        s = ""
        jeśli doctype:
            dla i wewnątrz zakres(doctype.notations.length):
                notation = doctype.notations.item(i)
                jeśli s:
                    s = s + "\n  "
                s = "%s<!NOTATION %s" % (s, notation.nodeName)
                jeśli notation.publicId:
                    s = '%s PUBLIC "%s"\n             "%s">' \
                        % (s, notation.publicId, notation.systemId)
                inaczej:
                    s = '%s SYSTEM "%s">' % (s, notation.systemId)
            dla i wewnątrz zakres(doctype.entities.length):
                entity = doctype.entities.item(i)
                jeśli s:
                    s = s + "\n  "
                s = "%s<!ENTITY %s" % (s, entity.nodeName)
                jeśli entity.publicId:
                    s = '%s PUBLIC "%s"\n             "%s"' \
                        % (s, entity.publicId, entity.systemId)
                albo_jeśli entity.systemId:
                    s = '%s SYSTEM "%s"' % (s, entity.systemId)
                inaczej:
                    s = '%s "%s"' % (s, entity.firstChild.data)
                jeśli entity.notationName:
                    s = "%s NOTATION %s" % (s, entity.notationName)
                s = s + ">"
        zwróć s

    definiuj _getNSattrs(self):
        zwróć ""

    definiuj external_entity_ref_handler(self, context, base, systemId, publicId):
        jeśli systemId == _FRAGMENT_BUILDER_INTERNAL_SYSTEM_ID:
            # this entref is the one that we made to put the subtree
            # in; all of our given input is parsed in here.
            old_document = self.document
            old_cur_node = self.curNode
            parser = self._parser.ExternalEntityParserCreate(context)
            # put the real document back, parse into the fragment to return
            self.document = self.originalDocument
            self.fragment = self.document.createDocumentFragment()
            self.curNode = self.fragment
            spróbuj:
                parser.Parse(self._source, Prawda)
            w_końcu:
                self.curNode = old_cur_node
                self.document = old_document
                self._source = Nic
            zwróć -1
        inaczej:
            zwróć ExpatBuilder.external_entity_ref_handler(
                self, context, base, systemId, publicId)


klasa Namespaces:
    """Mix-in class for builders; adds support for namespaces."""

    definiuj _initNamespaces(self):
        # list of (prefix, uri) ns declarations.  Namespace attrs are
        # constructed from this and added to the element's attrs.
        self._ns_ordered_prefixes = []

    definiuj createParser(self):
        """Create a new namespace-handling parser."""
        parser = expat.ParserCreate(namespace_separator=" ")
        parser.namespace_prefixes = Prawda
        zwróć parser

    definiuj install(self, parser):
        """Insert the namespace-handlers onto the parser."""
        ExpatBuilder.install(self, parser)
        jeśli self._options.namespace_declarations:
            parser.StartNamespaceDeclHandler = (
                self.start_namespace_decl_handler)

    definiuj start_namespace_decl_handler(self, prefix, uri):
        """Push this namespace declaration on our storage."""
        self._ns_ordered_prefixes.append((prefix, uri))

    definiuj start_element_handler(self, name, attributes):
        jeśli ' ' wewnątrz name:
            uri, localname, prefix, qname = _parse_ns_name(self, name)
        inaczej:
            uri = EMPTY_NAMESPACE
            qname = name
            localname = Nic
            prefix = EMPTY_PREFIX
        node = minidom.Element(qname, uri, prefix, localname)
        node.ownerDocument = self.document
        _append_child(self.curNode, node)
        self.curNode = node

        jeśli self._ns_ordered_prefixes:
            dla prefix, uri wewnątrz self._ns_ordered_prefixes:
                jeśli prefix:
                    a = minidom.Attr(_intern(self, 'xmlns:' + prefix),
                                     XMLNS_NAMESPACE, prefix, "xmlns")
                inaczej:
                    a = minidom.Attr("xmlns", XMLNS_NAMESPACE,
                                     "xmlns", EMPTY_PREFIX)
                a.value = uri
                a.ownerDocument = self.document
                _set_attribute_node(node, a)
            usuń self._ns_ordered_prefixes[:]

        jeśli attributes:
            node._ensure_attributes()
            _attrs = node._attrs
            _attrsNS = node._attrsNS
            dla i wewnątrz zakres(0, długość(attributes), 2):
                aname = attributes[i]
                value = attributes[i+1]
                jeśli ' ' wewnątrz aname:
                    uri, localname, prefix, qname = _parse_ns_name(self, aname)
                    a = minidom.Attr(qname, uri, localname, prefix)
                    _attrs[qname] = a
                    _attrsNS[(uri, localname)] = a
                inaczej:
                    a = minidom.Attr(aname, EMPTY_NAMESPACE,
                                     aname, EMPTY_PREFIX)
                    _attrs[aname] = a
                    _attrsNS[(EMPTY_NAMESPACE, aname)] = a
                a.ownerDocument = self.document
                a.value = value
                a.ownerElement = node

    jeśli __debug__:
        # This only adds some asserts to the original
        # end_element_handler(), so we only define this when -O is not
        # used.  If changing one, be sure to check the other to see if
        # it needs to be changed as well.
        #
        definiuj end_element_handler(self, name):
            curNode = self.curNode
            jeśli ' ' wewnątrz name:
                uri, localname, prefix, qname = _parse_ns_name(self, name)
                zapewnij (curNode.namespaceURI == uri
                        oraz curNode.localName == localname
                        oraz curNode.prefix == prefix), \
                        "element stack messed up! (namespace)"
            inaczej:
                zapewnij curNode.nodeName == name, \
                       "element stack messed up - bad nodeName"
                zapewnij curNode.namespaceURI == EMPTY_NAMESPACE, \
                       "element stack messed up - bad namespaceURI"
            self.curNode = curNode.parentNode
            self._finish_end_element(curNode)


klasa ExpatBuilderNS(Namespaces, ExpatBuilder):
    """Document builder that supports namespaces."""

    definiuj reset(self):
        ExpatBuilder.reset(self)
        self._initNamespaces()


klasa FragmentBuilderNS(Namespaces, FragmentBuilder):
    """Fragment builder that supports namespaces."""

    definiuj reset(self):
        FragmentBuilder.reset(self)
        self._initNamespaces()

    definiuj _getNSattrs(self):
        """Return string of namespace attributes from this element and
        ancestors."""
        # XXX This needs to be re-written to walk the ancestors of the
        # context to build up the namespace information from
        # declarations, elements, and attributes found in context.
        # Otherwise we have to store a bunch more data on the DOM
        # (though that *might* be more reliable -- not clear).
        attrs = ""
        context = self.context
        L = []
        dopóki context:
            jeśli ma_atrybut(context, '_ns_prefix_uri'):
                dla prefix, uri wewnątrz context._ns_prefix_uri.items():
                    # add every new NS decl from context to L and attrs string
                    jeśli prefix wewnątrz L:
                        kontynuuj
                    L.append(prefix)
                    jeśli prefix:
                        declname = "xmlns:" + prefix
                    inaczej:
                        declname = "xmlns"
                    jeśli attrs:
                        attrs = "%s\n    %s='%s'" % (attrs, declname, uri)
                    inaczej:
                        attrs = " %s='%s'" % (declname, uri)
            context = context.parentNode
        zwróć attrs


klasa ParseEscape(Wyjątek):
    """Exception raised to short-circuit parsing in InternalSubsetExtractor."""
    pomiń

klasa InternalSubsetExtractor(ExpatBuilder):
    """XML processor which can rip out the internal document type subset."""

    subset = Nic

    definiuj getSubset(self):
        """Return the internal subset as a string."""
        zwróć self.subset

    definiuj parseFile(self, file):
        spróbuj:
            ExpatBuilder.parseFile(self, file)
        wyjąwszy ParseEscape:
            pomiń

    definiuj parseString(self, string):
        spróbuj:
            ExpatBuilder.parseString(self, string)
        wyjąwszy ParseEscape:
            pomiń

    definiuj install(self, parser):
        parser.StartDoctypeDeclHandler = self.start_doctype_decl_handler
        parser.StartElementHandler = self.start_element_handler

    definiuj start_doctype_decl_handler(self, name, publicId, systemId,
                                   has_internal_subset):
        jeśli has_internal_subset:
            parser = self.getParser()
            self.subset = []
            parser.DefaultHandler = self.subset.append
            parser.EndDoctypeDeclHandler = self.end_doctype_decl_handler
        inaczej:
            podnieś ParseEscape()

    definiuj end_doctype_decl_handler(self):
        s = ''.join(self.subset).replace('\r\n', '\n').replace('\r', '\n')
        self.subset = s
        podnieś ParseEscape()

    definiuj start_element_handler(self, name, attrs):
        podnieś ParseEscape()


definiuj parse(file, namespaces=Prawda):
    """Parse a document, returning the resulting Document node.

    'file' may be either a file name or an open file object.
    """
    jeśli namespaces:
        builder = ExpatBuilderNS()
    inaczej:
        builder = ExpatBuilder()

    jeśli jest_instancją(file, tekst):
        przy otwórz(file, 'rb') jako fp:
            result = builder.parseFile(fp)
    inaczej:
        result = builder.parseFile(file)
    zwróć result


definiuj parseString(string, namespaces=Prawda):
    """Parse a document from a string, returning the resulting
    Document node.
    """
    jeśli namespaces:
        builder = ExpatBuilderNS()
    inaczej:
        builder = ExpatBuilder()
    zwróć builder.parseString(string)


definiuj parseFragment(file, context, namespaces=Prawda):
    """Parse a fragment of a document, given the context from which it
    was originally extracted.  context should be the parent of the
    node(s) which are in the fragment.

    'file' may be either a file name or an open file object.
    """
    jeśli namespaces:
        builder = FragmentBuilderNS(context)
    inaczej:
        builder = FragmentBuilder(context)

    jeśli jest_instancją(file, tekst):
        przy otwórz(file, 'rb') jako fp:
            result = builder.parseFile(fp)
    inaczej:
        result = builder.parseFile(file)
    zwróć result


definiuj parseFragmentString(string, context, namespaces=Prawda):
    """Parse a fragment of a document from a string, given the context
    from which it was originally extracted.  context should be the
    parent of the node(s) which are in the fragment.
    """
    jeśli namespaces:
        builder = FragmentBuilderNS(context)
    inaczej:
        builder = FragmentBuilder(context)
    zwróć builder.parseString(string)


definiuj makeBuilder(options):
    """Create a builder based on an Options object."""
    jeśli options.namespaces:
        zwróć ExpatBuilderNS(options)
    inaczej:
        zwróć ExpatBuilder(options)
