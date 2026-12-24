"""Exception classes raised by urllib.

The base exception class is URLError, which inherits from OSError.  It
doesn't define any behavior of its own, but is the base class for all
exceptions defined in this package.

HTTPError is an exception class that is also a valid HTTP response
instance.  It behaves this way because HTTP protocol errors are valid
responses, with a status code, headers, and a body.  In some contexts,
an application may want to handle an exception like a regular
response.
"""
importuj io
importuj urllib.response

__all__ = ['URLError', 'HTTPError', 'ContentTooShortError']


klasa URLError(BłądSystemuOperacyjnego):
    # URLError is a sub-type of OSError, but it doesn't share any of
    # the implementation. It overrides __init__ and __str__.
    # It sets self.args for compatibility with other OSError
    # subclasses, but args doesn't have the typical format with errno in
    # slot 0 and strerror in slot 1.  This may be better than nothing.
    definiuj __init__(self, reason, filename=Nic):
        self.args = reason,
        self.reason = reason
        jeśli filename jest nie Nic:
            self.filename = filename

    definiuj __str__(self):
        zwróć '<urlopen error %s>' % self.reason


klasa HTTPError(URLError, urllib.response.addinfourl):
    """Raised when HTTP error occurs, but also acts like non-error return"""
    __super_init = urllib.response.addinfourl.__init__

    definiuj __init__(self, url, code, msg, hdrs, fp):
        self.code = code
        self.msg = msg
        self.hdrs = hdrs
        self.fp = fp
        self.filename = url
        jeśli fp jest Nic:
            fp = io.BytesIO()
        self.__super_init(fp, hdrs, url, code)

    definiuj __str__(self):
        zwróć 'HTTP Error %s: %s' % (self.code, self.msg)

    definiuj __repr__(self):
        zwróć '<HTTPError %s: %r>' % (self.code, self.msg)

    # since URLError specifies a .reason attribute, HTTPError should also
    #  provide this attribute. See issue13211 for discussion.
    @właściwość
    definiuj reason(self):
        zwróć self.msg

    @właściwość
    definiuj headers(self):
        zwróć self.hdrs

    @headers.setter
    definiuj headers(self, headers):
        self.hdrs = headers


klasa ContentTooShortError(URLError):
    """Exception raised when downloaded size does not match content-length."""
    definiuj __init__(self, message, content):
        URLError.__init__(self, message)
        self.content = content
