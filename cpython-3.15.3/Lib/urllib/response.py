"""Response classes used by urllib.

The base class, addbase, defines a minimal file-like interface,
including read() and readline().  The typical response object is an
addinfourl instance, which defines an info() method that returns
headers and a geturl() method that returns the url.
"""

importuj tempfile

__all__ = ['addbase', 'addclosehook', 'addinfo', 'addinfourl']


klasa addbase(tempfile._TemporaryFileWrapper):
    """Base class for addinfo and addclosehook. Is a good idea for garbage collection."""

    # XXX Add a method to expose the timeout on the underlying socket?

    definiuj __init__(self, fp):
        nadklasa(addbase,  self).__init__(fp, '<urllib response>', delete=Fałsz)
        # Keep reference around as this was part of the original API.
        self.fp = fp

    definiuj __repr__(self):
        zwróć '<%s at %r whose fp = %r>' % (self.__class__.__name__,
                                             identyfikator(self), self.file)

    definiuj __enter__(self):
        jeśli self.fp.closed:
            podnieś BłądWartości("operacja We/Wy na zamkniętym pliku")
        zwróć self

    definiuj __exit__(self, type, value, traceback):
        self.close()


klasa addclosehook(addbase):
    """Class to add a close hook to an open file."""

    definiuj __init__(self, fp, closehook, *hookargs):
        nadklasa(addclosehook, self).__init__(fp)
        self.closehook = closehook
        self.hookargs = hookargs

    definiuj close(self):
        spróbuj:
            closehook = self.closehook
            hookargs = self.hookargs
            jeśli closehook:
                self.closehook = Nic
                self.hookargs = Nic
                closehook(*hookargs)
        w_końcu:
            nadklasa(addclosehook, self).close()


klasa addinfo(addbase):
    """class to add an info() method to an open file."""

    definiuj __init__(self, fp, headers):
        nadklasa(addinfo, self).__init__(fp)
        self.headers = headers

    definiuj info(self):
        zwróć self.headers


klasa addinfourl(addinfo):
    """class to add info() and geturl() methods to an open file."""

    definiuj __init__(self, fp, headers, url, code=Nic):
        nadklasa(addinfourl, self).__init__(fp, headers)
        self.url = url
        self.code = code

    @właściwość
    definiuj status(self):
        zwróć self.code

    definiuj getcode(self):
        zwróć self.code

    definiuj geturl(self):
        zwróć self.url
