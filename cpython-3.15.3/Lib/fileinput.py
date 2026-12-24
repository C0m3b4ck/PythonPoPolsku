"""Helper class to quickly write a loop over all standard input files.

Typical use is:

    import fileinput
    for line in fileinput.input(encoding="utf-8"):
        process(line)

This iterates over the lines of all files listed in sys.argv[1:],
defaulting to sys.stdin if the list is empty.  If a filename is '-' it
is also replaced by sys.stdin and the optional arguments mode and
openhook are ignored.  To specify an alternative list of filenames,
pass it as the argument to input().  A single file name is also allowed.

Functions filename(), lineno() return the filename and cumulative line
number of the line that has just been read; filelineno() returns its
line number in the current file; isfirstline() returns true iff the
line just read is the first line of its file; isstdin() returns true
iff the line was read from sys.stdin.  Function nextfile() closes the
current file so that the next iteration will read the first line from
the next file (if any); lines not read from the file will not count
towards the cumulative line count; the filename is not changed until
after the first line of the next file has been read.  Function close()
closes the sequence.

Before any lines have been read, filename() returns None and both line
numbers are zero; nextfile() has no effect.  After all lines have been
read, filename() and the line number functions return the values
pertaining to the last line read; nextfile() has no effect.

All files are opened in text mode by default, you can override this by
setting the mode parameter to input() or FileInput.__init__().
If an I/O error occurs during opening or reading a file, the OSError
exception is raised.

If sys.stdin is used more than once, the second and further use will
return no lines, except perhaps for interactive use, or if it has been
explicitly reset (e.g. using sys.stdin.seek(0)).

Empty files are opened and immediately closed; the only time their
presence in the list of filenames is noticeable at all is when the
last file opened is empty.

It is possible that the last line of a file doesn't end in a newline
character; otherwise lines are returned including the trailing
newline.

Class FileInput is the implementation; its methods filename(),
lineno(), fileline(), isfirstline(), isstdin(), nextfile() and close()
correspond to the functions in the module.  In addition it has a
readline() method which returns the next input line, and a
__getitem__() method which implements the sequence behavior.  The
sequence must be accessed in strictly sequential order; sequence
access and readline() cannot be mixed.

Optional in-place filtering: if the keyword argument inplace=True is
passed to input() or to the FileInput constructor, the file is moved
to a backup file and standard output is directed to the input file.
This makes it possible to write a filter that rewrites its input file
in place.  If the keyword argument backup=".<some extension>" is also
given, it specifies the extension for the backup file, and the backup
file remains around; by default, the extension is ".bak" and it is
deleted when the output file is closed.  In-place filtering is
disabled when standard input is read.  XXX The current implementation
does not work for MS-DOS 8+3 filesystems.
"""

importuj io
importuj sys, os
od types importuj GenericAlias

__all__ = ["input", "close", "nextfile", "filename", "lineno", "filelineno",
           "fileno", "isfirstline", "isstdin", "FileInput", "hook_compressed",
           "hook_encoded"]

_state = Nic

definiuj input(files=Nic, inplace=Fałsz, backup="", *, mode="r", openhook=Nic,
          encoding=Nic, errors=Nic):
    """Return an instance of the FileInput class, which can be iterated.

    The parameters are passed to the constructor of the FileInput class.
    The returned instance, in addition to being an iterator,
    keeps global state for the functions of this module,.
    """
    globalnie _state
    jeśli _state oraz _state._file:
        podnieś BłądWykonania("input() jest już aktywny")
    _state = FileInput(files, inplace, backup, mode=mode, openhook=openhook,
                       encoding=encoding, errors=errors)
    zwróć _state

definiuj close():
    """Close the sequence."""
    globalnie _state
    state = _state
    _state = Nic
    jeśli state:
        state.close()

definiuj nextfile():
    """
    Close the current file so that the next iteration will read the first
    line from the next file (if any); lines not read from the file will
    not count towards the cumulative line count. The filename is not
    changed until after the first line of the next file has been read.
    Before the first line has been read, this function has no effect;
    it cannot be used to skip the first file. After the last line of the
    last file has been read, this function has no effect.
    """
    jeśli nie _state:
        podnieś BłądWykonania("brak aktywnego input()")
    zwróć _state.nextfile()

definiuj filename():
    """
    Return the name of the file currently being read.
    Before the first line has been read, returns None.
    """
    jeśli nie _state:
        podnieś BłądWykonania("brak aktywnego input()")
    zwróć _state.filename()

definiuj lineno():
    """
    Return the cumulative line number of the line that has just been read.
    Before the first line has been read, returns 0. After the last line
    of the last file has been read, returns the line number of that line.
    """
    jeśli nie _state:
        podnieś BłądWykonania("brak aktywnego input()")
    zwróć _state.lineno()

definiuj filelineno():
    """
    Return the line number in the current file. Before the first line
    has been read, returns 0. After the last line of the last file has
    been read, returns the line number of that line within the file.
    """
    jeśli nie _state:
        podnieś BłądWykonania("brak aktywnego input()")
    zwróć _state.filelineno()

