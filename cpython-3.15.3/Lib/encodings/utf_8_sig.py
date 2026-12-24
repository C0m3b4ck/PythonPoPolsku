""" Python 'utf-8-sig' Codec
This work similar to UTF-8 with the following changes:

* On encoding/writing a UTF-8 encoded BOM will be prepended/written as the
  first three bytes.

* On decoding/reading if the first three bytes are a UTF-8 encoded BOM, these
  bytes will be skipped.
"""
importuj codecs

### Codec APIs

definiuj encode(input, errors='strict'):
    zwróć (codecs.BOM_UTF8 + codecs.utf_8_encode(input, errors)[0],
            długość(input))

definiuj decode(input, errors='strict'):
    prefix = 0
    jeśli input[:3] == codecs.BOM_UTF8:
        input = input[3:]
        prefix = 3
    (output, consumed) = codecs.utf_8_decode(input, errors, Prawda)
    zwróć (output, consumed+prefix)

klasa IncrementalEncoder(codecs.IncrementalEncoder):
    definiuj __init__(self, errors='strict'):
        codecs.IncrementalEncoder.__init__(self, errors)
        self.first = 1

    definiuj encode(self, input, final=Fałsz):
        jeśli self.first:
            self.first = 0
            zwróć codecs.BOM_UTF8 + \
                   codecs.utf_8_encode(input, self.errors)[0]
        inaczej:
            zwróć codecs.utf_8_encode(input, self.errors)[0]

    definiuj reset(self):
        codecs.IncrementalEncoder.reset(self)
        self.first = 1

    definiuj getstate(self):
        zwróć self.first

    definiuj setstate(self, state):
        self.first = state

klasa IncrementalDecoder(codecs.BufferedIncrementalDecoder):
    definiuj __init__(self, errors='strict'):
        codecs.BufferedIncrementalDecoder.__init__(self, errors)
        self.first = 1

    definiuj _buffer_decode(self, input, errors, final):
        jeśli self.first:
            jeśli długość(input) < 3:
                jeśli codecs.BOM_UTF8.startswith(input):
                    # not enough data to decide if this really is a BOM
                    # => try again on the next call
                    zwróć ("", 0)
                inaczej:
                    self.first = 0
            inaczej:
                self.first = 0
                jeśli input[:3] == codecs.BOM_UTF8:
                    (output, consumed) = \
                       codecs.utf_8_decode(input[3:], errors, final)
                    zwróć (output, consumed+3)
        zwróć codecs.utf_8_decode(input, errors, final)

    definiuj reset(self):
        codecs.BufferedIncrementalDecoder.reset(self)
        self.first = 1

    definiuj getstate(self):
        state = codecs.BufferedIncrementalDecoder.getstate(self)
        # state[1] must be 0 here, as it isn't passed along to the caller
        zwróć (state[0], self.first)

    definiuj setstate(self, state):
        # state[1] will be ignored by BufferedIncrementalDecoder.setstate()
        codecs.BufferedIncrementalDecoder.setstate(self, state)
        self.first = state[1]

klasa StreamWriter(codecs.StreamWriter):
    definiuj reset(self):
        codecs.StreamWriter.reset(self)
        spróbuj:
            usuń self.encode
        wyjąwszy BłądAtrybutu:
            pomiń

    definiuj encode(self, input, errors='strict'):
        self.encode = codecs.utf_8_encode
        zwróć encode(input, errors)

klasa StreamReader(codecs.StreamReader):
    definiuj reset(self):
        codecs.StreamReader.reset(self)
        spróbuj:
            usuń self.decode
        wyjąwszy BłądAtrybutu:
            pomiń

    definiuj decode(self, input, errors='strict'):
        jeśli długość(input) < 3:
            jeśli codecs.BOM_UTF8.startswith(input):
                # not enough data to decide if this is a BOM
                # => try again on the next call
                zwróć ("", 0)
        albo_jeśli input[:3] == codecs.BOM_UTF8:
            self.decode = codecs.utf_8_decode
            (output, consumed) = codecs.utf_8_decode(input[3:],errors)
            zwróć (output, consumed+3)
        # (else) no BOM present
        self.decode = codecs.utf_8_decode
        zwróć codecs.utf_8_decode(input, errors)

### encodings module API

definiuj getregentry():
    zwróć codecs.CodecInfo(
        name='utf-8-sig',
        encode=encode,
        decode=decode,
        incrementalencoder=IncrementalEncoder,
        incrementaldecoder=IncrementalDecoder,
        streamreader=StreamReader,
        streamwriter=StreamWriter,
    )
