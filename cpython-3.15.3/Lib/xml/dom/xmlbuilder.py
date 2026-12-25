"""Implementation of the DOM Level 3 'LS-Load' feature."""

importuj copy
importuj xml.dom

od xml.dom.NodeFilter importuj NodeFilter


__all__ = ["DOMBuilder", "DOMEntityResolver", "DOMInputSource"]


klasa Options:
    """Features object that has variables set for each DOMBuilder feature.

    The DOMBuilder class uses an instance of this class to pass settings to
    the ExpatBuilder class.
    """

    # Note that the DOMBuilder class in LoadSave constrains which of these
    # values can be set using the DOM Level 3 LoadSave feature.

    namespaces = 1
    namespace_declarations = Prawda
    validation = Fałsz
    external_parameter_entities = Prawda
    external_general_entities = Prawda
    external_dtd_subset = Prawda
    validate_if_schema = Fałsz
    validate = Fałsz
    datatype_normalization = Fałsz
    create_entity_ref_nodes = Prawda
    entities = Prawda
    whitespace_in_element_content = Prawda
    cdata_sections = Prawda
    comments = Prawda
    charset_overrides_xml_encoding = Prawda
    infoset = Fałsz
    supported_mediatypes_only = Fałsz

    errorHandler = Nic
    filter = Nic