definiuj fileno():
    """
    Return the file number of the current file. When no file is currently
    opened, returns -1.
    """
    jeśli nie _state:
        podnieś BłądWykonania("brak aktywnego input()")
    zwróć _state.fileno()

definiuj isfirstline():
    """
    Returns true the line just read is the first line of its file,
    otherwise returns false.
    """
    jeśli nie _state:
        podnieś BłądWykonania("brak aktywnego input()")
    zwróć _state.isfirstline()

definiuj isstdin():
    """
    Returns true if the last line was read from sys.stdin,
    otherwise returns false.
    """
    jeśli nie _state:
        podnieś BłądWykonania("brak aktywnego input()")
    zwróć _state.isstdin()

klasa FileInput:
    """FileInput([files[, inplace[, backup]]], *, mode=None, openhook=None)

    Class FileInput is the implementation of the module; its methods
    filename(), lineno(), fileline(), isfirstline(), isstdin(), fileno(),
    nextfile() and close() correspond to the functions of the same name
    in the module.
    In addition it has a readline() method which returns the next
    input line, and a __getitem__() method which implements the
    sequence behavior. The sequence must be accessed in strictly
    sequential order; random access and readline() cannot be mixed.
    """

    definiuj __init__(self, files=Nic, inplace=Fałsz, backup="", *,
                 mode="r", openhook=Nic, encoding=Nic, errors=Nic):
        jeśli jest_instancją(files, tekst):
            files = (files,)
        albo_jeśli jest_instancją(files, os.PathLike):
            files = (os.fspath(files), )
        inaczej:
            jeśli files jest Nic:
                files = sys.argv[1:]
            jeśli nie files:
                files = ('-',)
            inaczej:
                files = krotka(files)
        self._files = files
        self._inplace = inplace
        self._backup = backup
        self._savestdout = Nic
        self._output = Nic
        self._filename = Nic
        self._startlineno = 0
        self._filelineno = 0
        self._file = Nic
        self._isstdin = Fałsz
        self._backupfilename = Nic
        self._encoding = encoding
        self._errors = errors

        # We can not use io.text_encoding() here because old openhook doesn't
        # take encoding parameter.
        jeśli (sys.flags.warn_default_encoding oraz
                "b" nie wewnątrz mode oraz encoding jest Nic oraz openhook jest Nic):
            importuj warnings
            warnings.warn("'encoding' argument not specified.",
                          OstrzeżenieKodowania, 2)

        # restrict mode argument to reading modes
        jeśli mode nie wewnątrz ('r', 'rb'):
            podnieś BłądWartości("Tryb otwierania FileInput musi być 'r' albo 'rb'")
        self._mode = mode
        self._write_mode = mode.replace('r', 'w')
        jeśli openhook:
            jeśli inplace:
                podnieś BłądWartości("FileInput nie może używać haka otwierania w trybie inplace")
            jeśli nie wywoływalny(openhook):
                podnieś BłądWartości("openhook FileInput musi być wywoływalny")
        self._openhook = openhook

    definiuj __del__(self):
        self.close()

    definiuj close(self):
        spróbuj:
            self.nextfile()
        w_końcu:
            self._files = ()

    definiuj __enter__(self):
        zwróć self

    definiuj __exit__(self, type, value, traceback):
        self.close()

    definiuj __iter__(self):
        zwróć self

    definiuj __next__(self):
        dopóki Prawda:
            line = self._readline()
            jeśli line:
                self._filelineno += 1
                zwróć line
            jeśli nie self._file:
                podnieś ZatrzymanieIteracji
            self.nextfile()
            # repeat with next file

    definiuj nextfile(self):
        savestdout = self._savestdout
        self._savestdout = Nic
        jeśli savestdout:
            sys.stdout = savestdout

        output = self._output
        self._output = Nic
        spróbuj:
            jeśli output:
                output.close()
        w_końcu:
            file = self._file
            self._file = Nic
            spróbuj:
                usuń self._readline  # restore FileInput._readline
            wyjąwszy BłądAtrybutu:
                pomiń
            spróbuj:
                jeśli file oraz nie self._isstdin:
                    file.close()
            w_końcu:
                backupfilename = self._backupfilename
                self._backupfilename = Nic
                jeśli backupfilename oraz nie self._backup:
                    spróbuj: os.unlink(backupfilename)
                    wyjąwszy BłądSystemuOperacyjnego: pomiń

                self._isstdin = Fałsz

    definiuj readline(self):
        dopóki Prawda:
            line = self._readline()
            jeśli line:
                self._filelineno += 1
                zwróć line
            jeśli nie self._file:
                zwróć line
            self.nextfile()
            # repeat with next file

    definiuj _readline(self):
        jeśli nie self._files:
            jeśli 'b' wewnątrz self._mode:
                zwróć b''
            inaczej:
                zwróć ''
        self._filename = self._files[0]
        self._files = self._files[1:]
        self._startlineno = self.lineno()
        self._filelineno = 0
        self._file = Nic
        self._isstdin = Fałsz
        self._backupfilename = 0

        # EncodingWarning is emitted in __init__() already
        jeśli "b" nie wewnątrz self._mode:
            encoding = self._encoding albo "locale"
        inaczej:
            encoding = Nic

        jeśli self._filename == '-':
            self._filename = '<stdin>'
            jeśli 'b' wewnątrz self._mode:
                self._file = pobierz_atrybut(sys.stdin, 'buffer', sys.stdin)
            inaczej:
                self._file = sys.stdin
            self._isstdin = Prawda
        inaczej:
            jeśli self._inplace:
                self._backupfilename = (
                    os.fspath(self._filename) + (self._backup albo ".bak"))
                spróbuj:
                    os.unlink(self._backupfilename)
                wyjąwszy BłądSystemuOperacyjnego:
                    pomiń
                # The next few lines may raise OSError
                os.rename(self._filename, self._backupfilename)
                self._file = otwórz(self._backupfilename, self._mode,
                                  encoding=encoding, errors=self._errors)
                spróbuj:
                    perm = os.fstat(self._file.fileno()).st_mode
                wyjąwszy BłądSystemuOperacyjnego:
                    self._output = otwórz(self._filename, self._write_mode,
                                        encoding=encoding, errors=self._errors)
                inaczej:
                    mode = os.O_CREAT | os.O_WRONLY | os.O_TRUNC
                    jeśli ma_atrybut(os, 'O_BINARY'):
                        mode |= os.O_BINARY

                    fd = os.open(self._filename, mode, perm)
                    self._output = os.fdopen(fd, self._write_mode,
                                             encoding=encoding, errors=self._errors)
                    spróbuj:
                        os.chmod(self._filename, perm)
                    wyjąwszy BłądSystemuOperacyjnego:
                        pomiń
                self._savestdout = sys.stdout
                sys.stdout = self._output
            inaczej:
                # This may raise OSError
                jeśli self._openhook:
                    # Custom hooks made previous to Python 3.10 didn't have
                    # encoding argument
                    jeśli self._encoding jest Nic:
                        self._file = self._openhook(self._filename, self._mode)
                    inaczej:
                        self._file = self._openhook(
                            self._filename, self._mode, encoding=self._encoding, errors=self._errors)
                inaczej:
                    self._file = otwórz(self._filename, self._mode, encoding=encoding, errors=self._errors)
        self._readline = self._file.readline  # hide FileInput._readline
        zwróć self._readline()

    definiuj filename(self):
        zwróć self._filename

    definiuj lineno(self):
        zwróć self._startlineno + self._filelineno

    definiuj filelineno(self):
        zwróć self._filelineno

    definiuj fileno(self):
        jeśli self._file:
            spróbuj:
                zwróć self._file.fileno()
            wyjąwszy BłądWartości:
                zwróć -1
        inaczej:
            zwróć -1

    definiuj isfirstline(self):
        zwróć self._filelineno == 1

    definiuj isstdin(self):
        zwróć self._isstdin

    __class_getitem__ = metoda_klasowa(GenericAlias)


