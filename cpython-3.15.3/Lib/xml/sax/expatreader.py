"""
SAX driver for the pyexpat C module.  This driver works with
pyexpat.__version__ == '2.22'.
"""

od xml.sax._exceptions importuj *
od xml.sax.handler importuj feature_validation, feature_namespaces
od xml.sax.handler importuj feature_namespace_prefixes
od xml.sax.handler importuj feature_external_ges, feature_external_pes
od xml.sax.handler importuj feature_string_interning
od xml.sax.handler importuj property_xml_string, property_interning_dict

spróbuj:
    od xml.parsers importuj expat
wyjąwszy BłądImportu:
    podnieś SAXReaderNotAvailable("expat nie jest obsługiwany", Nic)
inaczej:
    jeśli nie ma_atrybut(expat, "ParserCreate"):
        podnieś SAXReaderNotAvailable("expat nie jest obsługiwany", Nic)
od xml.sax importuj xmlreader, saxutils, handler

AttributesImpl = xmlreader.AttributesImpl
AttributesNSImpl = xmlreader.AttributesNSImpl

# If we're using a sufficiently recent version of Python, we can use
# weak references to avoid cycles between the parser and content
# handler, otherwise we'll just have to pretend.
spróbuj:
    importuj _weakref
wyjąwszy BłądImportu:
    definiuj _mkproxy(o):
        zwróć o
inaczej:
    importuj weakref
    _mkproxy = weakref.proxy
    usuń weakref, _weakref

klasa _ClosedParser:
    pomiń

# --- ExpatLocator

klasa ExpatLocator(xmlreader.Locator):
    """Locator for use with the ExpatParser class.

    This uses a weak reference to the parser object to avoid creating
    a circular reference between the parser and the content handler.
    """
    definiuj __init__(self, parser):
        self._ref = _mkproxy(parser)

    definiuj getColumnNumber(self):
        parser = self._ref
        jeśli parser._parser jest Nic:
            zwróć Nic
        zwróć parser._parser.ErrorColumnNumber

    definiuj getLineNumber(self):
        parser = self._ref
        jeśli parser._parser jest Nic:
            zwróć 1
        zwróć parser._parser.ErrorLineNumber

    definiuj getPublicId(self):
        parser = self._ref
        jeśli parser jest Nic:
            zwróć Nic
        zwróć parser._source.getPublicId()

    definiuj getSystemId(self):
        parser = self._ref
        jeśli parser jest Nic:
            zwróć Nic
        zwróć parser._source.getSystemId()


# --- ExpatParser

