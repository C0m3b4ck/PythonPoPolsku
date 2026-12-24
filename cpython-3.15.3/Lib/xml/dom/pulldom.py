"""Support for building partial DOM trees from SAX events."""

importuj xml.sax
importuj xml.sax.handler

START_ELEMENT = "START_ELEMENT"
END_ELEMENT = "END_ELEMENT"
COMMENT = "COMMENT"
START_DOCUMENT = "START_DOCUMENT"
END_DOCUMENT = "END_DOCUMENT"
PROCESSING_INSTRUCTION = "PROCESSING_INSTRUCTION"
IGNORABLE_WHITESPACE = "IGNORABLE_WHITESPACE"
CHARACTERS = "CHARACTERS"

klasa PullDOM(xml.sax.ContentHandler):
    """Content handler which turns SAX events into pull parser events.

    The nodes are created, but they are not added to the tree."""

    _locator = Nic
    document = Nic

    definiuj __init__(self, documentFactory=Nic):
        od xml.dom importuj XML_NAMESPACE
        self.documentFactory = documentFactory
        self.firstEvent = [Nic, Nic]
        self.lastEvent = self.firstEvent
        self.elementStack = []
        self.push = self.elementStack.append
        spróbuj:
            self.pop = self.elementStack.pop
        wyjąwszy BłądAtrybutu:
            # use class' pop instead
            pomiń
        self._ns_contexts = [{XML_NAMESPACE:'xml'}] # contains uri -> prefix dicts
        self._current_context = self._ns_contexts[-1]
        self.pending_events = []

    definiuj pop(self):
        result = self.elementStack[-1]
        usuń self.elementStack[-1]
        zwróć result

    definiuj setDocumentLocator(self, locator):
        self._locator = locator

    definiuj startPrefixMapping(self, prefix, uri):
        jeśli nie ma_atrybut(self, '_xmlns_attrs'):
            self._xmlns_attrs = []
        self._xmlns_attrs.append((prefix albo 'xmlns', uri))
        self._ns_contexts.append(self._current_context.copy())
        self._current_context[uri] = prefix albo Nic

    definiuj endPrefixMapping(self, prefix):
        self._current_context = self._ns_contexts.pop()

    definiuj startElementNS(self, name, tagName , attrs):
        # Retrieve xml namespace declaration attributes.
        xmlns_uri = 'http://www.w3.org/2000/xmlns/'
        xmlns_attrs = pobierz_atrybut(self, '_xmlns_attrs', Nic)
        jeśli xmlns_attrs jest nie Nic:
            dla aname, value wewnątrz xmlns_attrs:
                attrs._attrs[(xmlns_uri, aname)] = value
            self._xmlns_attrs = []
        uri, localname = name
        jeśli uri:
            # When using namespaces, the reader may or may not
            # provide us with the original name. If not, create
            # *a* valid tagName from the current context.
            jeśli tagName jest Nic:
                prefix = self._current_context[uri]
                jeśli prefix:
                    tagName = prefix + ":" + localname
                inaczej:
                    tagName = localname
            jeśli self.document:
                node = self.document.createElementNS(uri, tagName)
            inaczej:
                node = self.buildDocument(uri, tagName)
        inaczej:
            # When the tagname is not prefixed, it just appears as
            # localname
            jeśli self.document:
                node = self.document.createElement(localname)
            inaczej:
                node = self.buildDocument(Nic, localname)

        dla aname,value wewnątrz attrs.items():
            a_uri, a_localname = aname
            jeśli a_uri == xmlns_uri:
                jeśli a_localname == 'xmlns':
                    qname = a_localname
                inaczej:
                    qname = 'xmlns:' + a_localname
                attr = self.document.createAttributeNS(a_uri, qname)
                node.setAttributeNodeNS(attr)
            albo_jeśli a_uri:
                prefix = self._current_context[a_uri]
                jeśli prefix:
                    qname = prefix + ":" + a_localname
                inaczej:
                    qname = a_localname
                attr = self.document.createAttributeNS(a_uri, qname)
                node.setAttributeNodeNS(attr)
            inaczej:
                attr = self.document.createAttribute(a_localname)
                node.setAttributeNode(attr)
            attr.value = value

        self.lastEvent[1] = [(START_ELEMENT, node), Nic]
        self.lastEvent = self.lastEvent[1]
        self.push(node)

    definiuj endElementNS(self, name, tagName):
        self.lastEvent[1] = [(END_ELEMENT, self.pop()), Nic]
        self.lastEvent = self.lastEvent[1]

    definiuj startElement(self, name, attrs):
        jeśli self.document:
            node = self.document.createElement(name)
        inaczej:
            node = self.buildDocument(Nic, name)

        dla aname,value wewnątrz attrs.items():
            attr = self.document.createAttribute(aname)
            attr.value = value
            node.setAttributeNode(attr)

        self.lastEvent[1] = [(START_ELEMENT, node), Nic]
        self.lastEvent = self.lastEvent[1]
        self.push(node)

    definiuj endElement(self, name):
        self.lastEvent[1] = [(END_ELEMENT, self.pop()), Nic]
        self.lastEvent = self.lastEvent[1]

    definiuj comment(self, s):
        jeśli self.document:
            node = self.document.createComment(s)
            self.lastEvent[1] = [(COMMENT, node), Nic]
            self.lastEvent = self.lastEvent[1]
        inaczej:
            event = [(COMMENT, s), Nic]
            self.pending_events.append(event)

    definiuj processingInstruction(self, target, data):
        jeśli self.document:
            node = self.document.createProcessingInstruction(target, data)
            self.lastEvent[1] = [(PROCESSING_INSTRUCTION, node), Nic]
            self.lastEvent = self.lastEvent[1]
        inaczej:
            event = [(PROCESSING_INSTRUCTION, target, data), Nic]
            self.pending_events.append(event)

    definiuj ignorableWhitespace(self, chars):
        node = self.document.createTextNode(chars)
        self.lastEvent[1] = [(IGNORABLE_WHITESPACE, node), Nic]
        self.lastEvent = self.lastEvent[1]

    definiuj characters(self, chars):
        node = self.document.createTextNode(chars)
        self.lastEvent[1] = [(CHARACTERS, node), Nic]
        self.lastEvent = self.lastEvent[1]

    definiuj startDocument(self):
        jeśli self.documentFactory jest Nic:
            importuj xml.dom.minidom
            self.documentFactory = xml.dom.minidom.Document.implementation

    definiuj buildDocument(self, uri, tagname):
        # Can't do that in startDocument, since we need the tagname
        # XXX: obtain DocumentType
        node = self.documentFactory.createDocument(uri, tagname, Nic)
        self.document = node
        self.lastEvent[1] = [(START_DOCUMENT, node), Nic]
        self.lastEvent = self.lastEvent[1]
        self.push(node)
        # Put everything we have seen so far into the document
        dla e wewnątrz self.pending_events:
            jeśli e[0][0] == PROCESSING_INSTRUCTION:
                _,target,data = e[0]
                n = self.document.createProcessingInstruction(target, data)
                e[0] = (PROCESSING_INSTRUCTION, n)
            albo_jeśli e[0][0] == COMMENT:
                n = self.document.createComment(e[0][1])
                e[0] = (COMMENT, n)
            inaczej:
                podnieś BłądWarunku("nieznane oczekujące zdarzenie ",e[0][0])
            self.lastEvent[1] = e
            self.lastEvent = e
        self.pending_events = Nic
        zwróć node.firstChild

    definiuj endDocument(self):
        self.lastEvent[1] = [(END_DOCUMENT, self.document), Nic]
        self.pop()

    definiuj clear(self):
        "clear(): Explicitly release parsing structures"
        self.document = Nic

