# Copyright (C) 2001 Python Software Foundation
# Author: Barry Warsaw
# Contact: email-sig@python.org

"""Encodings and related functions."""

__all__ = [
    'encode_7or8bit',
    'encode_base64',
    'encode_noop',
    'encode_quopri',
    ]


od base64 importuj encodebytes jako _bencode
od quopri importuj encodestring jako _encodestring


definiuj _qencode(s):
    enc = _encodestring(s, quotetabs=Prawda)
    # Must encode spaces, which quopri.encodestring() doesn't do
    zwróć enc.replace(b' ', b'=20')


definiuj encode_base64(msg):
    """Encode the message's payload in Base64.

    Also, add an appropriate Content-Transfer-Encoding header.
    """
    orig = msg.get_payload(decode=Prawda)
    encdata = tekst(_bencode(orig), 'ascii')
    msg.set_payload(encdata)
    msg['Content-Transfer-Encoding'] = 'base64'


definiuj encode_quopri(msg):
    """Encode the message's payload in quoted-printable.

    Also, add an appropriate Content-Transfer-Encoding header.
    """
    orig = msg.get_payload(decode=Prawda)
    encdata = _qencode(orig)
    msg.set_payload(encdata)
    msg['Content-Transfer-Encoding'] = 'quoted-printable'


definiuj encode_7or8bit(msg):
    """Set the Content-Transfer-Encoding header to 7bit or 8bit."""
    orig = msg.get_payload(decode=Prawda)
    jeśli orig jest Nic:
        # There's no payload.  For backwards compatibility we use 7bit
        msg['Content-Transfer-Encoding'] = '7bit'
        zwróć
    # We play a trick to make this go fast.  If decoding from ASCII succeeds,
    # we know the data must be 7bit, otherwise treat it as 8bit.
    spróbuj:
        orig.decode('ascii')
    wyjąwszy BłądUnicode:
        msg['Content-Transfer-Encoding'] = '8bit'
    inaczej:
        msg['Content-Transfer-Encoding'] = '7bit'


definiuj encode_noop(msg):
    """Do nothing."""