klasa ExpatParser(xmlreader.IncrementalParser, xmlreader.Locator):
    """SAX driver for the pyexpat C module."""

    definiuj __init__(self, namespaceHandling=0, bufsize=2**16-20):
        xmlreader.IncrementalParser.__init__(self, bufsize)
        self._source = xmlreader.InputSource()
        self._parser = Nic
        self._namespaces = namespaceHandling
        self._lex_handler_prop = Nic
        self._parsing = Fałsz
        self._entity_stack = []
        self._external_ges = 0
        self._interning = Nic

    # XMLReader methods

    definiuj parse(self, source):
        "Parse an XML document from a URL or an InputSource."
        source = saxutils.prepare_input_source(source)

        self._source = source
        spróbuj:
            self.reset()
            self._cont_handler.setDocumentLocator(ExpatLocator(self))
            xmlreader.IncrementalParser.parse(self, source)
        wyjąwszy:
            # bpo-30264: Close the source on error to not leak resources:
            # xml.sax.parse() doesn't give access to the underlying parser
            # to the caller
            self._close_source()
            podnieś

    definiuj prepareParser(self, source):
        jeśli source.getSystemId() jest nie Nic:
            self._parser.SetBase(source.getSystemId())

    # Redefined setContentHandler to allow changing handlers during parsing

    definiuj setContentHandler(self, handler):
        xmlreader.IncrementalParser.setContentHandler(self, handler)
        jeśli self._parsing:
            self._reset_cont_handler()

    definiuj getFeature(self, name):
        jeśli name == feature_namespaces:
            zwróć self._namespaces
        albo_jeśli name == feature_string_interning:
            zwróć self._interning jest nie Nic
        albo_jeśli name wewnątrz (feature_validation, feature_external_pes,
                      feature_namespace_prefixes):
            zwróć 0
        albo_jeśli name == feature_external_ges:
            zwróć self._external_ges
        podnieś SAXNotRecognizedException("Funkcja '%s' nie jest rozpoznana" % name)

    definiuj setFeature(self, name, state):
        jeśli self._parsing:
            podnieś SAXNotSupportedException("nie można ustawiać funkcji podczas parsowania")

        jeśli name == feature_namespaces:
            self._namespaces = state
        albo_jeśli name == feature_external_ges:
            self._external_ges = state
        albo_jeśli name == feature_string_interning:
            jeśli state:
                jeśli self._interning jest Nic:
                    self._interning = {}
            inaczej:
                self._interning = Nic
        albo_jeśli name == feature_validation:
            jeśli state:
                podnieś SAXNotSupportedException(
                    "expat nie obsługuje walidacji")
        albo_jeśli name == feature_external_pes:
            jeśli state:
                podnieś SAXNotSupportedException(
                    "expat nie odczytuje zewnętrznych encji parametrycznych")
        albo_jeśli name == feature_namespace_prefixes:
            jeśli state:
                podnieś SAXNotSupportedException(
                    "expat nie zgłasza prefiksów przestrzeni nazw")
        inaczej:
            podnieś SAXNotRecognizedException(
                "Funkcja '%s' nie jest rozpoznana" % name)

    definiuj getProperty(self, name):
        jeśli name == handler.property_lexical_handler:
            zwróć self._lex_handler_prop
        albo_jeśli name == property_interning_dict:
            zwróć self._interning
        albo_jeśli name == property_xml_string:
            jeśli self._parser:
                jeśli ma_atrybut(self._parser, "GetInputContext"):
                    zwróć self._parser.GetInputContext()
                inaczej:
                    podnieś SAXNotRecognizedException(
                        "ta wersja expat nie obsługuje pobierania łańcucha XML")
            inaczej:
                podnieś SAXNotSupportedException(
                    "nie można zwrócić łańcucha XML, gdy nie trwa parsowanie")
        podnieś SAXNotRecognizedException("Właściwość '%s' nie jest rozpoznana" % name)

    definiuj setProperty(self, name, value):
        jeśli name == handler.property_lexical_handler:
            self._lex_handler_prop = value
            jeśli self._parsing:
                self._reset_lex_handler_prop()
        albo_jeśli name == property_interning_dict:
            self._interning = value
        albo_jeśli name == property_xml_string:
            podnieś SAXNotSupportedException("nie można ustawiać właściwości '%s'" %
                                           name)
        inaczej:
            podnieś SAXNotRecognizedException("Właściwość '%s' nie jest rozpoznana" %
                                            name)

    # IncrementalParser methods

    definiuj feed(self, data, isFinal=Fałsz):
        jeśli nie self._parsing:
            self.reset()
            self._parsing = Prawda
            self._cont_handler.startDocument()

        spróbuj:
            # The isFinal parameter is internal to the expat reader.
            # If it is set to true, expat will check validity of the entire
            # document. When feeding chunks, they are not normally final -
            # except when invoked from close.
            self._parser.Parse(data, isFinal)
        wyjąwszy expat.error jako e:
            exc = SAXParseException(expat.ErrorString(e.code), e, self)
            # FIXME: when to invoke error()?
            self._err_handler.fatalError(exc)

    definiuj flush(self):
        jeśli self._parser jest Nic:
            zwróć

        was_enabled = self._parser.GetReparseDeferralEnabled()
        spróbuj:
            self._parser.SetReparseDeferralEnabled(Fałsz)
            self._parser.Parse(b"", Fałsz)
        wyjąwszy expat.error jako e:
            exc = SAXParseException(expat.ErrorString(e.code), e, self)
            self._err_handler.fatalError(exc)
        w_końcu:
            self._parser.SetReparseDeferralEnabled(was_enabled)

    definiuj _close_source(self):
        source = self._source
        spróbuj:
            file = source.getCharacterStream()
            jeśli file jest nie Nic:
                file.close()
        w_końcu:
            file = source.getByteStream()
            jeśli file jest nie Nic:
                file.close()

    definiuj close(self):
        jeśli (self._entity_stack albo self._parser jest Nic albo
            jest_instancją(self._parser, _ClosedParser)):
            # If we are completing an external entity, do nothing here
            zwróć
        spróbuj:
            self.feed(b"", isFinal=Prawda)
            self._cont_handler.endDocument()
            self._parsing = Fałsz
            # break cycle created by expat handlers pointing to our methods
            self._parser = Nic
        w_końcu:
            self._parsing = Fałsz
            jeśli self._parser jest nie Nic:
                # Keep ErrorColumnNumber and ErrorLineNumber after closing.
                parser = _ClosedParser()
                parser.ErrorColumnNumber = self._parser.ErrorColumnNumber
                parser.ErrorLineNumber = self._parser.ErrorLineNumber
                self._parser = parser
            self._close_source()

    definiuj _reset_cont_handler(self):
        self._parser.ProcessingInstructionHandler = \
                                    self._cont_handler.processingInstruction
        self._parser.CharacterDataHandler = self._cont_handler.characters

    definiuj _reset_lex_handler_prop(self):
        lex = self._lex_handler_prop
        parser = self._parser
        jeśli lex jest Nic:
            parser.CommentHandler = Nic
            parser.StartCdataSectionHandler = Nic
            parser.EndCdataSectionHandler = Nic
            parser.StartDoctypeDeclHandler = Nic
            parser.EndDoctypeDeclHandler = Nic
        inaczej:
            parser.CommentHandler = lex.comment
            parser.StartCdataSectionHandler = lex.startCDATA
            parser.EndCdataSectionHandler = lex.endCDATA
            parser.StartDoctypeDeclHandler = self.start_doctype_decl
            parser.EndDoctypeDeclHandler = lex.endDTD

    definiuj reset(self):
        jeśli self._namespaces:
            self._parser = expat.ParserCreate(self._source.getEncoding(), " ",
                                              intern=self._interning)
            self._parser.namespace_prefixes = 1
            self._parser.StartElementHandler = self.start_element_ns
            self._parser.EndElementHandler = self.end_element_ns
        inaczej:
            self._parser = expat.ParserCreate(self._source.getEncoding(),
                                              intern = self._interning)
            self._parser.StartElementHandler = self.start_element
            self._parser.EndElementHandler = self.end_element

        self._reset_cont_handler()
        self._parser.UnparsedEntityDeclHandler = self.unparsed_entity_decl
        self._parser.NotationDeclHandler = self.notation_decl
        self._parser.StartNamespaceDeclHandler = self.start_namespace_decl
        self._parser.EndNamespaceDeclHandler = self.end_namespace_decl

        self._decl_handler_prop = Nic
        jeśli self._lex_handler_prop:
            self._reset_lex_handler_prop()