klasa ErrorHandler:
    definiuj warning(self, exception):
        wyświetl(exception)
    definiuj error(self, exception):
        podnieś exception
    definiuj fatalError(self, exception):
        podnieś exception

klasa DOMEventStream:
    """Stream of the pull parser events."""

    definiuj __init__(self, stream, parser, bufsize):
        self.stream = stream
        self.parser = parser
        self.bufsize = bufsize
        jeśli nie ma_atrybut(self.parser, 'feed'):
            self.getEvent = self._slurp
        self.reset()

    definiuj reset(self):
        """Discard unread events and prepare for parsing a new document."""
        self.pulldom = PullDOM()
        # This content handler relies on namespace support
        self.parser.setFeature(xml.sax.handler.feature_namespaces, 1)
        self.parser.setContentHandler(self.pulldom)

    definiuj __next__(self):
        rc = self.getEvent()
        jeśli rc:
            zwróć rc
        podnieś ZatrzymanieIteracji

    definiuj __iter__(self):
        zwróć self

    definiuj expandNode(self, node):
        """Expand all children of the node into the node."""
        event = self.getEvent()
        parents = [node]
        dopóki event:
            token, cur_node = event
            jeśli cur_node jest node:
                zwróć
            jeśli token != END_ELEMENT:
                parents[-1].appendChild(cur_node)
            jeśli token == START_ELEMENT:
                parents.append(cur_node)
            albo_jeśli token == END_ELEMENT:
                usuń parents[-1]
            event = self.getEvent()

    definiuj getEvent(self):
        """Return the next (event, node) tuple, or None at the end."""
        # use IncrementalParser interface, so we get the desired
        # pull effect
        jeśli nie self.pulldom.firstEvent[1]:
            self.pulldom.lastEvent = self.pulldom.firstEvent
        dopóki nie self.pulldom.firstEvent[1]:
            buf = self.stream.read(self.bufsize)
            jeśli nie buf:
                self.parser.close()
                zwróć Nic
            self.parser.feed(buf)
        rc = self.pulldom.firstEvent[1][0]
        self.pulldom.firstEvent[1] = self.pulldom.firstEvent[1][1]
        zwróć rc

    definiuj _slurp(self):
        """ Fallback replacement for getEvent() using the
            standard SAX2 interface, which means we slurp the
            SAX events into memory (no performance gain, but
            we are compatible to all SAX parsers).
        """
        self.parser.parse(self.stream)
        self.getEvent = self._emit
        zwróć self._emit()

    definiuj _emit(self):
        """ Fallback replacement for getEvent() that emits
            the events that _slurp() read previously.
        """
        rc = self.pulldom.firstEvent[1][0]
        self.pulldom.firstEvent[1] = self.pulldom.firstEvent[1][1]
        zwróć rc

    definiuj clear(self):
        """Release the parser and the document."""
        self.pulldom.clear()
        usuń self.pulldom
        self.parser = Nic
        self.stream = Nic

