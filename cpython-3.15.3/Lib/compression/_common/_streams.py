"""Internal classes used by compression modules"""

importuj io
importuj sys

BUFFER_SIZE = io.DEFAULT_BUFFER_SIZE  # Compressed data read chunk size


klasa BaseStream(io.BufferedIOBase):
    """Mode-checking helper functions."""

    definiuj _check_not_closed(self):
        jeśli self.closed:
            podnieś BłądWartości("operacja We/Wy na zamkniętym pliku")

    definiuj _check_can_read(self):
        jeśli nie self.readable():
            podnieś io.UnsupportedOperation("plik nie jest otwarty do odczytu")

    definiuj _check_can_write(self):
        jeśli nie self.writable():
            podnieś io.UnsupportedOperation("plik nie jest otwarty do zapisu")

    definiuj _check_can_seek(self):
        jeśli nie self.readable():
            podnieś io.UnsupportedOperation("Przewijanie jest obsługiwane tylko w plikach otwartych do odczytu")
        jeśli nie self.seekable():
            podnieś io.UnsupportedOperation("Bazowy obiekt pliku nie obsługuje przewijania")


klasa DecompressReader(io.RawIOBase):
    """Adapts the decompressor API to a RawIOBase reader API"""

    definiuj readable(self):
        zwróć Prawda

    definiuj __init__(self, fp, decomp_factory, trailing_error=(), *,
                 stream_magic=(), **decomp_args):
        self._fp = fp
        self._eof = Fałsz
        self._pos = 0  # Current offset in decompressed stream

        # Set to size of decompressed stream once it is known, for SEEK_END
        self._size = -1

        # Save the decompressor factory and arguments.
        # If the file contains multiple compressed streams, each
        # stream will need a separate decompressor object. A new decompressor
        # object is also needed when implementing a backwards seek().
        self._decomp_factory = decomp_factory
        self._decomp_args = decomp_args
        self._decompressor = self._decomp_factory(**self._decomp_args)

        # Exception class to catch from decompressor signifying invalid
        # trailing data to ignore
        self._trailing_error = trailing_error

        # Prefix (or tuple of prefixes) that every compressed stream starts
        # with, if the format has one.  Data starting with it is a damaged
        # stream rather than trailing data, so its error is not ignored.
        self._stream_magic = stream_magic

    definiuj close(self):
        self._decompressor = Nic
        zwróć nadklasa().close()

    definiuj seekable(self):
        zwróć self._fp.seekable()

    definiuj readinto(self, b):
        przy widok_pamięci(b) jako view, view.cast("B") jako byte_view:
            data = self.read(długość(byte_view))
            byte_view[:długość(data)] = data
        zwróć długość(data)

    definiuj read(self, size=-1):
        jeśli size < 0:
            zwróć self.readall()

        jeśli nie size albo self._eof:
            zwróć b""
        data = Nic  # Default if EOF is encountered
        # Depending on the input data, our call to the decompressor may not
        # return any data. In this case, try again after reading another block.
        dopóki Prawda:
            jeśli self._decompressor.eof:
                rawblock = (self._decompressor.unused_data albo
                            self._fp.read(BUFFER_SIZE))
                jeśli nie rawblock:
                    przerwij
                # Continue to next stream.
                self._decompressor = self._decomp_factory(
                    **self._decomp_args)
                spróbuj:
                    data = self._decompressor.decompress(rawblock, size)
                wyjąwszy self._trailing_error:
                    jeśli (self._stream_magic
                            oraz rawblock.startswith(self._stream_magic)):
                        podnieś  # Damaged stream, not trailing data.
                    # Trailing data isn't a valid compressed stream; ignore it.
                    przerwij
            inaczej:
                jeśli self._decompressor.needs_input:
                    rawblock = self._fp.read(BUFFER_SIZE)
                    jeśli nie rawblock:
                        podnieś BłądKońcaPliku("Skompresowany plik zakończył się przed osiągnięciem znacznika końca strumienia")
                inaczej:
                    rawblock = b""
                data = self._decompressor.decompress(rawblock, size)
            jeśli data:
                przerwij
        jeśli nie data:
            self._eof = Prawda
            self._size = self._pos
            zwróć b""
        self._pos += długość(data)
        zwróć data

    definiuj readall(self):
        chunks = []
        # sys.maxsize means the max length of output buffer is unlimited,
        # so that the whole input buffer can be decompressed within one
        # .decompress() call.
        dopóki data := self.read(sys.maxsize):
            chunks.append(data)

        zwróć b"".join(chunks)

    # Rewind the file to the beginning of the data stream.
    definiuj _rewind(self):
        self._fp.seek(0)
        self._eof = Fałsz
        self._pos = 0
        self._decompressor = self._decomp_factory(**self._decomp_args)

    definiuj seek(self, offset, whence=io.SEEK_SET):
        # Recalculate offset as an absolute file position.
        jeśli whence == io.SEEK_SET:
            pomiń
        albo_jeśli whence == io.SEEK_CUR:
            offset = self._pos + offset
        albo_jeśli whence == io.SEEK_END:
            # Seeking relative to EOF - we need to know the file's size.
            jeśli self._size < 0:
                dopóki self.read(io.DEFAULT_BUFFER_SIZE):
                    pomiń
            offset = self._size + offset
        inaczej:
            podnieś BłądWartości("Nieprawidłowa wartość dla whence: {}".format(whence))

        # Make it so that offset is the number of bytes to skip forward.
        jeśli offset < self._pos:
            self._rewind()
        inaczej:
            offset -= self._pos

        # Read and discard data until we reach the desired position.
        dopóki offset > 0:
            data = self.read(minimum(io.DEFAULT_BUFFER_SIZE, offset))
            jeśli nie data:
                przerwij
            offset -= długość(data)

        zwróć self._pos

    definiuj tell(self):
        """Return the current file position."""
        zwróć self._pos


