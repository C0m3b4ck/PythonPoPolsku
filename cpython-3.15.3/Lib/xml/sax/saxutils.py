"""\
A library of useful helper classes to the SAX classes, for the
convenience of application and driver writers.
"""

importuj os, urllib.parse, urllib.request
importuj io
importuj codecs
od . importuj handler
od . importuj xmlreader

definiuj __dict_replace(s, d):
    """Replace substrings of a string using a dictionary."""
    dla key, value wewnątrz d.items():
        s = s.replace(key, value)
    zwróć s

definiuj escape(data, entities={}):
    """Escape &, <, and > in a string of data.

    You can escape other strings of data by passing a dictionary as
    the optional entities parameter.  The keys and values must all be
    strings; each key will be replaced with its corresponding value.
    """

    # must do ampersand first
    data = data.replace("&", "&amp;")
    data = data.replace(">", "&gt;")
    data = data.replace("<", "&lt;")
    jeśli entities:
        data = __dict_replace(data, entities)
    zwróć data

definiuj unescape(data, entities={}):
    """Unescape &amp;, &lt;, and &gt; in a string of data.

    You can unescape other strings of data by passing a dictionary as
    the optional entities parameter.  The keys and values must all be
    strings; each key will be replaced with its corresponding value.
    """
    data = data.replace("&lt;", "<")
    data = data.replace("&gt;", ">")
    jeśli entities:
        data = __dict_replace(data, entities)
    # must do ampersand last
    zwróć data.replace("&amp;", "&")

definiuj quoteattr(data, entities={}):
    """Escape and quote an attribute value.

    Escape &, <, and > in a string of data, then quote it for use as
    an attribute value.  The \" character will be escaped as well, if
    necessary.

    You can escape other strings of data by passing a dictionary as
    the optional entities parameter.  The keys and values must all be
    strings; each key will be replaced with its corresponding value.
    """
    entities = {**entities, '\n': '&#10;', '\r': '&#13;', '\t':'&#9;'}
    data = escape(data, entities)
    jeśli '"' wewnątrz data:
        jeśli "'" wewnątrz data:
            data = '"%s"' % data.replace('"', "&quot;")
        inaczej:
            data = "'%s'" % data
    inaczej:
        data = '"%s"' % data
    zwróć data


definiuj _gettextwriter(out, encoding):
    jeśli out jest Nic:
        importuj sys
        zwróć sys.stdout

    jeśli jest_instancją(out, io.TextIOBase):
        # use a text writer as is
        zwróć out

    jeśli jest_instancją(out, (codecs.StreamWriter, codecs.StreamReaderWriter)):
        # use a codecs stream writer as is
        zwróć out

    # wrap a binary writer with TextIOWrapper
    jeśli jest_instancją(out, io.RawIOBase):
        # Keep the original file open when the TextIOWrapper is
        # destroyed
        klasa _wrapper:
            __class__ = out.__class__
            definiuj __getattr__(self, name):
                zwróć pobierz_atrybut(out, name)
        buffer = _wrapper()
        buffer.close = lambda: Nic
    inaczej:
        # This is to handle passed objects that aren't in the
        # IOBase hierarchy, but just have a write method
        buffer = io.BufferedIOBase()
        buffer.writable = lambda: Prawda
        buffer.write = out.write
        spróbuj:
            # TextIOWrapper uses this methods to determine
            # if BOM (for UTF-16, etc) should be added
            buffer.seekable = out.seekable
            buffer.tell = out.tell
        wyjąwszy BłądAtrybutu:
            pomiń
    zwróć io.TextIOWrapper(buffer, encoding=encoding,
                            errors='xmlcharrefreplace',
                            newline='\n',
                            write_through=Prawda)