#         self._parser.DefaultHandler =
#         self._parser.DefaultHandlerExpand =
#         self._parser.NotStandaloneHandler =
        self._parser.ExternalEntityRefHandler = self.external_entity_ref
        spróbuj:
            self._parser.SkippedEntityHandler = self.skipped_entity_handler
        wyjąwszy BłądAtrybutu:
            # This pyexpat does not support SkippedEntity
            pomiń
        self._parser.SetParamEntityParsing(
            expat.XML_PARAM_ENTITY_PARSING_UNLESS_STANDALONE)

        self._parsing = Fałsz
        self._entity_stack = []

    # Locator methods

    definiuj getColumnNumber(self):
        jeśli self._parser jest Nic:
            zwróć Nic
        zwróć self._parser.ErrorColumnNumber

    definiuj getLineNumber(self):
        jeśli self._parser jest Nic:
            zwróć 1
        zwróć self._parser.ErrorLineNumber

    definiuj getPublicId(self):
        zwróć self._source.getPublicId()

    definiuj getSystemId(self):
        zwróć self._source.getSystemId()

    # event handlers
    definiuj start_element(self, name, attrs):
        self._cont_handler.startElement(name, AttributesImpl(attrs))

    definiuj end_element(self, name):
        self._cont_handler.endElement(name)

    definiuj start_element_ns(self, name, attrs):
        pair = name.split()
        jeśli długość(pair) == 1:
            # no namespace
            pair = (Nic, name)
        albo_jeśli długość(pair) == 3:
            pair = pair[0], pair[1]
        inaczej:
            # default namespace
            pair = krotka(pair)

        newattrs = {}
        qnames = {}
        dla (aname, value) wewnątrz attrs.items():
            parts = aname.split()
            length = długość(parts)
            jeśli length == 1:
                # no namespace
                qname = aname
                apair = (Nic, aname)
            albo_jeśli length == 3:
                qname = "%s:%s" % (parts[2], parts[1])
                apair = parts[0], parts[1]
            inaczej:
                # default namespace
                qname = parts[1]
                apair = krotka(parts)

            newattrs[apair] = value
            qnames[apair] = qname

        self._cont_handler.startElementNS(pair, Nic,
                                          AttributesNSImpl(newattrs, qnames))

    definiuj end_element_ns(self, name):
        pair = name.split()
        jeśli długość(pair) == 1:
            pair = (Nic, name)
        albo_jeśli długość(pair) == 3:
            pair = pair[0], pair[1]
        inaczej:
            pair = krotka(pair)

        self._cont_handler.endElementNS(pair, Nic)

    # this is not used (call directly to ContentHandler)
    definiuj processing_instruction(self, target, data):
        self._cont_handler.processingInstruction(target, data)

    # this is not used (call directly to ContentHandler)
    definiuj character_data(self, data):
        self._cont_handler.characters(data)

    definiuj start_namespace_decl(self, prefix, uri):
        self._cont_handler.startPrefixMapping(prefix, uri)

    definiuj end_namespace_decl(self, prefix):
        self._cont_handler.endPrefixMapping(prefix)

    definiuj start_doctype_decl(self, name, sysid, pubid, has_internal_subset):
        self._lex_handler_prop.startDTD(name, pubid, sysid)

    definiuj unparsed_entity_decl(self, name, base, sysid, pubid, notation_name):
        self._dtd_handler.unparsedEntityDecl(name, pubid, sysid, notation_name)

    definiuj notation_decl(self, name, base, sysid, pubid):
        self._dtd_handler.notationDecl(name, pubid, sysid)

    definiuj external_entity_ref(self, context, base, sysid, pubid):
        jeśli nie self._external_ges:
            zwróć 1

        source = self._ent_handler.resolveEntity(pubid, sysid)
        source = saxutils.prepare_input_source(source,
                                               self._source.getSystemId() albo
                                               "")

        self._entity_stack.append((self._parser, self._source))
        self._parser = self._parser.ExternalEntityParserCreate(context)
        self._source = source

        spróbuj:
            xmlreader.IncrementalParser.parse(self, source)
        wyjąwszy:
            zwróć 0  # FIXME: save error info here?

        (self._parser, self._source) = self._entity_stack[-1]
        usuń self._entity_stack[-1]
        zwróć 1

    definiuj skipped_entity_handler(self, name, is_pe):
        jeśli is_pe:
            # The SAX spec requires to report skipped PEs with a '%'
            name = '%'+name
        self._cont_handler.skippedEntity(name)

# ---

definiuj create_parser(*args, **kwargs):
    zwróć ExpatParser(*args, **kwargs)

# ---

definiuj __getattr__(name):
    jeśli name == "version":
        od warnings importuj _deprecated

        _deprecated("version", remove=(3, 20))
        zwróć "0.20"  # Do not change
    podnieś BłądAtrybutu(f"moduł {__name__!r} nie ma atrybutu {name!r}")

# ---

jeśli __name__ == "__main__":
    importuj xml.sax.saxutils
    p = create_parser()
    p.setContentHandler(xml.sax.saxutils.XMLGenerator())
    p.setErrorHandler(xml.sax.ErrorHandler())
    p.parse("http://www.ibiblio.org/xml/examples/shakespeare/hamlet.xml")
