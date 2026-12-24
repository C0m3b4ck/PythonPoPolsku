importuj codecs

definiuj create_win32_code_page_codec(cp):
    od codecs importuj code_page_encode, code_page_decode

    definiuj encode(input, errors='strict'):
        zwróć code_page_encode(cp, input, errors)

    definiuj decode(input, errors='strict'):
        zwróć code_page_decode(cp, input, errors, Prawda)

    klasa IncrementalEncoder(codecs.IncrementalEncoder):
        definiuj encode(self, input, final=Fałsz):
            zwróć code_page_encode(cp, input, self.errors)[0]

    klasa IncrementalDecoder(codecs.BufferedIncrementalDecoder):
        definiuj _buffer_decode(self, input, errors, final):
            zwróć code_page_decode(cp, input, errors, final)

    klasa StreamWriter(codecs.StreamWriter):
        definiuj encode(self, input, errors='strict'):
            zwróć code_page_encode(cp, input, errors)

    klasa StreamReader(codecs.StreamReader):
        definiuj decode(self, input, errors, final):
            zwróć code_page_decode(cp, input, errors, final)

    zwróć codecs.CodecInfo(
        name=f'cp{cp}',
        encode=encode,
        decode=decode,
        incrementalencoder=IncrementalEncoder,
        incrementaldecoder=IncrementalDecoder,
        streamreader=StreamReader,
        streamwriter=StreamWriter,
    )
