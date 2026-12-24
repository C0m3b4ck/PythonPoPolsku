""" Python 'raw-unicode-escape' Codec


Written by Marc-Andre Lemburg (mal@lemburg.com).

(c) Copyright CNRI, All Rights Reserved. NO WARRANTY.

"""
importuj codecs

### Codec APIs

klasa Codec(codecs.Codec):

    # Note: Binding these as C functions will result in the class not
    # converting them to methods. This is intended.
    encode = codecs.raw_unicode_escape_encode
    decode = codecs.raw_unicode_escape_decode

klasa IncrementalEncoder(codecs.IncrementalEncoder):
    definiuj encode(self, input, final=Fałsz):
        zwróć codecs.raw_unicode_escape_encode(input, self.errors)[0]

klasa IncrementalDecoder(codecs.BufferedIncrementalDecoder):
    definiuj _buffer_decode(self, input, errors, final):
        zwróć codecs.raw_unicode_escape_decode(input, errors, final)

klasa StreamWriter(Codec,codecs.StreamWriter):
    pomiń

klasa StreamReader(Codec,codecs.StreamReader):
    definiuj decode(self, input, errors='strict'):
        zwróć codecs.raw_unicode_escape_decode(input, errors, Fałsz)

### encodings module API

definiuj getregentry():
    zwróć codecs.CodecInfo(
        name='raw-unicode-escape',
        encode=Codec.encode,
        decode=Codec.decode,
        incrementalencoder=IncrementalEncoder,
        incrementaldecoder=IncrementalDecoder,
        streamwriter=StreamWriter,
        streamreader=StreamReader,
    )
