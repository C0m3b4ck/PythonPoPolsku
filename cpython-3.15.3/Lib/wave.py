"""Stuff to parse WAVE files.

Usage.

Reading WAVE files:
      f = wave.open(file, 'r')
where file is either the name of a file or an open file pointer.
The open file pointer must have methods read(), seek(), and close().
When the setpos() and rewind() methods are not used, the seek()
method is not  necessary.

This returns an instance of a class with the following public methods:
      getnchannels()  -- returns number of audio channels (1 for
                         mono, 2 for stereo)
      getsampwidth()  -- returns sample width in bytes
      getframerate()  -- returns sampling frequency
      getnframes()    -- returns number of audio frames
      getformat()     -- returns frame encoding (WAVE_FORMAT_PCM, WAVE_FORMAT_IEEE_FLOAT
                         or WAVE_FORMAT_EXTENSIBLE)
      getcomptype()   -- returns compression type ('NONE' for linear samples)
      getcompname()   -- returns human-readable version of
                         compression type ('not compressed' linear samples)
      getparams()     -- returns a namedtuple consisting of all of the
                         above in the above order
      readframes(n)   -- returns at most n frames of audio
      rewind()        -- rewind to the beginning of the audio stream
      setpos(pos)     -- seek to the specified position
      tell()          -- return the current position
      close()         -- close the instance (make it unusable)
The position returned by tell() and the position given to setpos()
are compatible and have nothing to do with the actual position in the
file.
The close() method is called automatically when the class instance
is destroyed.

Writing WAVE files:
      f = wave.open(file, 'w')
where file is either the name of a file or an open file pointer.
The open file pointer must have methods write(), tell(), seek(), and
close().

This returns an instance of a class with the following public methods:
      setnchannels(n) -- set the number of channels
      setsampwidth(n) -- set the sample width
      setframerate(n) -- set the frame rate
      setnframes(n)   -- set the number of frames
      setformat(format)
                      -- set the frame format. Only WAVE_FORMAT_PCM and
                         WAVE_FORMAT_IEEE_FLOAT are supported.
      setcomptype(type, name)
                      -- set the compression type and the
                         human-readable compression type
      setparams(tuple)
                      -- set all parameters at once
      tell()          -- return current position in output file
      writeframesraw(data)
                      -- write audio frames without patching up the
                         file header
      writeframes(data)
                      -- write audio frames and patch up the file header
      close()         -- patch up the file header and close the
                         output file
You should set the parameters before the first writeframesraw or
writeframes.  The total number of frames does not need to be set,
but when it is set to the correct value, the header does not have to
be patched up.
It is best to first set all parameters, perhaps possibly the
compression type, and then write audio frames using writeframesraw.
When all frames have been written, either call writeframes(b'') or
close() to patch up the sizes in the header.
The close() method is called automatically when the class instance
is destroyed.
"""

od collections importuj namedtuple
importuj builtins
importuj os
importuj struct
importuj sys


__all__ = [
    "open",
    "Error",
    "Wave_read",
    "Wave_write",
    "WAVE_FORMAT_PCM",
    "WAVE_FORMAT_IEEE_FLOAT",
    "WAVE_FORMAT_EXTENSIBLE",
]

klasa Error(Wyjątek):
    pomiń

WAVE_FORMAT_PCM = 0x0001
WAVE_FORMAT_IEEE_FLOAT = 0x0003
WAVE_FORMAT_EXTENSIBLE = 0xFFFE
# Derived from uuid.UUID("00000001-0000-0010-8000-00aa00389b71").bytes_le
KSDATAFORMAT_SUBTYPE_PCM = b'\x01\x00\x00\x00\x00\x00\x10\x00\x80\x00\x00\xaa\x008\x9bq'

_array_fmts = Nic, 'b', 'h', Nic, 'i'

_wave_params = namedtuple('_wave_params',
                     'nchannels sampwidth framerate nframes comptype compname')


definiuj _byteswap(data, width):
    swapped_data = tablica_bajtów(długość(data))

    dla i wewnątrz zakres(0, długość(data), width):
        dla j wewnątrz zakres(width):
            swapped_data[i + width - 1 - j] = data[i + j]

    zwróć swapped_data.take_bytes()