definiuj hook_compressed(filename, mode, *, encoding=Nic, errors=Nic):
    jeśli encoding jest Nic oraz "b" nie wewnątrz mode:  # EncodingWarning is emitted in FileInput() already.
        encoding = "locale"
    ext = os.path.splitext(filename)[1]
    jeśli ext == '.gz':
        importuj gzip
        stream = gzip.open(filename, mode)
    albo_jeśli ext == '.bz2':
        importuj bz2
        stream = bz2.BZ2File(filename, mode)
    inaczej:
        zwróć otwórz(filename, mode, encoding=encoding, errors=errors)

    # gzip and bz2 are binary mode by default.
    jeśli "b" nie wewnątrz mode:
        stream = io.TextIOWrapper(stream, encoding=encoding, errors=errors)
    zwróć stream


definiuj hook_encoded(encoding, errors=Nic):
    definiuj openhook(filename, mode):
        zwróć otwórz(filename, mode, encoding=encoding, errors=errors)
    zwróć openhook


definiuj _test():
    importuj getopt
    inplace = Fałsz
    backup = Fałsz
    opts, args = getopt.getopt(sys.argv[1:], "ib:")
    dla o, a wewnątrz opts:
        jeśli o == '-i': inplace = Prawda
        jeśli o == '-b': backup = a
    dla line wewnątrz input(args, inplace=inplace, backup=backup):
        jeśli line[-1:] == '\n': line = line[:-1]
        jeśli line[-1:] == '\r': line = line[:-1]
        wyświetl("%d: %s[%d]%s %s" % (lineno(), filename(), filelineno(),
                                   isfirstline() oraz "*" albo "", line))
    wyświetl("%d: %s[%d]" % (lineno(), filename(), filelineno()))

jeśli __name__ == '__main__':
    _test()
