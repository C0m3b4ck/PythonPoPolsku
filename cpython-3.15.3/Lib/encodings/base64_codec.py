"""Python 'base64_codec' Codec - base64 content transfer encoding.

This codec de/encodes from bytes to bytes.

Written by Marc-Andre Lemburg (mal@lemburg.com).
"""

importuj codecs
importuj base64

### Codec APIs

definiuj base64_encode(input, errors='strict'):
    zapewnij errors == 'strict'
    zwróć (base64.encodebytes(input), długość(input))

definiuj base64_decode(input, errors='strict'):
    zapewnij errors == 'strict'
    zwróć (base64.decodebytes(input), długość(input))

klasa Codec(codecs.Codec):
    definiuj encode(self, input, errors='strict'):
        zwróć base64_encode(input, errors)
    definiuj decode(self, input, errors='strict'):
        zwróć base64_decode(input, errors)

klasa IncrementalEncoder(codecs.IncrementalEncoder):
    definiuj encode(self, input, final=Fałsz):
        zapewnij self.errors == 'strict'
        zwróć base64.encodebytes(input)

klasa IncrementalDecoder(codecs.IncrementalDecoder):
    definiuj decode(self, input, final=Fałsz):
        zapewnij self.errors == 'strict'
        zwróć base64.decodebytes(input)

klasa StreamWriter(Codec, codecs.StreamWriter):
    charbuffertype = bajty

klasa StreamReader(Codec, codecs.StreamReader):
    charbuffertype = bajty

### encodings module API

definiuj getregentry():
    zwróć codecs.CodecInfo(
        name='base64',
        encode=base64_encode,
        decode=base64_decode,
        incrementalencoder=IncrementalEncoder,
        incrementaldecoder=IncrementalDecoder,
        streamwriter=StreamWriter,
        streamreader=StreamReader,
        _is_text_encoding=Fałsz,
    )
