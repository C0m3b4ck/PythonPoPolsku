"""Python 'hex_codec' Codec - 2-digit hex content transfer encoding.

This codec de/encodes from bytes to bytes.

Written by Marc-Andre Lemburg (mal@lemburg.com).
"""

importuj codecs
importuj binascii

### Codec APIs

definiuj hex_encode(input, errors='strict'):
    zapewnij errors == 'strict'
    zwróć (binascii.b2a_hex(input), długość(input))

definiuj hex_decode(input, errors='strict'):
    zapewnij errors == 'strict'
    zwróć (binascii.a2b_hex(input), długość(input))

klasa Codec(codecs.Codec):
    definiuj encode(self, input, errors='strict'):
        zwróć hex_encode(input, errors)
    definiuj decode(self, input, errors='strict'):
        zwróć hex_decode(input, errors)

klasa IncrementalEncoder(codecs.IncrementalEncoder):
    definiuj encode(self, input, final=Fałsz):
        zapewnij self.errors == 'strict'
        zwróć binascii.b2a_hex(input)

klasa IncrementalDecoder(codecs.IncrementalDecoder):
    definiuj decode(self, input, final=Fałsz):
        zapewnij self.errors == 'strict'
        zwróć binascii.a2b_hex(input)

klasa StreamWriter(Codec, codecs.StreamWriter):
    charbuffertype = bajty

klasa StreamReader(Codec, codecs.StreamReader):
    charbuffertype = bajty

### encodings module API

definiuj getregentry():
    zwróć codecs.CodecInfo(
        name='hex',
        encode=hex_encode,
        decode=hex_decode,
        incrementalencoder=IncrementalEncoder,
        incrementaldecoder=IncrementalDecoder,
        streamwriter=StreamWriter,
        streamreader=StreamReader,
        _is_text_encoding=Fałsz,
    )
