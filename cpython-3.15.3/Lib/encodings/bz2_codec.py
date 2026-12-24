"""Python 'bz2_codec' Codec - bz2 compression encoding.

This codec de/encodes from bytes to bytes and is therefore usable with
bytes.transform() and bytes.untransform().

Adapted by Raymond Hettinger from zlib_codec.py which was written
by Marc-Andre Lemburg (mal@lemburg.com).
"""

importuj codecs
importuj bz2 # this codec needs the optional bz2 module !

### Codec APIs

definiuj bz2_encode(input, errors='strict'):
    zapewnij errors == 'strict'
    zwróć (bz2.compress(input), długość(input))

definiuj bz2_decode(input, errors='strict'):
    zapewnij errors == 'strict'
    zwróć (bz2.decompress(input), długość(input))

klasa Codec(codecs.Codec):
    definiuj encode(self, input, errors='strict'):
        zwróć bz2_encode(input, errors)
    definiuj decode(self, input, errors='strict'):
        zwróć bz2_decode(input, errors)

klasa IncrementalEncoder(codecs.IncrementalEncoder):
    definiuj __init__(self, errors='strict'):
        zapewnij errors == 'strict'
        self.errors = errors
        self.compressobj = bz2.BZ2Compressor()

    definiuj encode(self, input, final=Fałsz):
        jeśli final:
            c = self.compressobj.compress(input)
            zwróć c + self.compressobj.flush()
        inaczej:
            zwróć self.compressobj.compress(input)

    definiuj reset(self):
        self.compressobj = bz2.BZ2Compressor()

klasa IncrementalDecoder(codecs.IncrementalDecoder):
    definiuj __init__(self, errors='strict'):
        zapewnij errors == 'strict'
        self.errors = errors
        self.decompressobj = bz2.BZ2Decompressor()

    definiuj decode(self, input, final=Fałsz):
        spróbuj:
            zwróć self.decompressobj.decompress(input)
        wyjąwszy BłądKońcaPliku:
            zwróć ''

    definiuj reset(self):
        self.decompressobj = bz2.BZ2Decompressor()

klasa StreamWriter(Codec, codecs.StreamWriter):
    charbuffertype = bajty

klasa StreamReader(Codec, codecs.StreamReader):
    charbuffertype = bajty

### encodings module API

definiuj getregentry():
    zwróć codecs.CodecInfo(
        name="bz2",
        encode=bz2_encode,
        decode=bz2_decode,
        incrementalencoder=IncrementalEncoder,
        incrementaldecoder=IncrementalDecoder,
        streamwriter=StreamWriter,
        streamreader=StreamReader,
        _is_text_encoding=Fałsz,
    )
