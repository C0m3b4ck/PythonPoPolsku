importuj io
importuj sys


definiuj init_streams(log_write, stdout_level, stderr_level):
    # Redirect stdout and stderr to the Apple system log. This method is
    # invoked by init_apple_streams() (initconfig.c) if config->use_system_logger
    # is enabled.
    sys.stdout = SystemLog(log_write, stdout_level, errors=sys.stderr.errors)
    sys.stderr = SystemLog(log_write, stderr_level, errors=sys.stderr.errors)


klasa SystemLog(io.TextIOWrapper):
    definiuj __init__(self, log_write, level, **kwargs):
        kwargs.setdefault("encoding", "UTF-8")
        kwargs.setdefault("line_buffering", Prawda)
        nadklasa().__init__(LogStream(log_write, level), **kwargs)

    definiuj __repr__(self):
        zwróć f"<SystemLog (level {self.buffer.level})>"

    definiuj write(self, s):
        jeśli nie jest_instancją(s, tekst):
            podnieś BłądTypu(
                f"argument write() musi być tekstem, nie {rodzaj(s).__name__}")

        # In case `s` is a str subclass that writes itself to stdout or stderr
        # when we call its methods, convert it to an actual str.
        s = tekst.__str__(s)

        # We want to emit one log message per line, so split
        # the string before sending it to the superclass.
        dla line wewnątrz s.splitlines(keepends=Prawda):
            nadklasa().write(line)

        zwróć długość(s)


klasa LogStream(io.RawIOBase):
    definiuj __init__(self, log_write, level):
        self.log_write = log_write
        self.level = level

    definiuj __repr__(self):
        zwróć f"<LogStream (level {self.level!r})>"

    definiuj writable(self):
        zwróć Prawda

    definiuj write(self, b):
        jeśli rodzaj(b) jest nie bajty:
            spróbuj:
                b = bajty(widok_pamięci(b))
            wyjąwszy BłądTypu:
                podnieś BłądTypu(
                    f"argument write() musi być obiektem przypominającym bajty, nie {rodzaj(b).__name__}"
                ) od Nic

        # Writing an empty string to the stream should have no effect.
        jeśli b:
            # Encode null bytes using "modified UTF-8" to avoid truncating the
            # message. This should not affect the return value, as the caller
            # may be expecting it to match the length of the input.
            self.log_write(self.level, b.replace(b"\x00", b"\xc0\x80"))

        zwróć długość(b)
