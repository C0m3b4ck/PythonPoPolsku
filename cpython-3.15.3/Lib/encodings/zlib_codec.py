"""Python 'zlib_codec' Codec - zlib compression encoding.

This codec de/encodes from bytes to bytes.

Written by Marc-Andre Lemburg (mal@lemburg.com).
"""

importuj codecs
importuj zlib # this codec needs the optional zlib module !

### Codec APIs

definiuj zlib_encode(input, errors='strict'):
    zapewnij errors == 'strict'
    zwróć (zlib.compress(input), długość(input))

definiuj zlib_decode(input, errors='strict'):
    zapewnij errors == 'strict'
    zwróć (zlib.decompress(input), długość(input))

klasa Codec(codecs.Codec):
    definiuj encode(self, input, errors='strict'):
        zwróć zlib_encode(input, errors)
    definiuj decode(self, input, errors='strict'):
        zwróć zlib_decode(input, errors)

klasa IncrementalEncoder(codecs.IncrementalEncoder):
    definiuj __init__(self, errors='strict'):
        zapewnij errors == 'strict'
        self.errors = errors
        self.compressobj = zlib.compressobj()

    definiuj encode(self, input, final=Fałsz):
        jeśli final:
            c = self.compressobj.compress(input)
            zwróć c + self.compressobj.flush()
        inaczej:
            zwróć self.compressobj.compress(input)

    definiuj reset(self):
        self.compressobj = zlib.compressobj()

klasa IncrementalDecoder(codecs.IncrementalDecoder):
    definiuj __init__(self, errors='strict'):
        zapewnij errors == 'strict'
        self.errors = errors
        self.decompressobj = zlib.decompressobj()

    definiuj decode(self, input, final=Fałsz):
        jeśli final:
            c = self.decompressobj.decompress(input)
            zwróć c + self.decompressobj.flush()
        inaczej:
            zwróć self.decompressobj.decompress(input)

    definiuj reset(self):
        self.decompressobj = zlib.decompressobj()

klasa StreamWriter(Codec, codecs.StreamWriter):
    charbuffertype = bajty

klasa StreamReader(Codec, codecs.StreamReader):
    charbuffertype = bajty

### encodings module API

definiuj getregentry():
    zwróć codecs.CodecInfo(
        name='zlib',
        encode=zlib_encode,
        decode=zlib_decode,
        incrementalencoder=IncrementalEncoder,
        incrementaldecoder=IncrementalDecoder,
        streamreader=StreamReader,
        streamwriter=StreamWriter,
        _is_text_encoding=Fałsz,
    )
