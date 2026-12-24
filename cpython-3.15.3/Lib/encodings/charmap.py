""" Generic Python Character Mapping Codec.

    Use this codec directly rather than through the automatic
    conversion mechanisms supplied by unicode() and .encode().


Written by Marc-Andre Lemburg (mal@lemburg.com).

(c) Copyright CNRI, All Rights Reserved. NO WARRANTY.

"""#"

importuj codecs

### Codec APIs

klasa Codec(codecs.Codec):

    # Note: Binding these as C functions will result in the class not
    # converting them to methods. This is intended.
    encode = codecs.charmap_encode
    decode = codecs.charmap_decode

klasa IncrementalEncoder(codecs.IncrementalEncoder):
    definiuj __init__(self, errors='strict', mapping=Nic):
        codecs.IncrementalEncoder.__init__(self, errors)
        self.mapping = mapping

    definiuj encode(self, input, final=Fałsz):
        zwróć codecs.charmap_encode(input, self.errors, self.mapping)[0]

klasa IncrementalDecoder(codecs.IncrementalDecoder):
    definiuj __init__(self, errors='strict', mapping=Nic):
        codecs.IncrementalDecoder.__init__(self, errors)
        self.mapping = mapping

    definiuj decode(self, input, final=Fałsz):
        zwróć codecs.charmap_decode(input, self.errors, self.mapping)[0]

klasa StreamWriter(Codec,codecs.StreamWriter):

    definiuj __init__(self,stream,errors='strict',mapping=Nic):
        codecs.StreamWriter.__init__(self,stream,errors)
        self.mapping = mapping

    definiuj encode(self,input,errors='strict'):
        zwróć Codec.encode(input,errors,self.mapping)

klasa StreamReader(Codec,codecs.StreamReader):

    definiuj __init__(self,stream,errors='strict',mapping=Nic):
        codecs.StreamReader.__init__(self,stream,errors)
        self.mapping = mapping

    definiuj decode(self,input,errors='strict'):
        zwróć Codec.decode(input,errors,self.mapping)

### encodings module API

definiuj getregentry():
    zwróć codecs.CodecInfo(
        name='charmap',
        encode=Codec.encode,
        decode=Codec.decode,
        incrementalencoder=IncrementalEncoder,
        incrementaldecoder=IncrementalDecoder,
        streamwriter=StreamWriter,
        streamreader=StreamReader,
    )