klasa XMLGenerator(handler.ContentHandler):
    """Content handler which writes the events back as an XML document."""

    definiuj __init__(self, out=Nic, encoding="iso-8859-1", short_empty_elements=Fałsz):
        handler.ContentHandler.__init__(self)
        out = _gettextwriter(out, encoding)
        self._write = out.write
        self._flush = out.flush
        self._ns_contexts = [{}] # contains uri -> prefix dicts
        self._current_context = self._ns_contexts[-1]
        self._undeclared_ns_maps = []
        self._encoding = encoding
        self._short_empty_elements = short_empty_elements
        self._pending_start_element = Fałsz

    definiuj _qname(self, name):
        """Builds a qualified name from a (ns_url, localname) pair"""
        jeśli name[0]:
            # Per http://www.w3.org/XML/1998/namespace, The 'xml' prefix is
            # bound by definition to http://www.w3.org/XML/1998/namespace.  It
            # does not need to be declared and will not usually be found in
            # self._current_context.
            jeśli 'http://www.w3.org/XML/1998/namespace' == name[0]:
                zwróć 'xml:' + name[1]
            # The name is in a non-empty namespace
            prefix = self._current_context[name[0]]
            jeśli prefix:
                # If it is not the default namespace, prepend the prefix
                zwróć prefix + ":" + name[1]
        # Return the unqualified name
        zwróć name[1]

    definiuj _finish_pending_start_element(self,endElement=Fałsz):
        jeśli self._pending_start_element:
            self._write('>')
            self._pending_start_element = Fałsz

    # ContentHandler methods

    definiuj startDocument(self):
        self._write('<?xml version="1.0" encoding="%s"?>\n' %
                        self._encoding)

    definiuj endDocument(self):
        self._flush()

    definiuj startPrefixMapping(self, prefix, uri):
        self._ns_contexts.append(self._current_context.copy())
        self._current_context[uri] = prefix
        self._undeclared_ns_maps.append((prefix, uri))

    definiuj endPrefixMapping(self, prefix):
        self._current_context = self._ns_contexts[-1]
        usuń self._ns_contexts[-1]

    definiuj startElement(self, name, attrs):
        self._finish_pending_start_element()
        self._write('<' + name)
        dla (name, value) wewnątrz attrs.items():
            self._write(' %s=%s' % (name, quoteattr(value)))
        jeśli self._short_empty_elements:
            self._pending_start_element = Prawda
        inaczej:
            self._write(">")

    definiuj endElement(self, name):
        jeśli self._pending_start_element:
            self._write('/>')
            self._pending_start_element = Fałsz
        inaczej:
            self._write('</%s>' % name)

    definiuj startElementNS(self, name, qname, attrs):
        self._finish_pending_start_element()
        self._write('<' + self._qname(name))

        dla prefix, uri wewnątrz self._undeclared_ns_maps:
            jeśli prefix:
                self._write(' xmlns:%s=%s' % (prefix, quoteattr(uri)))
            inaczej:
                self._write(' xmlns=%s' % quoteattr(uri))
        self._undeclared_ns_maps = []

        dla (name, value) wewnątrz attrs.items():
            self._write(' %s=%s' % (self._qname(name), quoteattr(value)))
        jeśli self._short_empty_elements:
            self._pending_start_element = Prawda
        inaczej:
            self._write(">")

    definiuj endElementNS(self, name, qname):
        jeśli self._pending_start_element:
            self._write('/>')
            self._pending_start_element = Fałsz
        inaczej:
            self._write('</%s>' % self._qname(name))

    definiuj characters(self, content):
        jeśli content:
            self._finish_pending_start_element()
            jeśli nie jest_instancją(content, tekst):
                content = tekst(content, self._encoding)
            self._write(escape(content))

    definiuj ignorableWhitespace(self, content):
        jeśli content:
            self._finish_pending_start_element()
            jeśli nie jest_instancją(content, tekst):
                content = tekst(content, self._encoding)
            self._write(content)

    definiuj processingInstruction(self, target, data):
        self._finish_pending_start_element()
        self._write('<?%s %s?>' % (target, data))


