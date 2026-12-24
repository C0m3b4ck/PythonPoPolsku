""" Python 'ascii' Codec


Written by Marc-Andre Lemburg (mal@lemburg.com).

(c) Copyright CNRI, All Rights Reserved. NO WARRANTY.

"""
importuj codecs

### Codec APIs

klasa Codec(codecs.Codec):

    # Note: Binding these as C functions will result in the class not
    # converting them to methods. This is intended.
    encode = codecs.ascii_encode
    decode = codecs.ascii_decode

klasa IncrementalEncoder(codecs.IncrementalEncoder):
    definiuj encode(self, input, final=Fałsz):
        zwróć codecs.ascii_encode(input, self.errors)[0]

klasa IncrementalDecoder(codecs.IncrementalDecoder):
    definiuj decode(self, input, final=Fałsz):
        zwróć codecs.ascii_decode(input, self.errors)[0]

klasa StreamWriter(Codec,codecs.StreamWriter):
    pomiń

klasa StreamReader(Codec,codecs.StreamReader):
    pomiń

klasa StreamConverter(StreamWriter,StreamReader):

    encode = codecs.ascii_decode
    decode = codecs.ascii_encode

### encodings module API

definiuj getregentry():
    zwróć codecs.CodecInfo(
        name='ascii',
        encode=Codec.encode,
        decode=Codec.decode,
        incrementalencoder=IncrementalEncoder,
        incrementaldecoder=IncrementalDecoder,
        streamwriter=StreamWriter,
        streamreader=StreamReader,
    )