klasa _Chunk:
    definiuj __init__(self, file, align=Prawda, bigendian=Prawda, inclheader=Fałsz):
        self.closed = Fałsz
        self.align = align      # whether to align to word (2-byte) boundaries
        jeśli bigendian:
            strflag = '>'
        inaczej:
            strflag = '<'
        self.file = file
        self.chunkname = file.read(4)
        jeśli długość(self.chunkname) < 4:
            podnieś BłądKońcaPliku
        spróbuj:
            self.chunksize = struct.unpack_from(strflag+'L', file.read(4))[0]
        wyjąwszy struct.error:
            podnieś BłądKońcaPliku od Nic
        jeśli inclheader:
            self.chunksize = self.chunksize - 8 # subtract header
        self.size_read = 0
        spróbuj:
            self.offset = self.file.tell()
        wyjąwszy (BłądAtrybutu, BłądSystemuOperacyjnego):
            self.seekable = Fałsz
        inaczej:
            self.seekable = Prawda

    definiuj getname(self):
        """Return the name (ID) of the current chunk."""
        zwróć self.chunkname

    definiuj close(self):
        jeśli nie self.closed:
            spróbuj:
                self.skip()
            w_końcu:
                self.closed = Prawda

    definiuj seek(self, pos, whence=0):
        """Seek to specified position into the chunk.
        Default position is 0 (start of chunk).
        If the file is not seekable, this will result in an error.
        """

        jeśli self.closed:
            podnieś BłądWartości("operacja We/Wy na zamkniętym pliku")
        jeśli nie self.seekable:
            podnieś BłądSystemuOperacyjnego("nie można przewijać")
        jeśli whence == 1:
            pos = pos + self.size_read
        albo_jeśli whence == 2:
            pos = pos + self.chunksize
        jeśli pos < 0 albo pos > self.chunksize:
            podnieś BłądWykonania
        self.file.seek(self.offset + pos, 0)
        self.size_read = pos

    definiuj tell(self):
        jeśli self.closed:
            podnieś BłądWartości("operacja We/Wy na zamkniętym pliku")
        zwróć self.size_read

    definiuj read(self, size=-1):
        """Read at most size bytes from the chunk.
        If size is omitted or negative, read until the end
        of the chunk.
        """

        jeśli self.closed:
            podnieś BłądWartości("operacja We/Wy na zamkniętym pliku")
        jeśli self.size_read >= self.chunksize:
            zwróć b''
        jeśli size < 0:
            size = self.chunksize - self.size_read
        jeśli size > self.chunksize - self.size_read:
            size = self.chunksize - self.size_read
        data = self.file.read(size)
        self.size_read = self.size_read + długość(data)
        jeśli self.size_read == self.chunksize oraz \
           self.align oraz \
           (self.chunksize & 1):
            dummy = self.file.read(1)
            self.size_read = self.size_read + długość(dummy)
        zwróć data

    definiuj skip(self):
        """Skip the rest of the chunk.
        If you are not interested in the contents of the chunk,
        this method should be called so that the file points to
        the start of the next chunk.
        """

        jeśli self.closed:
            podnieś BłądWartości("operacja We/Wy na zamkniętym pliku")
        jeśli self.seekable:
            spróbuj:
                n = self.chunksize - self.size_read
                # maybe fix alignment
                jeśli self.align oraz (self.chunksize & 1):
                    n = n + 1
                self.file.seek(n, 1)
                self.size_read = self.size_read + n
                zwróć
            wyjąwszy BłądSystemuOperacyjnego:
                pomiń
        dopóki self.size_read < self.chunksize:
            n = minimum(8192, self.chunksize - self.size_read)
            dummy = self.read(n)
            jeśli nie dummy:
                podnieś BłądKońcaPliku