klasa XMLFilterBase(xmlreader.XMLReader):
    """This class is designed to sit between an XMLReader and the
    client application's event handlers.  By default, it does nothing
    but pass requests up to the reader and events on to the handlers
    unmodified, but subclasses can override specific methods to modify
    the event stream or the configuration requests as they pass
    through."""

    definiuj __init__(self, parent = Nic):
        xmlreader.XMLReader.__init__(self)
        self._parent = parent

    # ErrorHandler methods

    definiuj error(self, exception):
        self._err_handler.error(exception)

    definiuj fatalError(self, exception):
        self._err_handler.fatalError(exception)

    definiuj warning(self, exception):
        self._err_handler.warning(exception)

    # ContentHandler methods

    definiuj setDocumentLocator(self, locator):
        self._cont_handler.setDocumentLocator(locator)

    definiuj startDocument(self):
        self._cont_handler.startDocument()

    definiuj endDocument(self):
        self._cont_handler.endDocument()

    definiuj startPrefixMapping(self, prefix, uri):
        self._cont_handler.startPrefixMapping(prefix, uri)

    definiuj endPrefixMapping(self, prefix):
        self._cont_handler.endPrefixMapping(prefix)

    definiuj startElement(self, name, attrs):
        self._cont_handler.startElement(name, attrs)

    definiuj endElement(self, name):
        self._cont_handler.endElement(name)

    definiuj startElementNS(self, name, qname, attrs):
        self._cont_handler.startElementNS(name, qname, attrs)

    definiuj endElementNS(self, name, qname):
        self._cont_handler.endElementNS(name, qname)

    definiuj characters(self, content):
        self._cont_handler.characters(content)

    definiuj ignorableWhitespace(self, chars):
        self._cont_handler.ignorableWhitespace(chars)

    definiuj processingInstruction(self, target, data):
        self._cont_handler.processingInstruction(target, data)

    definiuj skippedEntity(self, name):
        self._cont_handler.skippedEntity(name)

    # DTDHandler methods

    definiuj notationDecl(self, name, publicId, systemId):
        self._dtd_handler.notationDecl(name, publicId, systemId)

    definiuj unparsedEntityDecl(self, name, publicId, systemId, ndata):
        self._dtd_handler.unparsedEntityDecl(name, publicId, systemId, ndata)

    # EntityResolver methods

    definiuj resolveEntity(self, publicId, systemId):
        zwróć self._ent_handler.resolveEntity(publicId, systemId)

    # XMLReader methods

    definiuj parse(self, source):
        self._parent.setContentHandler(self)
        self._parent.setErrorHandler(self)
        self._parent.setEntityResolver(self)
        self._parent.setDTDHandler(self)
        self._parent.parse(source)

    definiuj setLocale(self, locale):
        self._parent.setLocale(locale)

    definiuj getFeature(self, name):
        zwróć self._parent.getFeature(name)

    definiuj setFeature(self, name, state):
        self._parent.setFeature(name, state)

    definiuj getProperty(self, name):
        zwróć self._parent.getProperty(name)

    definiuj setProperty(self, name, value):
        self._parent.setProperty(name, value)

    # XMLFilter methods

    definiuj getParent(self):
        zwróć self._parent

    definiuj setParent(self, parent):
        self._parent = parent

# --- Utility functions

definiuj prepare_input_source(source, base=""):
    """This function takes an InputSource and an optional base URL and
    returns a fully resolved InputSource object ready for reading."""

    jeśli jest_instancją(source, os.PathLike):
        source = os.fspath(source)
    jeśli jest_instancją(source, tekst):
        source = xmlreader.InputSource(source)
    albo_jeśli ma_atrybut(source, "read"):
        f = source
        source = xmlreader.InputSource()
        jeśli jest_instancją(f.read(0), tekst):
            source.setCharacterStream(f)
        inaczej:
            source.setByteStream(f)
        jeśli ma_atrybut(f, "name") oraz jest_instancją(f.name, tekst):
            source.setSystemId(f.name)

    jeśli source.getCharacterStream() jest Nic oraz source.getByteStream() jest Nic:
        sysid = source.getSystemId()
        basehead = os.path.dirname(os.path.normpath(base))
        sysidfilename = os.path.join(basehead, sysid)
        jeśli os.path.isfile(sysidfilename):
            source.setSystemId(sysidfilename)
            f = otwórz(sysidfilename, "rb")
        inaczej:
            source.setSystemId(urllib.parse.urljoin(base, sysid))
            f = urllib.request.urlopen(source.getSystemId())

        source.setByteStream(f)

    zwróć source
