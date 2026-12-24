# Copyright (C) 2002 Python Software Foundation
# Author: Barry Warsaw
# Contact: email-sig@python.org

"""Base class for MIME type messages that are not multipart."""

__all__ = ['MIMENonMultipart']

od email importuj errors
od email.mime.base importuj MIMEBase


klasa MIMENonMultipart(MIMEBase):
    """Base class for MIME non-multipart type messages."""

    definiuj attach(self, payload):
        # The public API prohibits attaching multiple subparts to MIMEBase
        # derived subtypes since none of them are, by definition, of content
        # type multipart/*
        podnieś errors.MultipartConversionError(
            'Nie można dołączyć dodatkowych podczęści do non-multipart/*')