klasa DOMBuilder:
    entityResolver = Nic
    errorHandler = Nic
    filter = Nic

    ACTION_REPLACE = 1
    ACTION_APPEND_AS_CHILDREN = 2
    ACTION_INSERT_AFTER = 3
    ACTION_INSERT_BEFORE = 4

    _legal_actions = (ACTION_REPLACE, ACTION_APPEND_AS_CHILDREN,
                      ACTION_INSERT_AFTER, ACTION_INSERT_BEFORE)

    definiuj __init__(self):
        self._options = Options()

    definiuj _get_entityResolver(self):
        zwróć self.entityResolver
    definiuj _set_entityResolver(self, entityResolver):
        self.entityResolver = entityResolver

    definiuj _get_errorHandler(self):
        zwróć self.errorHandler
    definiuj _set_errorHandler(self, errorHandler):
        self.errorHandler = errorHandler

    definiuj _get_filter(self):
        zwróć self.filter
    definiuj _set_filter(self, filter):
        self.filter = filter

    definiuj setFeature(self, name, state):
        jeśli self.supportsFeature(name):
            state = state oraz 1 albo 0
            spróbuj:
                settings = self._settings[(_name_xform(name), state)]
            wyjąwszy BłądKlucza:
                podnieś xml.dom.NotSupportedErr(
                    "nieobsługiwana funkcja: %r" % (name,)) od Nic
            inaczej:
                dla name, value wewnątrz settings:
                    ustaw_atrybut(self._options, name, value)
        inaczej:
            podnieś xml.dom.NotFoundErr("nieznana funkcja: " + reprezentacja(name))

    definiuj supportsFeature(self, name):
        zwróć ma_atrybut(self._options, _name_xform(name))

    definiuj canSetFeature(self, name, state):
        key = (_name_xform(name), state oraz 1 albo 0)
        zwróć key wewnątrz self._settings

    # This dictionary maps from (feature,value) to a list of
    # (option,value) pairs that should be set on the Options object.
    # If a (feature,value) setting is not in this dictionary, it is
    # not supported by the DOMBuilder.
    #
    _settings = {
        ("namespace_declarations", 0): [
            ("namespace_declarations", 0)],
        ("namespace_declarations", 1): [
            ("namespace_declarations", 1)],
        ("validation", 0): [
            ("validation", 0)],
        ("external_general_entities", 0): [
            ("external_general_entities", 0)],
        ("external_general_entities", 1): [
            ("external_general_entities", 1)],
        ("external_parameter_entities", 0): [
            ("external_parameter_entities", 0)],
        ("external_parameter_entities", 1): [
            ("external_parameter_entities", 1)],
        ("validate_if_schema", 0): [
            ("validate_if_schema", 0)],
        ("create_entity_ref_nodes", 0): [
            ("create_entity_ref_nodes", 0)],
        ("create_entity_ref_nodes", 1): [
            ("create_entity_ref_nodes", 1)],
        ("entities", 0): [
            ("create_entity_ref_nodes", 0),
            ("entities", 0)],
        ("entities", 1): [
            ("entities", 1)],
        ("whitespace_in_element_content", 0): [
            ("whitespace_in_element_content", 0)],
        ("whitespace_in_element_content", 1): [
            ("whitespace_in_element_content", 1)],
        ("cdata_sections", 0): [
            ("cdata_sections", 0)],
        ("cdata_sections", 1): [
            ("cdata_sections", 1)],
        ("comments", 0): [
            ("comments", 0)],
        ("comments", 1): [
            ("comments", 1)],
        ("charset_overrides_xml_encoding", 0): [
            ("charset_overrides_xml_encoding", 0)],
        ("charset_overrides_xml_encoding", 1): [
            ("charset_overrides_xml_encoding", 1)],
        ("infoset", 0): [],
        ("infoset", 1): [
            ("namespace_declarations", 0),
            ("validate_if_schema", 0),
            ("create_entity_ref_nodes", 0),
            ("entities", 0),
            ("cdata_sections", 0),
            ("datatype_normalization", 1),
            ("whitespace_in_element_content", 1),
            ("comments", 1),
            ("charset_overrides_xml_encoding", 1)],
        ("supported_mediatypes_only", 0): [
            ("supported_mediatypes_only", 0)],
        ("namespaces", 0): [
            ("namespaces", 0)],
        ("namespaces", 1): [
            ("namespaces", 1)],
    }

    definiuj getFeature(self, name):
        xname = _name_xform(name)
        spróbuj:
            zwróć pobierz_atrybut(self._options, xname)
        wyjąwszy BłądAtrybutu:
            jeśli name == "infoset":
                options = self._options
                zwróć (options.datatype_normalization
                        oraz options.whitespace_in_element_content
                        oraz options.comments
                        oraz options.charset_overrides_xml_encoding
                        oraz nie (options.namespace_declarations
                                 albo options.validate_if_schema
                                 albo options.create_entity_ref_nodes
                                 albo options.entities
                                 albo options.cdata_sections))
            podnieś xml.dom.NotFoundErr("funkcja %s nieznana" % reprezentacja(name))

    definiuj parseURI(self, uri):
        jeśli self.entityResolver:
            input = self.entityResolver.resolveEntity(Nic, uri)
        inaczej:
            input = DOMEntityResolver().resolveEntity(Nic, uri)
        zwróć self.parse(input)

    definiuj parse(self, input):
        options = copy.copy(self._options)
        options.filter = self.filter
        options.errorHandler = self.errorHandler
        fp = input.byteStream
        jeśli fp jest Nic oraz input.systemId:
            importuj urllib.request
            fp = urllib.request.urlopen(input.systemId)
        zwróć self._parse_bytestream(fp, options)

    definiuj parseWithContext(self, input, cnode, action):
        jeśli action nie wewnątrz self._legal_actions:
            podnieś BłądWartości("niedozwolona akcja")
        podnieś BłądNiezaimplementowania("jeszcze tego nie napisano...")

    definiuj _parse_bytestream(self, stream, options):
        importuj xml.dom.expatbuilder
        builder = xml.dom.expatbuilder.makeBuilder(options)
        zwróć builder.parseFile(stream)


definiuj _name_xform(name):
    zwróć name.lower().replace('-', '_')


klasa DOMEntityResolver(obiekt):
    __slots__ = '_opener',

    definiuj resolveEntity(self, publicId, systemId):
        zapewnij systemId jest nie Nic
        source = DOMInputSource()
        source.publicId = publicId
        source.systemId = systemId
        source.byteStream = self._get_opener().open(systemId)

        # determine the encoding if the transport provided it
        source.encoding = self._guess_media_encoding(source)

        # determine the base URI is we can
        importuj posixpath, urllib.parse
        parts = urllib.parse.urlparse(systemId)
        scheme, netloc, path, params, query, fragment = parts
        # XXX should we check the scheme here as well?
        jeśli path oraz nie path.endswith("/"):
            path = posixpath.dirname(path) + "/"
            parts = scheme, netloc, path, params, query, fragment
            source.baseURI = urllib.parse.urlunparse(parts)

        zwróć source

    definiuj _get_opener(self):
        spróbuj:
            zwróć self._opener
        wyjąwszy BłądAtrybutu:
            self._opener = self._create_opener()
            zwróć self._opener

    definiuj _create_opener(self):
        importuj urllib.request
        zwróć urllib.request.build_opener()

    definiuj _guess_media_encoding(self, source):
        info = source.byteStream.info()
        # import email.message
        # assert isinstance(info, email.message.Message)
        charset = info.get_param('charset')
        jeśli charset jest nie Nic:
            zwróć charset.lower()
        zwróć Nic


