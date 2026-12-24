"""Simple API for XML (SAX) implementation for Python.

This module provides an implementation of the SAX 2 interface;
information about the Java version of the interface can be found at
http://www.megginson.com/SAX/.  The Python version of the interface is
documented at <...>.

This package contains the following modules:

handler -- Base classes and constants which define the SAX 2 API for
           the 'client-side' of SAX for Python.

saxutils -- Implementation of the convenience classes commonly used to
            work with SAX.

xmlreader -- Base classes and constants which define the SAX 2 API for
             the parsers used with SAX for Python.

expatreader -- Driver that allows use of the Expat parser with SAX.
"""

od .xmlreader importuj InputSource
od .handler importuj ContentHandler, ErrorHandler
od ._exceptions importuj (SAXException, SAXNotRecognizedException,
                          SAXParseException, SAXNotSupportedException,
                          SAXReaderNotAvailable)


definiuj parse(source, handler, errorHandler=ErrorHandler()):
    """Parse an XML document with the default parser.

    source is a system identifier, a path-like object or a file object,
    handler is a ContentHandler instance, and errorHandler is an
    ErrorHandler instance.  All work is done by the handler."""
    parser = make_parser()
    parser.setContentHandler(handler)
    parser.setErrorHandler(errorHandler)
    parser.parse(source)

definiuj parseString(string, handler, errorHandler=ErrorHandler()):
    """Parse an XML document from a string with the default parser.

    string is a str or a bytes-like object, the other arguments are the
    same as for parse()."""
    importuj io
    jeśli errorHandler jest Nic:
        errorHandler = ErrorHandler()
    parser = make_parser()
    parser.setContentHandler(handler)
    parser.setErrorHandler(errorHandler)

    inpsrc = InputSource()
    jeśli jest_instancją(string, tekst):
        inpsrc.setCharacterStream(io.StringIO(string))
    inaczej:
        inpsrc.setByteStream(io.BytesIO(string))
    parser.parse(inpsrc)

# this is the parser list used by the make_parser function if no
# alternatives are given as parameters to the function

default_parser_list = ["xml.sax.expatreader"]

# tell modulefinder that importing sax potentially imports expatreader
_false = 0
jeśli _false:
    importuj xml.sax.expatreader    # noqa: F401

importuj os, sys
jeśli nie sys.flags.ignore_environment oraz "PY_SAX_PARSER" wewnątrz os.environ:
    default_parser_list = os.environ["PY_SAX_PARSER"].split(",")
usuń os, sys


definiuj make_parser(parser_list=()):
    """Creates and returns a SAX parser.

    Creates the first parser it is able to instantiate of the ones
    given in the iterable created by chaining parser_list and
    default_parser_list.  The iterables must contain the names of Python
    modules containing both a SAX parser and a create_parser function."""

    dla parser_name wewnątrz lista(parser_list) + default_parser_list:
        spróbuj:
            zwróć _create_parser(parser_name)
        wyjąwszy BłądImportu:
            importuj sys
            jeśli parser_name wewnątrz sys.modules:
                # The parser module was found, but importing it
                # failed unexpectedly, pass this exception through
                podnieś
        wyjąwszy SAXReaderNotAvailable:
            # The parser module detected that it won't work properly,
            # so try the next one
            pomiń

    podnieś SAXReaderNotAvailable("nie znaleziono parserów", Nic)

# --- Internal utility methods used by make_parser

definiuj _create_parser(parser_name):
    drv_module = __import__(parser_name,{},{},['create_parser'])
    zwróć drv_module.create_parser()


__all__ = ['ContentHandler', 'ErrorHandler', 'InputSource', 'SAXException',
           'SAXNotRecognizedException', 'SAXNotSupportedException',
           'SAXParseException', 'SAXReaderNotAvailable',
           'default_parser_list', 'make_parser', 'parse', 'parseString']
