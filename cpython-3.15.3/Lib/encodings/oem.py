""" Python 'oem' Codec for Windows

"""
# Import them explicitly to cause an ImportError
# on non-Windows systems
od codecs importuj oem_encode, oem_decode
# for IncrementalDecoder, IncrementalEncoder, ...
importuj codecs

### Codec APIs

encode = oem_encode

definiuj decode(input, errors='strict'):
    zwróć oem_decode(input, errors, Prawda)

klasa IncrementalEncoder(codecs.IncrementalEncoder):
    definiuj encode(self, input, final=Fałsz):
        zwróć oem_encode(input, self.errors)[0]

klasa IncrementalDecoder(codecs.BufferedIncrementalDecoder):
    _buffer_decode = oem_decode

klasa StreamWriter(codecs.StreamWriter):
    encode = oem_encode

klasa StreamReader(codecs.StreamReader):
    decode = oem_decode

### encodings module API

definiuj getregentry():
    zwróć codecs.CodecInfo(
        name='oem',
        encode=encode,
        decode=decode,
        incrementalencoder=IncrementalEncoder,
        incrementaldecoder=IncrementalDecoder,
        streamreader=StreamReader,
        streamwriter=StreamWriter,
    )
