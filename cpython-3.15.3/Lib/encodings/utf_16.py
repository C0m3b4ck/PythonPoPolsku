""" Python 'utf-16' Codec


Written by Marc-Andre Lemburg (mal@lemburg.com).

(c) Copyright CNRI, All Rights Reserved. NO WARRANTY.

"""
importuj codecs, sys

### Codec APIs

encode = codecs.utf_16_encode

definiuj decode(input, errors='strict'):
    zwróć codecs.utf_16_decode(input, errors, Prawda)

klasa IncrementalEncoder(codecs.IncrementalEncoder):
    definiuj __init__(self, errors='strict'):
        codecs.IncrementalEncoder.__init__(self, errors)
        self.encoder = Nic

    definiuj encode(self, input, final=Fałsz):
        jeśli self.encoder jest Nic:
            result = codecs.utf_16_encode(input, self.errors)[0]
            jeśli sys.byteorder == 'little':
                self.encoder = codecs.utf_16_le_encode
            inaczej:
                self.encoder = codecs.utf_16_be_encode
            zwróć result
        zwróć self.encoder(input, self.errors)[0]

    definiuj reset(self):
        codecs.IncrementalEncoder.reset(self)
        self.encoder = Nic

    definiuj getstate(self):
        # state info we return to the caller:
        # 0: stream is in natural order for this platform
        # 2: endianness hasn't been determined yet
        # (we're never writing in unnatural order)
        zwróć (2 jeśli self.encoder jest Nic inaczej 0)

    definiuj setstate(self, state):
        jeśli state:
            self.encoder = Nic
        inaczej:
            jeśli sys.byteorder == 'little':
                self.encoder = codecs.utf_16_le_encode
            inaczej:
                self.encoder = codecs.utf_16_be_encode

klasa IncrementalDecoder(codecs.BufferedIncrementalDecoder):
    definiuj __init__(self, errors='strict'):
        codecs.BufferedIncrementalDecoder.__init__(self, errors)
        self.decoder = Nic

    definiuj _buffer_decode(self, input, errors, final):
        jeśli self.decoder jest Nic:
            (output, consumed, byteorder) = \
                codecs.utf_16_ex_decode(input, errors, 0, final)
            jeśli byteorder == -1:
                self.decoder = codecs.utf_16_le_decode
            albo_jeśli byteorder == 1:
                self.decoder = codecs.utf_16_be_decode
            albo_jeśli consumed >= 2:
                podnieś BłądDekodowaniaUnicode("utf-16", input, 0, 2, "Strumień nie zaczyna się od BOM")
            zwróć (output, consumed)
        zwróć self.decoder(input, self.errors, final)

    definiuj reset(self):
        codecs.BufferedIncrementalDecoder.reset(self)
        self.decoder = Nic

    definiuj getstate(self):
        # additional state info from the base class must be None here,
        # as it isn't passed along to the caller
        state = codecs.BufferedIncrementalDecoder.getstate(self)[0]
        # additional state info we pass to the caller:
        # 0: stream is in natural order for this platform
        # 1: stream is in unnatural order
        # 2: endianness hasn't been determined yet
        jeśli self.decoder jest Nic:
            zwróć (state, 2)
        addstate = liczba_całkowita((sys.byteorder == "big") !=
                       (self.decoder jest codecs.utf_16_be_decode))
        zwróć (state, addstate)

    definiuj setstate(self, state):
        # state[1] will be ignored by BufferedIncrementalDecoder.setstate()
        codecs.BufferedIncrementalDecoder.setstate(self, state)
        state = state[1]
        jeśli state == 0:
            self.decoder = (codecs.utf_16_be_decode
                            jeśli sys.byteorder == "big"
                            inaczej codecs.utf_16_le_decode)
        albo_jeśli state == 1:
            self.decoder = (codecs.utf_16_le_decode
                            jeśli sys.byteorder == "big"
                            inaczej codecs.utf_16_be_decode)
        inaczej:
            self.decoder = Nic

klasa StreamWriter(codecs.StreamWriter):
    definiuj __init__(self, stream, errors='strict'):
        codecs.StreamWriter.__init__(self, stream, errors)
        self.encoder = Nic

    definiuj reset(self):
        codecs.StreamWriter.reset(self)
        self.encoder = Nic

    definiuj encode(self, input, errors='strict'):
        jeśli self.encoder jest Nic:
            result = codecs.utf_16_encode(input, errors)
            jeśli sys.byteorder == 'little':
                self.encoder = codecs.utf_16_le_encode
            inaczej:
                self.encoder = codecs.utf_16_be_encode
            zwróć result
        inaczej:
            zwróć self.encoder(input, errors)

klasa StreamReader(codecs.StreamReader):

    definiuj reset(self):
        codecs.StreamReader.reset(self)
        spróbuj:
            usuń self.decode
        wyjąwszy BłądAtrybutu:
            pomiń

    definiuj decode(self, input, errors='strict'):
        (object, consumed, byteorder) = \
            codecs.utf_16_ex_decode(input, errors, 0, Fałsz)
        jeśli byteorder == -1:
            self.decode = codecs.utf_16_le_decode
        albo_jeśli byteorder == 1:
            self.decode = codecs.utf_16_be_decode
        albo_jeśli consumed>=2:
            podnieś BłądDekodowaniaUnicode("utf-16", input, 0, 2, "Strumień nie zaczyna się od BOM")
        zwróć (object, consumed)

### encodings module API

definiuj getregentry():
    zwróć codecs.CodecInfo(
        name='utf-16',
        encode=encode,
        decode=decode,
        incrementalencoder=IncrementalEncoder,
        incrementaldecoder=IncrementalDecoder,
        streamreader=StreamReader,
        streamwriter=StreamWriter,
    )
