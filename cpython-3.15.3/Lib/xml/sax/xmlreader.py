"""An XML Reader is the SAX 2 name for an XML parser. XML Parsers
should be based on this code. """

od . importuj handler

od ._exceptions importuj SAXNotSupportedException, SAXNotRecognizedException


# ===== XMLREADER =====

klasa XMLReader:
    """Interface for reading an XML document using callbacks.

    XMLReader is the interface that an XML parser's SAX2 driver must
    implement. This interface allows an application to set and query
    features and properties in the parser, to register event handlers
    for document processing, and to initiate a document parse.

    All SAX interfaces are assumed to be synchronous: the parse
    methods must not return until parsing is complete, and readers
    must wait for an event-handler callback to return before reporting
    the next event."""

    definiuj __init__(self):
        self._cont_handler = handler.ContentHandler()
        self._dtd_handler = handler.DTDHandler()
        self._ent_handler = handler.EntityResolver()
        self._err_handler = handler.ErrorHandler()

    definiuj parse(self, source):
        "Parse an XML document from a system identifier or an InputSource."
        podnieś BłądNiezaimplementowania("ta metoda musi być zaimplementowana!")

    definiuj getContentHandler(self):
        "Returns the current ContentHandler."
        zwróć self._cont_handler

    definiuj setContentHandler(self, handler):
        "Registers a new object to receive document content events."
        self._cont_handler = handler

    definiuj getDTDHandler(self):
        "Returns the current DTD handler."
        zwróć self._dtd_handler

    definiuj setDTDHandler(self, handler):
        "Register an object to receive basic DTD-related events."
        self._dtd_handler = handler

    definiuj getEntityResolver(self):
        "Returns the current EntityResolver."
        zwróć self._ent_handler

    definiuj setEntityResolver(self, resolver):
        "Register an object to resolve external entities."
        self._ent_handler = resolver

    definiuj getErrorHandler(self):
        "Returns the current ErrorHandler."
        zwróć self._err_handler

    definiuj setErrorHandler(self, handler):
        "Register an object to receive error-message events."
        self._err_handler = handler

    definiuj setLocale(self, locale):
        """Allow an application to set the locale for errors and warnings.

        SAX parsers are not required to provide localization for errors
        and warnings; if they cannot support the requested locale,
        however, they must raise a SAX exception. Applications may
        request a locale change in the middle of a parse."""
        podnieś SAXNotSupportedException("obsługa ustawień regionalnych nie jest zaimplementowana")

    definiuj getFeature(self, name):
        "Looks up and returns the state of a SAX2 feature."
        podnieś SAXNotRecognizedException("Funkcja '%s' nie jest rozpoznana" % name)

    definiuj setFeature(self, name, state):
        "Sets the state of a SAX2 feature."
        podnieś SAXNotRecognizedException("Funkcja '%s' nie jest rozpoznana" % name)

    definiuj getProperty(self, name):
        "Looks up and returns the value of a SAX2 property."
        podnieś SAXNotRecognizedException("Właściwość '%s' nie jest rozpoznana" % name)

    definiuj setProperty(self, name, value):
        "Sets the value of a SAX2 property."
        podnieś SAXNotRecognizedException("Właściwość '%s' nie jest rozpoznana" % name)

