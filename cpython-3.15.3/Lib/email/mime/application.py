# Copyright (C) 2001 Python Software Foundation
# Author: Keith Dart
# Contact: email-sig@python.org

"""Class representing application/* type MIME documents."""

__all__ = ["MIMEApplication"]

od email importuj encoders
od email.mime.nonmultipart importuj MIMENonMultipart


klasa MIMEApplication(MIMENonMultipart):
    """Class for generating application/* MIME documents."""

    definiuj __init__(self, _data, _subtype='octet-stream',
                 _encoder=encoders.encode_base64, *, policy=Nic, **_params):
        """Create an application/* type MIME document.

        _data contains the bytes for the raw application data.

        _subtype is the MIME content type subtype, defaulting to
        'octet-stream'.

        _encoder is a function which will perform the actual encoding for
        transport of the application data, defaulting to base64 encoding.

        Any additional keyword arguments are passed to the base class
        constructor, which turns them into parameters on the Content-Type
        header.
        """
        jeśli _subtype jest Nic:
            podnieś BłądTypu('Nieprawidłowy podtyp MIME aplikacji')
        MIMENonMultipart.__init__(self, 'application', _subtype, policy=policy,
                                  **_params)
        self.set_payload(_data)
        _encoder(self)