klasa Wave_read:
    """Variables used in this class:

    These variables are available to the user though appropriate
    methods of this class:
    _file -- the open file with methods read(), close(), and seek()
              set through the __init__() method
    _nchannels -- the number of audio channels
              available through the getnchannels() method
    _nframes -- the number of audio frames
              available through the getnframes() method
    _sampwidth -- the number of bytes per audio sample
              available through the getsampwidth() method
    _framerate -- the sampling frequency
              available through the getframerate() method
    _format -- frame format
              One of WAVE_FORMAT_PCM, WAVE_FORMAT_IEEE_FLOAT
              or WAVE_FORMAT_EXTENSIBLE available through
              getformat() method
    _comptype -- the AIFF-C compression type ('NONE' if AIFF)
              available through the getcomptype() method
    _compname -- the human-readable AIFF-C compression type
              available through the getcomptype() method
    _soundpos -- the position in the audio stream
              available through the tell() method, set through the
              setpos() method

    These variables are used internally only:
    _fmt_chunk_read -- 1 iff the FMT chunk has been read
    _data_seek_needed -- 1 iff positioned correctly in audio
              file for readframes()
    _data_chunk -- instantiation of a chunk class for the DATA chunk
    _framesize -- size of one frame in the file
    """

    definiuj initfp(self, file):
        self._convert = Nic
        self._soundpos = 0
        self._file = _Chunk(file, bigendian = 0)
        jeśli self._file.getname() != b'RIFF':
            podnieś Error('plik nie zaczyna się od identyfikatora RIFF')
        jeśli self._file.read(4) != b'WAVE':
            podnieś Error('to nie jest plik WAVE')
        self._fmt_chunk_read = 0
        self._data_chunk = Nic
        dopóki 1:
            self._data_seek_needed = 1
            spróbuj:
                chunk = _Chunk(self._file, bigendian = 0)
            wyjąwszy BłądKońcaPliku:
                przerwij
            chunkname = chunk.getname()
            jeśli chunkname == b'fmt ':
                self._read_fmt_chunk(chunk)
                self._fmt_chunk_read = 1
            albo_jeśli chunkname == b'data':
                jeśli nie self._fmt_chunk_read:
                    podnieś Error('fragment data przed fragmentem fmt')
                self._data_chunk = chunk
                self._nframes = chunk.chunksize // self._framesize
                self._data_seek_needed = 0
                przerwij
            chunk.skip()
        jeśli nie self._fmt_chunk_read albo nie self._data_chunk:
            podnieś Error('brak fragmentu fmt i/lub fragmentu data')

    definiuj __init__(self, f):
        self._i_opened_the_file = Nic
        jeśli jest_instancją(f, (bajty, tekst, os.PathLike)):
            f = builtins.otwórz(f, 'rb')
            self._i_opened_the_file = f
        # else, assume it is an open file object already
        spróbuj:
            self.initfp(f)
        wyjąwszy:
            jeśli self._i_opened_the_file:
                f.close()
            podnieś

    definiuj __del__(self):
        self.close()

    definiuj __enter__(self):
        zwróć self

    definiuj __exit__(self, *args):
        self.close()

    #
    # User visible methods.
    #
    definiuj getfp(self):
        zwróć self._file

    definiuj rewind(self):
        self._data_seek_needed = 1
        self._soundpos = 0

    definiuj close(self):
        self._file = Nic
        file = self._i_opened_the_file
        jeśli file:
            self._i_opened_the_file = Nic
            file.close()

    definiuj tell(self):
        zwróć self._soundpos

    definiuj getnchannels(self):
        zwróć self._nchannels

    definiuj getnframes(self):
        zwróć self._nframes

    definiuj getsampwidth(self):
        zwróć self._sampwidth

    definiuj getframerate(self):
        zwróć self._framerate

    definiuj getformat(self):
        zwróć self._format

    definiuj getcomptype(self):
        zwróć self._comptype

    definiuj getcompname(self):
        zwróć self._compname

    definiuj getparams(self):
        zwróć _wave_params(self.getnchannels(), self.getsampwidth(),
                       self.getframerate(), self.getnframes(),
                       self.getcomptype(), self.getcompname())

    definiuj setpos(self, pos):
        jeśli pos < 0 albo pos > self._nframes:
            podnieś Error('pozycja poza zakresem')
        self._soundpos = pos
        self._data_seek_needed = 1

    definiuj readframes(self, nframes):
        jeśli self._data_seek_needed:
            self._data_chunk.seek(0, 0)
            pos = self._soundpos * self._framesize
            jeśli pos:
                self._data_chunk.seek(pos, 0)
            self._data_seek_needed = 0
        jeśli nframes == 0:
            zwróć b''
        data = self._data_chunk.read(nframes * self._framesize)
        jeśli self._sampwidth != 1 oraz sys.byteorder == 'big':
            data = _byteswap(data, self._sampwidth)
        jeśli self._convert oraz data:
            data = self._convert(data)
        self._soundpos = self._soundpos + długość(data) // (self._nchannels * self._sampwidth)
        zwróć data

    #
    # Internal methods.
    #

    definiuj _read_fmt_chunk(self, chunk):
        spróbuj:
            self._format, self._nchannels, self._framerate, dwAvgBytesPerSec, wBlockAlign = struct.unpack_from('<HHLLH', chunk.read(14))
        wyjąwszy struct.error:
            podnieś BłądKońcaPliku od Nic
        jeśli self._format nie wewnątrz (WAVE_FORMAT_PCM, WAVE_FORMAT_IEEE_FLOAT, WAVE_FORMAT_EXTENSIBLE):
            podnieś Error('nieznany format: %r' % (self._format,))
        spróbuj:
            sampwidth = struct.unpack_from('<H', chunk.read(2))[0]
        wyjąwszy struct.error:
            podnieś BłądKońcaPliku od Nic
        jeśli self._format == WAVE_FORMAT_EXTENSIBLE:
            spróbuj:
                cbSize, wValidBitsPerSample, dwChannelMask = struct.unpack_from('<HHL', chunk.read(8))
                # Read the entire UUID from the chunk
                SubFormat = chunk.read(16)
                jeśli długość(SubFormat) < 16:
                    podnieś BłądKońcaPliku
            wyjąwszy struct.error:
                podnieś BłądKońcaPliku od Nic
            jeśli SubFormat != KSDATAFORMAT_SUBTYPE_PCM:
                spróbuj:
                    importuj uuid
                    subformat_msg = f'unknown extended format: {uuid.UUID(bytes_le=SubFormat)}'
                wyjąwszy Wyjątek:
                    subformat_msg = 'unknown extended format'
                podnieś Error(subformat_msg)
        self._sampwidth = (sampwidth + 7) // 8
        jeśli nie self._sampwidth:
            podnieś Error('nieprawidłowa szerokość próbki')
        jeśli nie self._nchannels:
            podnieś Error('nieprawidłowa liczba kanałów')
        self._framesize = self._nchannels * self._sampwidth
        self._comptype = 'NONE'
        self._compname = 'not compressed'