klasa IncrementalParser(XMLReader):
    """This interface adds four extra methods to the XMLReader
    interface that allow XML parsers to support incremental
    parsing. Support for this interface is optional, since not all
    underlying XML parsers support this functionality.

    When the parser is instantiated it is ready to begin accepting
    data from the feed method immediately. After parsing has been
    finished with a call to close the reset method must be called to
    make the parser ready to accept new data, either from feed or
    using the parse method.

    Note that these methods must _not_ be called during parsing, that
    is, after parse has been called and before it returns.

    By default, the class also implements the parse method of the XMLReader
    interface using the prepareParser, feed and close methods of the
    IncrementalParser interface as a convenience to SAX 2.0 driver
    writers."""

    definiuj __init__(self, bufsize=2**16):
        self._bufsize = bufsize
        XMLReader.__init__(self)

    definiuj parse(self, source):
        od . importuj saxutils
        source = saxutils.prepare_input_source(source)

        self.prepareParser(source)
        file = source.getCharacterStream()
        jeśli file jest Nic:
            file = source.getByteStream()
        dopóki buffer := file.read(self._bufsize):
            self.feed(buffer)
        self.close()

    definiuj feed(self, data):
        """This method gives the raw XML data in the data parameter to
        the parser and makes it parse the data, emitting the
        corresponding events. It is allowed for XML constructs to be
        split across several calls to feed.

        feed may raise SAXException."""
        podnieś BłądNiezaimplementowania("ta metoda musi być zaimplementowana!")

    definiuj prepareParser(self, source):
        """This method is called by the parse implementation to allow
        the SAX 2.0 driver to prepare itself for parsing."""
        podnieś BłądNiezaimplementowania("prepareParser musi zostać nadpisany!")

    definiuj close(self):
        """This method is called when the entire XML document has been
        passed to the parser through the feed method, to notify the
        parser that there are no more data. This allows the parser to
        do the final checks on the document and empty the internal
        data buffer.

        The parser will not be ready to parse another document until
        the reset method has been called.

        close may raise SAXException."""
        podnieś BłądNiezaimplementowania("ta metoda musi być zaimplementowana!")

    definiuj reset(self):
        """This method is called after close has been called to reset
        the parser so that it is ready to parse new documents. The
        results of calling parse or feed after close without calling
        reset are undefined."""
        podnieś BłądNiezaimplementowania("ta metoda musi być zaimplementowana!")

# ===== LOCATOR =====

klasa Locator:
    """Interface for associating a SAX event with a document
    location. A locator object will return valid results only during
    calls to DocumentHandler methods; at any other time, the
    results are unpredictable."""

    definiuj getColumnNumber(self):
        "Return the column number where the current event ends."
        zwróć -1

    definiuj getLineNumber(self):
        "Return the line number where the current event ends."
        zwróć -1

    definiuj getPublicId(self):
        "Return the public identifier for the current event."
        zwróć Nic

    definiuj getSystemId(self):
        "Return the system identifier for the current event."
        zwróć Nic

# ===== INPUTSOURCE =====

klasa InputSource:
    """Encapsulation of the information needed by the XMLReader to
    read entities.

    This class may include information about the public identifier,
    system identifier, byte stream (possibly with character encoding
    information) and/or the character stream of an entity.

    Applications will create objects of this class for use in the
    XMLReader.parse method and for returning from
    EntityResolver.resolveEntity.

    An InputSource belongs to the application, the XMLReader is not
    allowed to modify InputSource objects passed to it from the
    application, although it may make copies and modify those."""

    definiuj __init__(self, system_id = Nic):
        self.__system_id = system_id
        self.__public_id = Nic
        self.__encoding  = Nic
        self.__bytefile  = Nic
        self.__charfile  = Nic

    definiuj setPublicId(self, public_id):
        "Sets the public identifier of this InputSource."
        self.__public_id = public_id

    definiuj getPublicId(self):
        "Returns the public identifier of this InputSource."
        zwróć self.__public_id

    definiuj setSystemId(self, system_id):
        "Sets the system identifier of this InputSource."
        self.__system_id = system_id

    definiuj getSystemId(self):
        "Returns the system identifier of this InputSource."
        zwróć self.__system_id

    definiuj setEncoding(self, encoding):
        """Sets the character encoding of this InputSource.

        The encoding must be a string acceptable for an XML encoding
        declaration (see section 4.3.3 of the XML recommendation).

        The encoding attribute of the InputSource is ignored if the
        InputSource also contains a character stream."""
        self.__encoding = encoding

    definiuj getEncoding(self):
        "Get the character encoding of this InputSource."
        zwróć self.__encoding

    definiuj setByteStream(self, bytefile):
        """Set the byte stream (a Python file-like object which does
        not perform byte-to-character conversion) for this input
        source.

        The SAX parser will ignore this if there is also a character
        stream specified, but it will use a byte stream in preference
        to opening a URI connection itself.

        If the application knows the character encoding of the byte
        stream, it should set it with the setEncoding method."""
        self.__bytefile = bytefile

    definiuj getByteStream(self):
        """Get the byte stream for this input source.

        The getEncoding method will return the character encoding for
        this byte stream, or None if unknown."""
        zwróć self.__bytefile

    definiuj setCharacterStream(self, charfile):
        """Set the character stream for this input source. (The stream
        must be a Python 2.0 Unicode-wrapped file-like that performs
        conversion to Unicode strings.)

        If there is a character stream specified, the SAX parser will
        ignore any byte stream and will not attempt to open a URI
        connection to the system identifier."""
        self.__charfile = charfile

    definiuj getCharacterStream(self):
        "Get the character stream for this input source."
        zwróć self.__charfile

