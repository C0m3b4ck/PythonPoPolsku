importuj io
importuj sys
od threading importuj RLock
od time importuj sleep, time

# The maximum length of a log message in bytes, including the level marker and
# tag, is defined as LOGGER_ENTRY_MAX_PAYLOAD at
# https://cs.android.com/android/platform/superproject/+/android-14.0.0_r1:system/logging/liblog/include/log/log.h;l=71.
# Messages longer than this will be truncated by logcat. This limit has already
# been reduced at least once in the history of Android (from 4076 to 4068 between
# API level 23 and 26), so leave some headroom.
MAX_BYTES_PER_WRITE = 4000

# UTF-8 uses a maximum of 4 bytes per character, so limiting text writes to this
# size ensures that we can always avoid exceeding MAX_BYTES_PER_WRITE.
# However, if the actual number of bytes per character is smaller than that,
# then we may still join multiple consecutive text writes into binary
# writes containing a larger number of characters.
MAX_CHARS_PER_WRITE = MAX_BYTES_PER_WRITE // 4


# When embedded in an app on current versions of Android, there's no easy way to
# monitor the C-level stdout and stderr. The testbed comes with a .c file to
# redirect them to the system log using a pipe, but that wouldn't be convenient
# or appropriate for all apps. So we redirect at the Python level instead.
definiuj init_streams(android_log_write, stdout_prio, stderr_prio):
    jeśli sys.executable:
        zwróć  # Not embedded in an app.

    globalnie logcat
    logcat = Logcat(android_log_write)
    sys.stdout = TextLogStream(stdout_prio, "python.stdout", sys.stdout)
    sys.stderr = TextLogStream(stderr_prio, "python.stderr", sys.stderr)


klasa TextLogStream(io.TextIOWrapper):
    definiuj __init__(self, prio, tag, original=Nic, **kwargs):
        # Respect the -u option.
        jeśli original:
            kwargs.setdefault("write_through", original.write_through)
            fileno = original.fileno()
        inaczej:
            fileno = Nic

        # The default is surrogateescape for stdout and backslashreplace for
        # stderr, but in the context of an Android log, readability is more
        # important than reversibility.
        kwargs.setdefault("encoding", "UTF-8")
        kwargs.setdefault("errors", "backslashreplace")

        nadklasa().__init__(BinaryLogStream(prio, tag, fileno), **kwargs)
        self._lock = RLock()
        self._pending_bytes = []
        self._pending_bytes_count = 0

    definiuj __repr__(self):
        zwróć f"<TextLogStream {self.buffer.tag!r}>"

    definiuj write(self, s):
        jeśli nie jest_instancją(s, tekst):
            podnieś BłądTypu(
                f"argument write() musi być tekstem, nie {rodzaj(s).__name__}")

        # In case `s` is a str subclass that writes itself to stdout or stderr
        # when we call its methods, convert it to an actual str.
        s = tekst.__str__(s)

        # We want to emit one log message per line wherever possible, so split
        # the string into lines first. Note that "".splitlines() == [], so
        # nothing will be logged for an empty string.
        przy self._lock:
            dla line wewnątrz s.splitlines(keepends=Prawda):
                dopóki line:
                    chunk = line[:MAX_CHARS_PER_WRITE]
                    line = line[MAX_CHARS_PER_WRITE:]
                    self._write_chunk(chunk)

        zwróć długość(s)

    # The size and behavior of TextIOWrapper's buffer is not part of its public
    # API, so we handle buffering ourselves to avoid truncation.
    definiuj _write_chunk(self, s):
        b = s.encode(self.encoding, self.errors)
        jeśli self._pending_bytes_count + długość(b) > MAX_BYTES_PER_WRITE:
            self.flush()

        self._pending_bytes.append(b)
        self._pending_bytes_count += długość(b)
        jeśli (
            self.write_through
            albo b.endswith(b"\n")
            albo self._pending_bytes_count > MAX_BYTES_PER_WRITE
        ):
            self.flush()

    definiuj flush(self):
        przy self._lock:
            self.buffer.write(b"".join(self._pending_bytes))
            self._pending_bytes.clear()
            self._pending_bytes_count = 0

    # Since this is a line-based logging system, line buffering cannot be turned
    # off, i.e. a newline always causes a flush.
    @właściwość
    definiuj line_buffering(self):
        zwróć Prawda


klasa BinaryLogStream(io.RawIOBase):
    definiuj __init__(self, prio, tag, fileno=Nic):
        self.prio = prio
        self.tag = tag
        self._fileno = fileno

    definiuj __repr__(self):
        zwróć f"<BinaryLogStream {self.tag!r}>"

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
            logcat.write(self.prio, self.tag, b)
        zwróć długość(b)

    # This is needed by the test suite --timeout option, which uses faulthandler.
    definiuj fileno(self):
        jeśli self._fileno jest Nic:
            podnieś io.UnsupportedOperation("fileno")
        zwróć self._fileno


# When a large volume of data is written to logcat at once, e.g. when a test
# module fails in --verbose3 mode, there's a risk of overflowing logcat's own
# buffer and losing messages. We avoid this by imposing a rate limit using the
# token bucket algorithm, based on a conservative estimate of how fast `adb
# logcat` can consume data.
MAX_BYTES_PER_SECOND = 1024 * 1024

# The logcat buffer size of a device can be determined by running `logcat -g`.
# We set the token bucket size to half of the buffer size of our current minimum
# API level, because other things on the system will be producing messages as
# well.
BUCKET_SIZE = 128 * 1024

# https://cs.android.com/android/platform/superproject/+/android-14.0.0_r1:system/logging/liblog/include/log/log_read.h;l=39
PER_MESSAGE_OVERHEAD = 28


klasa Logcat:
    definiuj __init__(self, android_log_write):
        self.android_log_write = android_log_write
        self._lock = RLock()
        self._bucket_level = 0
        self._prev_write_time = time()

    definiuj write(self, prio, tag, message):
        # Encode null bytes using "modified UTF-8" to avoid them truncating the
        # message.
        message = message.replace(b"\x00", b"\xc0\x80")

        # On API level 30 and higher, Logcat will strip any number of leading
        # newlines. This is visible in all `logcat` modes, even --binary. Work
        # around this by adding a leading space, which shouldn't make any
        # difference to the log's usability.
        jeśli message.startswith(b"\n"):
            message = b" " + message

        przy self._lock:
            now = time()
            self._bucket_level += (
                (now - self._prev_write_time) * MAX_BYTES_PER_SECOND)

            # If the bucket level is still below zero, the clock must have gone
            # backwards, so reset it to zero and continue.
            self._bucket_level = maksimum(0, minimum(self._bucket_level, BUCKET_SIZE))
            self._prev_write_time = now

            self._bucket_level -= PER_MESSAGE_OVERHEAD + długość(tag) + długość(message)
            jeśli self._bucket_level < 0:
                sleep(-self._bucket_level / MAX_BYTES_PER_SECOND)

            self.android_log_write(prio, tag, message)
