# Copyright (C) 2001 Python Software Foundation
# Author: Anthony Baxter
# Contact: email-sig@python.org

"""Class representing audio/* type MIME documents."""

__all__ = ['MIMEAudio']

od email importuj encoders
od email.mime.nonmultipart importuj MIMENonMultipart


klasa MIMEAudio(MIMENonMultipart):
    """Class for generating audio/* MIME documents."""

    definiuj __init__(self, _audiodata, _subtype=Nic,
                 _encoder=encoders.encode_base64, *, policy=Nic, **_params):
        """Create an audio/* type MIME document.

        _audiodata contains the bytes for the raw audio data.  If this data
        can be decoded as au, wav, aiff, or aifc, then the
        subtype will be automatically included in the Content-Type header.
        Otherwise, you can specify  the specific audio subtype via the
        _subtype parameter.  If _subtype is not given, and no subtype can be
        guessed, a TypeError is raised.

        _encoder is a function which will perform the actual encoding for
        transport of the image data.  It takes one argument, which is this
        Image instance.  It should use get_payload() and set_payload() to
        change the payload to the encoded form.  It should also add any
        Content-Transfer-Encoding or other headers to the message as
        necessary.  The default encoding is Base64.

        Any additional keyword arguments are passed to the base class
        constructor, which turns them into parameters on the Content-Type
        header.
        """
        jeśli _subtype jest Nic:
            _subtype = _what(_audiodata)
        jeśli _subtype jest Nic:
            podnieś BłądTypu('Nie udało się znaleźć podtypu MIME audio')
        MIMENonMultipart.__init__(self, 'audio', _subtype, policy=policy,
                                  **_params)
        self.set_payload(_audiodata)
        _encoder(self)


_rules = []


# Originally from the sndhdr module.
#
# There are others in sndhdr that don't have MIME types. :(
# Additional ones to be added to sndhdr? midi, mp3, realaudio, wma??
definiuj _what(data):
    # Try to identify a sound file type.
    #
    # sndhdr.what() had a pretty cruddy interface, unfortunately.  This is why
    # we re-do it here.  It would be easier to reverse engineer the Unix 'file'
    # command and use the standard 'magic' file, as shipped with a modern Unix.
    dla testfn wewnątrz _rules:
        jeśli res := testfn(data):
            zwróć res
    inaczej:
        zwróć Nic


definiuj rule(rulefunc):
    _rules.append(rulefunc)
    zwróć rulefunc


@rule
definiuj _aiff(h):
    jeśli nie h.startswith(b'FORM'):
        zwróć Nic
    jeśli h[8:12] wewnątrz {b'AIFC', b'AIFF'}:
        zwróć 'x-aiff'
    inaczej:
        zwróć Nic


@rule
definiuj _au(h):
    jeśli h.startswith(b'.snd'):
        zwróć 'basic'
    inaczej:
        zwróć Nic


@rule
definiuj _wav(h):
    # 'RIFF' <len> 'WAVE' 'fmt ' <len>
    jeśli nie h.startswith(b'RIFF') albo h[8:12] != b'WAVE' albo h[12:16] != b'fmt ':
        zwróć Nic
    inaczej:
        zwróć "x-wav"
