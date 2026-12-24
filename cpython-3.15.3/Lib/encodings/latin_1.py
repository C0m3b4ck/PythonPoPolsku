""" Python 'latin-1' Codec


Written by Marc-Andre Lemburg (mal@lemburg.com).

(c) Copyright CNRI, All Rights Reserved. NO WARRANTY.

"""
importuj codecs

### Codec APIs

klasa Codec(codecs.Codec):

    # Note: Binding these as C functions will result in the class not
    # converting them to methods. This is intended.
    encode = codecs.latin_1_encode
    decode = codecs.latin_1_decode

klasa IncrementalEncoder(codecs.IncrementalEncoder):
    definiuj encode(self, input, final=Fałsz):
        zwróć codecs.latin_1_encode(input,self.errors)[0]

klasa IncrementalDecoder(codecs.IncrementalDecoder):
    definiuj decode(self, input, final=Fałsz):
        zwróć codecs.latin_1_decode(input,self.errors)[0]

klasa StreamWriter(Codec,codecs.StreamWriter):
    pomiń

klasa StreamReader(Codec,codecs.StreamReader):
    pomiń

klasa StreamConverter(StreamWriter,StreamReader):

    encode = codecs.latin_1_decode
    decode = codecs.latin_1_encode

### encodings module API

definiuj getregentry():
    zwróć codecs.CodecInfo(
        name='iso8859-1',
        encode=Codec.encode,
        decode=Codec.decode,
        incrementalencoder=IncrementalEncoder,
        incrementaldecoder=IncrementalDecoder,
        streamreader=StreamReader,
        streamwriter=StreamWriter,
    )