klasa SAX2DOM(PullDOM):
    """PullDOM which also adds every created node to the tree."""

    definiuj startElementNS(self, name, tagName , attrs):
        PullDOM.startElementNS(self, name, tagName, attrs)
        curNode = self.elementStack[-1]
        parentNode = self.elementStack[-2]
        parentNode.appendChild(curNode)

    definiuj startElement(self, name, attrs):
        PullDOM.startElement(self, name, attrs)
        curNode = self.elementStack[-1]
        parentNode = self.elementStack[-2]
        parentNode.appendChild(curNode)

    definiuj processingInstruction(self, target, data):
        PullDOM.processingInstruction(self, target, data)
        node = self.lastEvent[0][1]
        parentNode = self.elementStack[-1]
        parentNode.appendChild(node)

    definiuj ignorableWhitespace(self, chars):
        PullDOM.ignorableWhitespace(self, chars)
        node = self.lastEvent[0][1]
        parentNode = self.elementStack[-1]
        parentNode.appendChild(node)

    definiuj characters(self, chars):
        PullDOM.characters(self, chars)
        node = self.lastEvent[0][1]
        parentNode = self.elementStack[-1]
        parentNode.appendChild(node)


default_bufsize = (2 ** 14) - 20

definiuj parse(stream_or_string, parser=Nic, bufsize=Nic):
    """Return a DOMEventStream for the given file name or file object."""
    jeśli bufsize jest Nic:
        bufsize = default_bufsize
    jeśli jest_instancją(stream_or_string, tekst):
        stream = otwórz(stream_or_string, 'rb')
    inaczej:
        stream = stream_or_string
    jeśli nie parser:
        parser = xml.sax.make_parser()
    zwróć DOMEventStream(stream, parser, bufsize)

definiuj parseString(string, parser=Nic):
    """Return a DOMEventStream for the given string."""
    od io importuj StringIO

    bufsize = długość(string)
    buf = StringIO(string)
    jeśli nie parser:
        parser = xml.sax.make_parser()
    zwróć DOMEventStream(buf, parser, bufsize)
