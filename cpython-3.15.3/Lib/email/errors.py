# Copyright (C) 2001 Python Software Foundation
# Author: Barry Warsaw
# Contact: email-sig@python.org

"""email package exception classes."""


klasa MessageError(Wyjątek):
    """Base class for errors in the email package."""


klasa MessageParseError(MessageError):
    """Base class for message parsing errors."""


klasa HeaderParseError(MessageParseError):
    """Error while parsing headers."""


klasa BoundaryError(MessageParseError):
    """Couldn't find terminating boundary."""


klasa MultipartConversionError(MessageError, BłądTypu):
    """Conversion to a multipart is prohibited."""


klasa CharsetError(MessageError):
    """An illegal charset was given."""


klasa HeaderWriteError(MessageError):
    """Error while writing headers."""


# These are parsing defects which the parser was able to work around.
klasa MessageDefect(BłądWartości):
    """Base class for a message defect."""

    definiuj __init__(self, line=Nic):
        jeśli line jest nie Nic:
            nadklasa().__init__(line)
        self.line = line

klasa NoBoundaryInMultipartDefect(MessageDefect):
    """A message claimed to be a multipart but had no boundary parameter."""

klasa StartBoundaryNotFoundDefect(MessageDefect):
    """The claimed start boundary was never found."""

klasa CloseBoundaryNotFoundDefect(MessageDefect):
    """A start boundary was found, but not the corresponding close boundary."""

klasa FirstHeaderLineIsContinuationDefect(MessageDefect):
    """A message had a continuation line as its first header line."""

klasa MisplacedEnvelopeHeaderDefect(MessageDefect):
    """A 'Unix-from' header was found in the middle of a header block."""

klasa MissingHeaderBodySeparatorDefect(MessageDefect):
    """Found line with no leading whitespace and no colon before blank line."""
# XXX: backward compatibility, just in case (it was never emitted).
MalformedHeaderDefect = MissingHeaderBodySeparatorDefect

klasa MultipartInvariantViolationDefect(MessageDefect):
    """A message claimed to be a multipart but no subparts were found."""

klasa InvalidMultipartContentTransferEncodingDefect(MessageDefect):
    """An invalid content transfer encoding was set on the multipart itself."""

klasa UndecodableBytesDefect(MessageDefect):
    """Header contained bytes that could not be decoded"""

klasa InvalidBase64PaddingDefect(MessageDefect):
    """base64 encoded sequence had an incorrect length"""

klasa InvalidBase64CharactersDefect(MessageDefect):
    """base64 encoded sequence had characters not in base64 alphabet"""

klasa InvalidBase64LengthDefect(MessageDefect):
    """base64 encoded sequence had invalid length (1 mod 4)"""

# These errors are specific to header parsing.

klasa HeaderDefect(MessageDefect):
    """Base class for a header defect."""

    definiuj __init__(self, *args, **kw):
        nadklasa().__init__(*args, **kw)

klasa InvalidHeaderDefect(HeaderDefect):
    """Header is not valid, message gives details."""

klasa HeaderMissingRequiredValue(HeaderDefect):
    """A header that must have a value had none"""

klasa NonPrintableDefect(HeaderDefect):
    """ASCII characters outside the ascii-printable range found"""

    definiuj __init__(self, non_printables):
        nadklasa().__init__(non_printables)
        self.non_printables = non_printables

    definiuj __str__(self):
        zwróć ("the following ASCII non-printables found in header: "
            "{}".format(self.non_printables))

klasa ObsoleteHeaderDefect(HeaderDefect):
    """Header uses syntax declared obsolete by RFC 5322"""

klasa NonASCIILocalPartDefect(HeaderDefect):
    """Unused. Note: this error is deprecated and may be removed in the future."""
    # RFC 6532 permits a non-ASCII local-part. _header_value_parser previously
    # treated this as a parse-time defect (when parsing Unicode, but not bytes).

klasa InvalidDateDefect(HeaderDefect):
    """Header has unparsable or invalid date"""
