""" Python 'mbcs' Codec for Windows


Cloned by Mark Hammond (mhammond@skippinet.com.au) from ascii.py,
which was written by Marc-Andre Lemburg (mal@lemburg.com).

(c) Copyright CNRI, All Rights Reserved. NO WARRANTY.

"""
# Import them explicitly to cause an ImportError
# on non-Windows systems
od codecs importuj mbcs_encode, mbcs_decode
# for IncrementalDecoder, IncrementalEncoder, ...
importuj codecs

### Codec APIs

encode = mbcs_encode

definiuj decode(input, errors='strict'):
    zwróć mbcs_decode(input, errors, Prawda)

klasa IncrementalEncoder(codecs.IncrementalEncoder):
    definiuj encode(self, input, final=Fałsz):
        zwróć mbcs_encode(input, self.errors)[0]

klasa IncrementalDecoder(codecs.BufferedIncrementalDecoder):
    _buffer_decode = mbcs_decode

klasa StreamWriter(codecs.StreamWriter):
    encode = mbcs_encode

klasa StreamReader(codecs.StreamReader):
    decode = mbcs_decode

### encodings module API

definiuj getregentry():
    zwróć codecs.CodecInfo(
        name='mbcs',
        encode=encode,
        decode=decode,
        incrementalencoder=IncrementalEncoder,
        incrementaldecoder=IncrementalDecoder,
        streamreader=StreamReader,
        streamwriter=StreamWriter,
    )
