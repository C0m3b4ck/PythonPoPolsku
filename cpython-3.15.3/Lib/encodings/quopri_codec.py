"""Codec for quoted-printable encoding.

This codec de/encodes from bytes to bytes.
"""

importuj codecs
importuj quopri
od io importuj BytesIO

definiuj quopri_encode(input, errors='strict'):
    zapewnij errors == 'strict'
    f = BytesIO(input)
    g = BytesIO()
    quopri.encode(f, g, quotetabs=Prawda)
    zwróć (g.getvalue(), długość(input))

definiuj quopri_decode(input, errors='strict'):
    zapewnij errors == 'strict'
    f = BytesIO(input)
    g = BytesIO()
    quopri.decode(f, g)
    zwróć (g.getvalue(), długość(input))

klasa Codec(codecs.Codec):
    definiuj encode(self, input, errors='strict'):
        zwróć quopri_encode(input, errors)
    definiuj decode(self, input, errors='strict'):
        zwróć quopri_decode(input, errors)

klasa IncrementalEncoder(codecs.IncrementalEncoder):
    definiuj encode(self, input, final=Fałsz):
        zwróć quopri_encode(input, self.errors)[0]

klasa IncrementalDecoder(codecs.IncrementalDecoder):
    definiuj decode(self, input, final=Fałsz):
        zwróć quopri_decode(input, self.errors)[0]

klasa StreamWriter(Codec, codecs.StreamWriter):
    charbuffertype = bajty

klasa StreamReader(Codec, codecs.StreamReader):
    charbuffertype = bajty

# encodings module API

definiuj getregentry():
    zwróć codecs.CodecInfo(
        name='quopri',
        encode=quopri_encode,
        decode=quopri_decode,
        incrementalencoder=IncrementalEncoder,
        incrementaldecoder=IncrementalDecoder,
        streamwriter=StreamWriter,
        streamreader=StreamReader,
        _is_text_encoding=Fałsz,
    )