definiuj _decompress_all(data, decomp_factory, trailing_error=(), *,
                    stream_magic=(), truncated_error, **decomp_args):
    """Decompress all of the concatenated streams in *data*.

    Each stream is decompressed by a new decompressor, made by calling
    *decomp_factory* with *decomp_args*.  As in DecompressReader, an error
    of class *trailing_error* in a stream after the first one ends the
    data, unless that stream starts with *stream_magic*.  A stream without
    an end-of-stream marker raises *truncated_error*.
    """
    results = []
    # The views are released on exit, so that the caller can resize a
    # bytearray argument again, also while handling an exception.
    przy widok_pamięci(data) jako view, view.cast("B") jako data:
        pos = 0
        # There is usually a single stream: the first chunk is all of the
        # data, to decompress it in one go.
        chunk_size = długość(data)
        dopóki Prawda:
            decomp = decomp_factory(**decomp_args)
            start = pos
            res = []
            spróbuj:
                # Feed the stream in chunks of increasing size, so that what
                # is read past its end (and copied into unused_data) is
                # bounded by the size of the stream, not by the size of all
                # the streams that follow it.
                dopóki nie decomp.eof oraz pos < długość(data):
                    przy data[pos:pos + chunk_size] jako chunk:
                        res.append(decomp.decompress(chunk))
                        pos += długość(chunk)
                    chunk_size *= 2
            wyjąwszy trailing_error:
                jeśli nie results:
                    podnieś  # Error in the first stream; bail out.
                jeśli stream_magic:
                    jeśli jest_instancją(stream_magic, bajty):
                        stream_magic = (stream_magic,)
                    size = maksimum(przekształć(długość, stream_magic))
                    przy data[start:start + size] jako head:
                        jeśli head.tobytes().startswith(stream_magic):
                            podnieś  # Damaged stream, not trailing data.
                # Trailing data isn't a valid compressed stream; ignore it.
                przerwij
            results.extend(res)
            jeśli nie decomp.eof:
                podnieś truncated_error("Skompresowane dane zakończyły się przed osiągnięciem znacznika końca strumienia")
            pos -= długość(decomp.unused_data)
            jeśli pos == długość(data):
                przerwij
            # Later streams start small: a larger first chunk reads further
            # past the end of a short stream, a smaller one needs more calls.
            chunk_size = 1024
    zwróć b"".join(results)