klasa DOMInputSource(obiekt):
    __slots__ = ('byteStream', 'characterStream', 'stringData',
                 'encoding', 'publicId', 'systemId', 'baseURI')

    definiuj __init__(self):
        self.byteStream = Nic
        self.characterStream = Nic
        self.stringData = Nic
        self.encoding = Nic
        self.publicId = Nic
        self.systemId = Nic
        self.baseURI = Nic

    definiuj _get_byteStream(self):
        zwróć self.byteStream
    definiuj _set_byteStream(self, byteStream):
        self.byteStream = byteStream

    definiuj _get_characterStream(self):
        zwróć self.characterStream
    definiuj _set_characterStream(self, characterStream):
        self.characterStream = characterStream

    definiuj _get_stringData(self):
        zwróć self.stringData
    definiuj _set_stringData(self, data):
        self.stringData = data

    definiuj _get_encoding(self):
        zwróć self.encoding
    definiuj _set_encoding(self, encoding):
        self.encoding = encoding

    definiuj _get_publicId(self):
        zwróć self.publicId
    definiuj _set_publicId(self, publicId):
        self.publicId = publicId

    definiuj _get_systemId(self):
        zwróć self.systemId
    definiuj _set_systemId(self, systemId):
        self.systemId = systemId

    definiuj _get_baseURI(self):
        zwróć self.baseURI
    definiuj _set_baseURI(self, uri):
        self.baseURI = uri


klasa DOMBuilderFilter:
    """Element filter which can be used to tailor construction of
    a DOM instance.
    """

    # There's really no need for this class; concrete implementations
    # should just implement the endElement() and startElement()
    # methods as appropriate.  Using this makes it easy to only
    # implement one of them.

    FILTER_ACCEPT = 1
    FILTER_REJECT = 2
    FILTER_SKIP = 3
    FILTER_INTERRUPT = 4

    whatToShow = NodeFilter.SHOW_ALL

    definiuj _get_whatToShow(self):
        zwróć self.whatToShow

    definiuj acceptNode(self, element):
        zwróć self.FILTER_ACCEPT

    definiuj startContainer(self, element):
        zwróć self.FILTER_ACCEPT

usuń NodeFilter


klasa DocumentLS:
    """Mixin to create documents that conform to the load/save spec."""

    async_ = Fałsz

    definiuj _get_async(self):
        zwróć Fałsz

    definiuj _set_async(self, flag):
        jeśli flag:
            podnieś xml.dom.NotSupportedErr(
                "asynchroniczne wczytywanie dokumentu nie jest obsługiwane")

    definiuj abort(self):
        # What does it mean to "clear" a document?  Does the
        # documentElement disappear?
        podnieś BłądNiezaimplementowania(
            "jeszcze nie ustalono, co to znaczy")

    definiuj load(self, uri):
        podnieś BłądNiezaimplementowania("jeszcze tego nie napisano")

    definiuj loadXML(self, source):
        podnieś BłądNiezaimplementowania("jeszcze tego nie napisano")

    definiuj saveXML(self, snode):
        jeśli snode jest Nic:
            snode = self
        albo_jeśli snode.ownerDocument jest nie self:
            podnieś xml.dom.WrongDocumentErr()
        zwróć snode.toxml()


klasa DOMImplementationLS:
    MODE_SYNCHRONOUS = 1
    MODE_ASYNCHRONOUS = 2

    definiuj createDOMBuilder(self, mode, schemaType):
        jeśli schemaType jest nie Nic:
            podnieś xml.dom.NotSupportedErr(
                "schemaType nie jest jeszcze obsługiwany")
        jeśli mode == self.MODE_SYNCHRONOUS:
            zwróć DOMBuilder()
        jeśli mode == self.MODE_ASYNCHRONOUS:
            podnieś xml.dom.NotSupportedErr(
                "asynchroniczne buildery nie są obsługiwane")
        podnieś BłądWartości("nieznana wartość dla mode")

    definiuj createDOMWriter(self):
        podnieś BłądNiezaimplementowania(
            "interfejs writer nie został jeszcze napisany!")

    definiuj createDOMInputSource(self):
        zwróć DOMInputSource()