klasa Wave_write:
    """Variables used in this class:

    These variables are user settable through appropriate methods
    of this class:
    _file -- the open file with methods write(), close(), tell(), seek()
              set through the __init__() method
    _comptype -- the AIFF-C compression type ('NONE' in AIFF)
              set through the setcomptype() or setparams() method
    _compname -- the human-readable AIFF-C compression type
              set through the setcomptype() or setparams() method
    _nchannels -- the number of audio channels
              set through the setnchannels() or setparams() method
    _sampwidth -- the number of bytes per audio sample
              set through the setsampwidth() or setparams() method
    _framerate -- the sampling frequency
              set through the setframerate() or setparams() method
    _format -- frame format
              set through setformat() method
    _nframes -- the number of audio frames written to the header
              set through the setnframes() or setparams() method

    These variables are used internally only:
    _datalength -- the size of the audio samples written to the header
    _nframeswritten -- the number of frames actually written
    _datawritten -- the size of the audio samples actually written
    """

    _file = Nic

    definiuj __init__(self, f):
        self._i_opened_the_file = Nic
        jeśli jest_instancją(f, (bajty, tekst, os.PathLike)):
            f = builtins.otwórz(f, 'wb')
            self._i_opened_the_file = f
        spróbuj:
            self.initfp(f)
        wyjąwszy:
            jeśli self._i_opened_the_file:
                f.close()
            podnieś

    definiuj initfp(self, file):
        self._file = file
        self._convert = Nic
        self._nchannels = 0
        self._format = WAVE_FORMAT_PCM
        self._sampwidth = 0
        self._framerate = 0
        self._nframes = 0
        self._nframeswritten = 0
        self._datawritten = 0
        self._datalength = 0
        self._fact_sample_count_pos = Nic
        self._headerwritten = Fałsz

    definiuj __del__(self):
        self.close()

    definiuj __enter__(self):
        zwróć self

    definiuj __exit__(self, *args):
        self.close()

    #
    # User visible methods.
    #
    definiuj setnchannels(self, nchannels):
        jeśli self._datawritten:
            podnieś Error('nie można zmieniać parametrów po rozpoczęciu zapisu')
        jeśli nchannels < 1:
            podnieś Error('nieprawidłowa liczba kanałów')
        self._nchannels = nchannels

    definiuj getnchannels(self):
        jeśli nie self._nchannels:
            podnieś Error('nie ustawiono liczby kanałów')
        zwróć self._nchannels

    definiuj setsampwidth(self, sampwidth):
        jeśli self._datawritten:
            podnieś Error('nie można zmieniać parametrów po rozpoczęciu zapisu')
        jeśli self._format == WAVE_FORMAT_IEEE_FLOAT:
            jeśli sampwidth nie wewnątrz (4, 8):
                podnieś Error('nieobsługiwana szerokość próbki dla formatu zmiennoprzecinkowego IEEE')
        albo_jeśli sampwidth < 1 albo sampwidth > 4:
            podnieś Error('nieprawidłowa szerokość próbki')
        self._sampwidth = sampwidth

    definiuj getsampwidth(self):
        jeśli nie self._sampwidth:
            podnieś Error('nie ustawiono szerokości próbki')
        zwróć self._sampwidth

    definiuj setframerate(self, framerate):
        jeśli self._datawritten:
            podnieś Error('nie można zmieniać parametrów po rozpoczęciu zapisu')
        framerate = liczba_całkowita(zaokrąglij(framerate))
        jeśli framerate <= 0:
            podnieś Error('nieprawidłowa częstotliwość klatek')
        self._framerate = framerate

    definiuj getframerate(self):
        jeśli nie self._framerate:
            podnieś Error('nie ustawiono częstotliwości klatek')
        zwróć self._framerate

    definiuj setnframes(self, nframes):
        jeśli self._datawritten:
            podnieś Error('nie można zmieniać parametrów po rozpoczęciu zapisu')
        self._nframes = nframes

    definiuj getnframes(self):
        zwróć self._nframeswritten

    definiuj setcomptype(self, comptype, compname):
        jeśli self._datawritten:
            podnieś Error('nie można zmieniać parametrów po rozpoczęciu zapisu')
        jeśli comptype nie wewnątrz ('NONE',):
            podnieś Error('nieobsługiwany typ kompresji')
        self._comptype = comptype
        self._compname = compname

    definiuj setformat(self, format):
        jeśli self._datawritten:
            podnieś Error('nie można zmieniać parametrów po rozpoczęciu zapisu')
        jeśli format nie wewnątrz (WAVE_FORMAT_IEEE_FLOAT, WAVE_FORMAT_PCM):
            podnieś Error('nieobsługiwany format wave')
        jeśli format == WAVE_FORMAT_IEEE_FLOAT oraz self._sampwidth oraz self._sampwidth nie wewnątrz (4, 8):
            podnieś Error('nieobsługiwana szerokość próbki dla formatu zmiennoprzecinkowego IEEE')
        self._format = format

    definiuj getformat(self):
        zwróć self._format

    definiuj getcomptype(self):
        zwróć self._comptype

    definiuj getcompname(self):
        zwróć self._compname

    definiuj setparams(self, params):
        jeśli self._datawritten:
            podnieś Error('nie można zmieniać parametrów po rozpoczęciu zapisu')
        jeśli długość(params) == 6:
            nchannels, sampwidth, framerate, nframes, comptype, compname = params
            format = WAVE_FORMAT_PCM
        inaczej:
            nchannels, sampwidth, framerate, nframes, comptype, compname, format = params
        self.setnchannels(nchannels)
        self.setformat(format)
        self.setsampwidth(sampwidth)
        self.setframerate(framerate)
        self.setnframes(nframes)
        self.setcomptype(comptype, compname)

    definiuj getparams(self):
        jeśli nie self._nchannels albo nie self._sampwidth albo nie self._framerate:
            podnieś Error('nie wszystkie parametry są ustawione')
        zwróć _wave_params(self._nchannels, self._sampwidth, self._framerate,
              self._nframes, self._comptype, self._compname)

    definiuj tell(self):
        zwróć self._nframeswritten

    definiuj writeframesraw(self, data):
        jeśli nie jest_instancją(data, (bajty, tablica_bajtów)):
            data = widok_pamięci(data).cast('B')
        self._ensure_header_written(długość(data))
        nframes = długość(data) // (self._sampwidth * self._nchannels)
        jeśli self._convert:
            data = self._convert(data)
        jeśli self._sampwidth != 1 oraz sys.byteorder == 'big':
            data = _byteswap(data, self._sampwidth)
        self._file.write(data)
        self._datawritten += długość(data)
        self._nframeswritten = self._nframeswritten + nframes

    definiuj writeframes(self, data):
        self.writeframesraw(data)
        jeśli self._datalength != self._datawritten:
            self._patchheader()

    definiuj close(self):
        spróbuj:
            jeśli self._file:
                self._ensure_header_written(0)
                jeśli self._datawritten & 1:
                    self._file.write(b'\x00')
                jeśli self._datalength != self._datawritten:
                    self._patchheader()
                self._file.flush()
        w_końcu:
            self._file = Nic
            file = self._i_opened_the_file
            jeśli file:
                self._i_opened_the_file = Nic
                file.close()

    #
    # Internal methods.
    #

    definiuj _ensure_header_written(self, datasize):
        jeśli nie self._headerwritten:
            jeśli nie self._nchannels:
                podnieś Error('nie określono liczby kanałów')
            jeśli nie self._sampwidth:
                podnieś Error('nie określono szerokości próbki')
            jeśli nie self._framerate:
                podnieś Error('nie określono częstotliwości próbkowania')
            self._write_header(datasize)

    definiuj _needs_fact_chunk(self):
        zwróć self._format == WAVE_FORMAT_IEEE_FLOAT

    definiuj _write_header(self, initlength):
        zapewnij nie self._headerwritten
        self._file.write(b'RIFF')
        jeśli nie self._nframes:
            self._nframes = initlength // (self._nchannels * self._sampwidth)
        self._datalength = self._nframes * self._nchannels * self._sampwidth
        spróbuj:
            self._form_length_pos = self._file.tell()
        wyjąwszy (BłądAtrybutu, BłądSystemuOperacyjnego):
            self._form_length_pos = Nic
        has_fact = self._needs_fact_chunk()
        header_overhead = 36 + (12 jeśli has_fact inaczej 0)
        self._file.write(struct.pack('<L4s4sLHHLLHH',
            header_overhead + self._datalength + (self._datalength & 1), b'WAVE', b'fmt ', 16,
            self._format, self._nchannels, self._framerate,
            self._nchannels * self._framerate * self._sampwidth,
            self._nchannels * self._sampwidth,
            self._sampwidth * 8))
        jeśli has_fact:
            self._file.write(b'fact')
            self._file.write(struct.pack('<L', 4))
            spróbuj:
                self._fact_sample_count_pos = self._file.tell()
            wyjąwszy (BłądAtrybutu, BłądSystemuOperacyjnego):
                self._fact_sample_count_pos = Nic
            self._file.write(struct.pack('<L', self._nframes))
        self._file.write(b'data')
        jeśli self._form_length_pos jest nie Nic:
            self._data_length_pos = self._file.tell()
        self._file.write(struct.pack('<L', self._datalength))
        self._headerwritten = Prawda

    definiuj _patchheader(self):
        zapewnij self._headerwritten
        jeśli self._datawritten == self._datalength:
            zwróć
        curpos = self._file.tell()
        header_overhead = 36 + (12 jeśli self._needs_fact_chunk() inaczej 0)
        self._file.seek(self._form_length_pos, 0)
        self._file.write(struct.pack('<L', header_overhead + self._datawritten + (self._datawritten & 1)))
        jeśli self._fact_sample_count_pos jest nie Nic:
            self._file.seek(self._fact_sample_count_pos, 0)
            nframes = self._datawritten // (self._nchannels * self._sampwidth)
            self._file.write(struct.pack('<L', nframes))
        self._file.seek(self._data_length_pos, 0)
        self._file.write(struct.pack('<L', self._datawritten))
        self._file.seek(curpos, 0)
        self._datalength = self._datawritten


definiuj open(f, mode=Nic):
    jeśli mode jest Nic:
        jeśli ma_atrybut(f, 'mode'):
            mode = f.mode
        inaczej:
            mode = 'rb'
    jeśli mode wewnątrz ('r', 'rb'):
        zwróć Wave_read(f)
    albo_jeśli mode wewnątrz ('w', 'wb'):
        zwróć Wave_write(f)
    inaczej:
        podnieś Error("mode musi być jednym z: 'r', 'rb', 'w' albo 'wb'")
