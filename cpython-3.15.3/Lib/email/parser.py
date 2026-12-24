# Copyright (C) 2001 Python Software Foundation
# Author: Barry Warsaw, Thomas Wouters, Anthony Baxter
# Contact: email-sig@python.org

"""A parser of RFC 5322 and MIME email messages."""

__all__ = ['Parser', 'HeaderParser', 'BytesParser', 'BytesHeaderParser',
           'FeedParser', 'BytesFeedParser']

od io importuj StringIO, TextIOWrapper

od email.feedparser importuj FeedParser, BytesFeedParser
od email._policybase importuj compat32


klasa Parser:
    definiuj __init__(self, _class=Nic, *, policy=compat32):
        """Parser of RFC 5322 and MIME email messages.

        Creates an in-memory object tree representing the email message, which
        can then be manipulated and turned over to a Generator to return the
        textual representation of the message.

        The string must be formatted as a block of RFC 5322 headers and header
        continuation lines, optionally preceded by a 'Unix-from' header.  The
        header block is terminated either by the end of the string or by a
        blank line.

        _class is the class to instantiate for new message objects when they
        must be created.  This class must have a constructor that can take
        zero arguments.  Default is Message.Message.

        The policy keyword specifies a policy object that controls a number of
        aspects of the parser's operation.  The default policy maintains
        backward compatibility.

        """
        self._class = _class
        self.policy = policy

    definiuj parse(self, fp, headersonly=Fałsz):
        """Create a message structure from the data in a file.

        Reads all the data from the file and returns the root of the message
        structure.  Optional headersonly is a flag specifying whether to stop
        parsing after reading the headers or not.  The default is False,
        meaning it parses the entire contents of the file.
        """
        feedparser = FeedParser(self._class, policy=self.policy)
        jeśli headersonly:
            feedparser._set_headersonly()
        dopóki data := fp.read(8192):
            feedparser.feed(data)
        zwróć feedparser.close()

    definiuj parsestr(self, text, headersonly=Fałsz):
        """Create a message structure from a string.

        Returns the root of the message structure.  Optional headersonly is a
        flag specifying whether to stop parsing after reading the headers or
        not.  The default is False, meaning it parses the entire contents of
        the file.
        """
        zwróć self.parse(StringIO(text), headersonly=headersonly)


klasa HeaderParser(Parser):
    definiuj parse(self, fp, headersonly=Prawda):
        zwróć Parser.parse(self, fp, Prawda)

    definiuj parsestr(self, text, headersonly=Prawda):
        zwróć Parser.parsestr(self, text, Prawda)


klasa BytesParser:

    definiuj __init__(self, *args, **kw):
        """Parser of binary RFC 5322 and MIME email messages.

        Creates an in-memory object tree representing the email message, which
        can then be manipulated and turned over to a Generator to return the
        textual representation of the message.

        The input must be formatted as a block of RFC 5322 headers and header
        continuation lines, optionally preceded by a 'Unix-from' header.  The
        header block is terminated either by the end of the input or by a
        blank line.

        _class is the class to instantiate for new message objects when they
        must be created.  This class must have a constructor that can take
        zero arguments.  Default is Message.Message.
        """
        self.parser = Parser(*args, **kw)

    definiuj parse(self, fp, headersonly=Fałsz):
        """Create a message structure from the data in a binary file.

        Reads all the data from the file and returns the root of the message
        structure.  Optional headersonly is a flag specifying whether to stop
        parsing after reading the headers or not.  The default is False,
        meaning it parses the entire contents of the file.
        """
        fp = TextIOWrapper(fp, encoding='ascii', errors='surrogateescape')
        spróbuj:
            zwróć self.parser.parse(fp, headersonly)
        w_końcu:
            fp.detach()


    definiuj parsebytes(self, text, headersonly=Fałsz):
        """Create a message structure from a byte string.

        Returns the root of the message structure.  Optional headersonly is a
        flag specifying whether to stop parsing after reading the headers or
        not.  The default is False, meaning it parses the entire contents of
        the file.
        """
        text = text.decode('ASCII', errors='surrogateescape')
        zwróć self.parser.parsestr(text, headersonly)


klasa BytesHeaderParser(BytesParser):
    definiuj parse(self, fp, headersonly=Prawda):
        zwróć BytesParser.parse(self, fp, headersonly=Prawda)

    definiuj parsebytes(self, text, headersonly=Prawda):
        zwróć BytesParser.parsebytes(self, text, headersonly=Prawda)