# ===== ATTRIBUTESIMPL =====

klasa AttributesImpl:
    """Implementation of the Attributes interface."""

    definiuj __init__(self, attrs):
        """Non-NS-aware implementation.

        attrs should be of the form {name : value}."""
        self._attrs = attrs

    definiuj getLength(self):
        zwróć długość(self._attrs)

    definiuj getType(self, name):
        zwróć "CDATA"

    definiuj getValue(self, name):
        zwróć self._attrs[name]

    definiuj getValueByQName(self, name):
        zwróć self._attrs[name]

    definiuj getNameByQName(self, name):
        jeśli name nie wewnątrz self._attrs:
            podnieś BłądKlucza(name)
        zwróć name

    definiuj getQNameByName(self, name):
        jeśli name nie wewnątrz self._attrs:
            podnieś BłądKlucza(name)
        zwróć name

    definiuj getNames(self):
        zwróć lista(self._attrs.keys())

    definiuj getQNames(self):
        zwróć lista(self._attrs.keys())

    definiuj __len__(self):
        zwróć długość(self._attrs)

    definiuj __getitem__(self, name):
        zwróć self._attrs[name]

    definiuj keys(self):
        zwróć lista(self._attrs.keys())

    definiuj __contains__(self, name):
        zwróć name wewnątrz self._attrs

    definiuj get(self, name, alternative=Nic):
        zwróć self._attrs.get(name, alternative)

    definiuj copy(self):
        zwróć self.__class__(self._attrs)

    definiuj items(self):
        zwróć lista(self._attrs.items())

    definiuj values(self):
        zwróć lista(self._attrs.values())

# ===== ATTRIBUTESNSIMPL =====

klasa AttributesNSImpl(AttributesImpl):

    definiuj __init__(self, attrs, qnames):
        """NS-aware implementation.

        attrs should be of the form {(ns_uri, lname): value, ...}.
        qnames of the form {(ns_uri, lname): qname, ...}."""
        self._attrs = attrs
        self._qnames = qnames

    definiuj getValueByQName(self, name):
        dla (nsname, qname) wewnątrz self._qnames.items():
            jeśli qname == name:
                zwróć self._attrs[nsname]

        podnieś BłądKlucza(name)

    definiuj getNameByQName(self, name):
        dla (nsname, qname) wewnątrz self._qnames.items():
            jeśli qname == name:
                zwróć nsname

        podnieś BłądKlucza(name)

    definiuj getQNameByName(self, name):
        zwróć self._qnames[name]

    definiuj getQNames(self):
        zwróć lista(self._qnames.values())

    definiuj copy(self):
        zwróć self.__class__(self._attrs, self._qnames)


definiuj _test():
    XMLReader()
    IncrementalParser()
    Locator()

jeśli __name__ == "__main__":
    _test()
