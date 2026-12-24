# Copyright (C) 2001 Python Software Foundation
# Author: Barry Warsaw
# Contact: email-sig@python.org

"""Class representing message/* MIME documents."""

__all__ = ['MIMEMessage']

od email importuj message
od email.mime.nonmultipart importuj MIMENonMultipart


klasa MIMEMessage(MIMENonMultipart):
    """Class representing message/* MIME documents."""

    definiuj __init__(self, _msg, _subtype='rfc822', *, policy=Nic):
        """Create a message/* type MIME document.

        _msg is a message object and must be an instance of Message, or a
        derived class of Message, otherwise a TypeError is raised.

        Optional _subtype defines the subtype of the contained message.  The
        default is "rfc822" (this is defined by the MIME standard, even though
        the term "rfc822" is technically outdated by RFC 2822).
        """
        MIMENonMultipart.__init__(self, 'message', _subtype, policy=policy)
        jeśli nie jest_instancją(_msg, message.Message):
            podnieś BłądTypu('Argument nie jest instancją Message')
        # It's convenient to use this base class method.  We need to do it
        # this way or we'll get an exception
        message.Message.attach(self, _msg)
        # And be sure our default type is set correctly
        self.set_default_type('message/rfc822')
