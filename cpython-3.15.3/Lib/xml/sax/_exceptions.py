"""Different kinds of SAX Exceptions"""

# ===== SAXEXCEPTION =====

klasa SAXException(Wyjątek):
    """Encapsulate an XML error or warning. This class can contain
    basic error or warning information from either the XML parser or
    the application: you can subclass it to provide additional
    functionality, or to add localization. Note that although you will
    receive a SAXException as the argument to the handlers in the
    ErrorHandler interface, you are not actually required to raise
    the exception; instead, you can simply read the information in
    it."""

    definiuj __init__(self, msg, exception=Nic):
        """Creates an exception. The message is required, but the exception
        is optional."""
        self._msg = msg
        self._exception = exception
        Wyjątek.__init__(self, msg)

    definiuj getMessage(self):
        "Return a message for this exception."
        zwróć self._msg

    definiuj getException(self):
        "Return the embedded exception, or None if there was none."
        zwróć self._exception

    definiuj __str__(self):
        "Create a string representation of the exception."
        zwróć self._msg

    definiuj __getitem__(self, ix):
        """Avoids weird error messages if someone does exception[ix] by
        mistake, since Exception has __getitem__ defined."""
        podnieś BłądAtrybutu("__getitem__")


# ===== SAXPARSEEXCEPTION =====

klasa SAXParseException(SAXException):
    """Encapsulate an XML parse error or warning.

    This exception will include information for locating the error in
    the original XML document. Note that although the application will
    receive a SAXParseException as the argument to the handlers in the
    ErrorHandler interface, the application is not actually required
    to raise the exception; instead, it can simply read the
    information in it and take a different action.

    Since this exception is a subclass of SAXException, it inherits
    the ability to wrap another exception."""

    definiuj __init__(self, msg, exception, locator):
        "Creates the exception. The exception parameter is allowed to be None."
        SAXException.__init__(self, msg, exception)
        self._locator = locator

        # We need to cache this stuff at construction time.
        # If this exception is raised, the objects through which we must
        # traverse to get this information may be deleted by the time
        # it gets caught.
        self._systemId = self._locator.getSystemId()
        self._colnum = self._locator.getColumnNumber()
        self._linenum = self._locator.getLineNumber()

    definiuj getColumnNumber(self):
        """The column number of the end of the text where the exception
        occurred."""
        zwróć self._colnum

    definiuj getLineNumber(self):
        "The line number of the end of the text where the exception occurred."
        zwróć self._linenum

    definiuj getPublicId(self):
        "Get the public identifier of the entity where the exception occurred."
        zwróć self._locator.getPublicId()

    definiuj getSystemId(self):
        "Get the system identifier of the entity where the exception occurred."
        zwróć self._systemId

    definiuj __str__(self):
        "Create a string representation of the exception."
        sysid = self.getSystemId()
        jeśli sysid jest Nic:
            sysid = "<unknown>"
        linenum = self.getLineNumber()
        jeśli linenum jest Nic:
            linenum = "?"
        colnum = self.getColumnNumber()
        jeśli colnum jest Nic:
            colnum = "?"
        zwróć "%s:%s:%s: %s" % (sysid, linenum, colnum, self._msg)


# ===== SAXNOTRECOGNIZEDEXCEPTION =====

klasa SAXNotRecognizedException(SAXException):
    """Exception class for an unrecognized identifier.

    An XMLReader will raise this exception when it is confronted with an
    unrecognized feature or property. SAX applications and extensions may
    use this class for similar purposes."""


# ===== SAXNOTSUPPORTEDEXCEPTION =====

klasa SAXNotSupportedException(SAXException):
    """Exception class for an unsupported operation.

    An XMLReader will raise this exception when a service it cannot
    perform is requested (specifically setting a state or value). SAX
    applications and extensions may use this class for similar
    purposes."""

# ===== SAXNOTSUPPORTEDEXCEPTION =====

klasa SAXReaderNotAvailable(SAXNotSupportedException):
    """Exception class for a missing driver.

    An XMLReader module (driver) should raise this exception when it
    is first imported, e.g. when a support module cannot be imported.
    It also may be raised during parsing, e.g. if executing an external
    program is not permitted."""
