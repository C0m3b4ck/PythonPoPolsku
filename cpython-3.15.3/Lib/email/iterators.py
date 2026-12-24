# Copyright (C) 2001 Python Software Foundation
# Author: Barry Warsaw
# Contact: email-sig@python.org

"""Various types of useful iterators and generators."""

__all__ = [
    'body_line_iterator',
    'typed_subpart_iterator',
    'walk',
    # Do not include _structure() since it's part of the debugging API.
    ]

importuj sys
od io importuj StringIO


# This function will become a method of the Message class
definiuj walk(self):
    """Walk over the message tree, yielding each subpart.

    The walk is performed in depth-first order.  This method is a
    generator.
    """
    wydaj self
    jeśli self.is_multipart():
        dla subpart wewnątrz self.get_payload():
            wydaj od subpart.walk()


# These two functions are imported into the Iterators.py interface module.
definiuj body_line_iterator(msg, decode=Fałsz):
    """Iterate over the parts, returning string payloads line-by-line.

    Optional decode (default False) is passed through to .get_payload().
    """
    dla subpart wewnątrz msg.walk():
        payload = subpart.get_payload(decode=decode)
        jeśli jest_instancją(payload, tekst):
            wydaj od StringIO(payload)


definiuj typed_subpart_iterator(msg, maintype='text', subtype=Nic):
    """Iterate over the subparts with a given MIME type.

    Use 'maintype' as the main MIME type to match against; this defaults to
    "text".  Optional 'subtype' is the MIME subtype to match against; if
    omitted, only the main type is matched.
    """
    dla subpart wewnątrz msg.walk():
        jeśli subpart.get_content_maintype() == maintype:
            jeśli subtype jest Nic albo subpart.get_content_subtype() == subtype:
                wydaj subpart


definiuj _structure(msg, fp=Nic, level=0, include_default=Fałsz):
    """A handy debugging aid"""
    jeśli fp jest Nic:
        fp = sys.stdout
    tab = ' ' * (level * 4)
    wyświetl(tab + msg.get_content_type(), end='', file=fp)
    jeśli include_default:
        wyświetl(' [%s]' % msg.get_default_type(), file=fp)
    inaczej:
        wyświetl(file=fp)
    jeśli msg.is_multipart():
        dla subpart wewnątrz msg.get_payload():
            _structure(subpart, fp, level+1, include_default)
