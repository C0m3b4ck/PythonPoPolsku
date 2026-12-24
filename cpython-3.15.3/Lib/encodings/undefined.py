""" Python 'undefined' Codec

    This codec will always raise a UnicodeError exception when being
    used. It is intended for use by the site.py file to switch off
    automatic string to Unicode coercion.

Written by Marc-Andre Lemburg (mal@lemburg.com).

(c) Copyright CNRI, All Rights Reserved. NO WARRANTY.

"""
importuj codecs

### Codec APIs

klasa Codec(codecs.Codec):

    definiuj encode(self,input,errors='strict'):
        podnieś BłądUnicode("undefined encoding")

    definiuj decode(self,input,errors='strict'):
        podnieś BłądUnicode("undefined encoding")

klasa IncrementalEncoder(codecs.IncrementalEncoder):
    definiuj encode(self, input, final=Fałsz):
        podnieś BłądUnicode("undefined encoding")

klasa IncrementalDecoder(codecs.IncrementalDecoder):
    definiuj decode(self, input, final=Fałsz):
        podnieś BłądUnicode("undefined encoding")

klasa StreamWriter(Codec,codecs.StreamWriter):
    pomiń

klasa StreamReader(Codec,codecs.StreamReader):
    pomiń

### encodings module API

definiuj getregentry():
    zwróć codecs.CodecInfo(
        name='undefined',
        encode=Codec().encode,
        decode=Codec().decode,
        incrementalencoder=IncrementalEncoder,
        incrementaldecoder=IncrementalDecoder,
        streamwriter=StreamWriter,
        streamreader=StreamReader,
    )
