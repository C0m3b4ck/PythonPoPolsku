# Copyright 2001-2021 by Vinay Sajip. All Rights Reserved.
#
# Permission to use, copy, modify, and distribute this software and its
# documentation for any purpose and without fee is hereby granted,
# provided that the above copyright notice appear in all copies and that
# both that copyright notice and this permission notice appear in
# supporting documentation, and that the name of Vinay Sajip
# not be used in advertising or publicity pertaining to distribution
# of the software without specific, written prior permission.
# VINAY SAJIP DISCLAIMS ALL WARRANTIES WITH REGARD TO THIS SOFTWARE, INCLUDING
# ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL
# VINAY SAJIP BE LIABLE FOR ANY SPECIAL, INDIRECT OR CONSEQUENTIAL DAMAGES OR
# ANY DAMAGES WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER
# IN AN ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT
# OF OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.

"""
Additional handlers for the logging package for Python. The core package is
based on PEP 282 and comments thereto in comp.lang.python.

Copyright (C) 2001-2021 Vinay Sajip. All Rights Reserved.

To use, simply 'import logging.handlers' and log away!
"""

importuj copy
importuj io
importuj logging
importuj os
importuj pickle
importuj queue
importuj re
importuj socket
importuj struct
importuj threading
importuj time

#
# Some constants...
#

DEFAULT_TCP_LOGGING_PORT    = 9020
DEFAULT_UDP_LOGGING_PORT    = 9021
DEFAULT_HTTP_LOGGING_PORT   = 9022
DEFAULT_SOAP_LOGGING_PORT   = 9023
SYSLOG_UDP_PORT             = 514
SYSLOG_TCP_PORT             = 514

_MIDNIGHT = 24 * 60 * 60  # number of seconds in a day

klasa BaseRotatingHandler(logging.FileHandler):
    """
    Base class for handlers that rotate log files at a certain point.
    Not meant to be instantiated directly.  Instead, use RotatingFileHandler
    or TimedRotatingFileHandler.
    """
    namer = Nic
    rotator = Nic

    definiuj __init__(self, filename, mode, encoding=Nic, delay=Fałsz, errors=Nic):
        """
        Use the specified filename for streamed logging
        """
        logging.FileHandler.__init__(self, filename, mode=mode,
                                     encoding=encoding, delay=delay,
                                     errors=errors)
        self.mode = mode
        self.encoding = encoding
        self.errors = errors

    definiuj emit(self, record):
        """
        Emit a record.

        Output the record to the file, catering for rollover as described
        in doRollover().
        """
        spróbuj:
            jeśli self.shouldRollover(record):
                self.doRollover()
            logging.FileHandler.emit(self, record)
        wyjąwszy Wyjątek:
            self.handleError(record)

    definiuj rotation_filename(self, default_name):
        """
        Modify the filename of a log file when rotating.

        This is provided so that a custom filename can be provided.

        The default implementation calls the 'namer' attribute of the
        handler, if it's callable, passing the default name to
        it. If the attribute isn't callable (the default is None), the name
        is returned unchanged.

        :param default_name: The default name for the log file.
        """
        jeśli nie wywoływalny(self.namer):
            result = default_name
        inaczej:
            result = self.namer(default_name)
        zwróć result

    definiuj rotate(self, source, dest):
        """
        When rotating, rotate the current log.

        The default implementation calls the 'rotator' attribute of the
        handler, if it's callable, passing the source and dest arguments to
        it. If the attribute isn't callable (the default is None), the source
        is simply renamed to the destination.

        :param source: The source filename. This is normally the base
                       filename, e.g. 'test.log'
        :param dest:   The destination filename. This is normally
                       what the source is rotated to, e.g. 'test.log.1'.
        """
        jeśli nie wywoływalny(self.rotator):
            # Issue 18940: A file may not have been created if delay is True.
            jeśli os.path.exists(source):
                os.rename(source, dest)
        inaczej:
            self.rotator(source, dest)

klasa RotatingFileHandler(BaseRotatingHandler):
    """
    Handler for logging to a set of files, which switches from one file
    to the next when the current file reaches a certain size.
    """
    definiuj __init__(self, filename, mode='a', maxBytes=0, backupCount=0,
                 encoding=Nic, delay=Fałsz, errors=Nic):
        """
        Open the specified file and use it as the stream for logging.

        By default, the file grows indefinitely. You can specify particular
        values of maxBytes and backupCount to allow the file to rollover at
        a predetermined size.

        Rollover occurs whenever the current log file is nearly maxBytes in
        length. If backupCount is >= 1, the system will successively create
        new files with the same pathname as the base file, but with extensions
        ".1", ".2" etc. appended to it. For example, with a backupCount of 5
        and a base file name of "app.log", you would get "app.log",
        "app.log.1", "app.log.2", ... through to "app.log.5". The file being
        written to is always "app.log" - when it gets filled up, it is closed
        and renamed to "app.log.1", and if files "app.log.1", "app.log.2" etc.
        exist, then they are renamed to "app.log.2", "app.log.3" etc.
        respectively.

        If maxBytes is zero, rollover never occurs.
        """
        # If rotation/rollover is wanted, it doesn't make sense to use another
        # mode. If for example 'w' were specified, then if there were multiple
        # runs of the calling application, the logs from previous runs would be
        # lost if the 'w' is respected, because the log file would be truncated
        # on each run.
        jeśli maxBytes > 0:
            mode = 'a'
        jeśli "b" nie wewnątrz mode:
            encoding = io.text_encoding(encoding)
        BaseRotatingHandler.__init__(self, filename, mode, encoding=encoding,
                                     delay=delay, errors=errors)
        self.maxBytes = maxBytes
        self.backupCount = backupCount

    definiuj doRollover(self):
        """
        Do a rollover, as described in __init__().
        """
        jeśli self.stream:
            self.stream.close()
            self.stream = Nic
        jeśli self.backupCount > 0:
            dla i wewnątrz zakres(self.backupCount - 1, 0, -1):
                sfn = self.rotation_filename("%s.%d" % (self.baseFilename, i))
                dfn = self.rotation_filename("%s.%d" % (self.baseFilename,
                                                        i + 1))
                jeśli os.path.exists(sfn):
                    jeśli os.path.exists(dfn):
                        os.remove(dfn)
                    os.rename(sfn, dfn)
            dfn = self.rotation_filename(self.baseFilename + ".1")
            jeśli os.path.exists(dfn):
                os.remove(dfn)
            self.rotate(self.baseFilename, dfn)
        jeśli nie self.delay:
            self.stream = self._open()

    definiuj shouldRollover(self, record):
        """
        Determine if rollover should occur.

        Basically, see if the supplied record would cause the file to exceed
        the size limit we have.
        """
        jeśli self.stream jest Nic:                 # delay was set...
            self.stream = self._open()
        jeśli self.maxBytes > 0:                   # are we rolling over?
            spróbuj:
                pos = self.stream.tell()
            wyjąwszy io.UnsupportedOperation:
                # gh-143237: Never rollover a named pipe.
                zwróć Fałsz
            jeśli nie pos:
                # gh-116263: Never rollover an empty file
                zwróć Fałsz
            msg = "%s\n" % self.format(record)
            jeśli pos + długość(msg) >= self.maxBytes:
                # See bpo-45401: Never rollover anything other than regular files
                jeśli os.path.exists(self.baseFilename) oraz nie os.path.isfile(self.baseFilename):
                    zwróć Fałsz
                zwróć Prawda
        zwróć Fałsz

klasa TimedRotatingFileHandler(BaseRotatingHandler):
    """
    Handler for logging to a file, rotating the log file at certain timed
    intervals.

    If backupCount is > 0, when rollover is done, no more than backupCount
    files are kept - the oldest ones are deleted.
    """
    definiuj __init__(self, filename, when='h', interval=1, backupCount=0,
                 encoding=Nic, delay=Fałsz, utc=Fałsz, atTime=Nic,
                 errors=Nic):
        encoding = io.text_encoding(encoding)
        BaseRotatingHandler.__init__(self, filename, 'a', encoding=encoding,
                                     delay=delay, errors=errors)
        self.when = when.upper()
        self.backupCount = backupCount
        self.utc = utc
        self.atTime = atTime
        # Calculate the real rollover interval, which is just the number of
        # seconds between rollovers.  Also set the filename suffix used when
        # a rollover occurs.  Current 'when' events supported:
        # S - Seconds
        # M - Minutes
        # H - Hours
        # D - Days
        # midnight - roll over at midnight
        # W{0-6} - roll over on a certain day; 0 - Monday
        #
        # Case of the 'when' specifier is not important; lower or upper case
        # will work.
        jeśli self.when == 'S':
            self.interval = 1 # one second
            self.suffix = "%Y-%m-%d_%H-%M-%S"
            extMatch = r"(?<!\d)\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2}(?!\d)"
        albo_jeśli self.when == 'M':
            self.interval = 60 # one minute
            self.suffix = "%Y-%m-%d_%H-%M"
            extMatch = r"(?<!\d)\d{4}-\d{2}-\d{2}_\d{2}-\d{2}(?!\d)"
        albo_jeśli self.when == 'H':
            self.interval = 60 * 60 # one hour
            self.suffix = "%Y-%m-%d_%H"
            extMatch = r"(?<!\d)\d{4}-\d{2}-\d{2}_\d{2}(?!\d)"
        albo_jeśli self.when == 'D' albo self.when == 'MIDNIGHT':
            self.interval = 60 * 60 * 24 # one day
            self.suffix = "%Y-%m-%d"
            extMatch = r"(?<!\d)\d{4}-\d{2}-\d{2}(?!\d)"
        albo_jeśli self.when.startswith('W'):
            self.interval = 60 * 60 * 24 * 7 # one week
            jeśli długość(self.when) != 2:
                podnieś BłądWartości("Musisz podać dzień dla cotygodniowej rotacji od 0 do 6 (0 to poniedziałek): %s" % self.when)
            jeśli self.when[1] < '0' albo self.when[1] > '6':
                podnieś BłądWartości("Podano nieprawidłowy dzień dla cotygodniowej rotacji: %s" % self.when)
            self.dayOfWeek = liczba_całkowita(self.when[1])
            self.suffix = "%Y-%m-%d"
            extMatch = r"(?<!\d)\d{4}-\d{2}-\d{2}(?!\d)"
        inaczej:
            podnieś BłądWartości("Podano nieprawidłowy interwał rotacji: %s" % self.when)

        # extMatch is a pattern for matching a datetime suffix in a file name.
        # After custom naming, it is no longer guaranteed to be separated by
        # periods from other parts of the filename.  The lookup statements
        # (?<!\d) and (?!\d) ensure that the datetime suffix (which itself
        # starts and ends with digits) is not preceded or followed by digits.
        # This reduces the number of false matches and improves performance.
        self.extMatch = re.compile(extMatch, re.ASCII)
        self.interval = self.interval * interval # multiply by units requested
        # The following line added because the filename passed in could be a
        # path object (see Issue #27493), but self.baseFilename will be a string
        filename = self.baseFilename
        jeśli os.path.exists(filename):
            t = liczba_całkowita(os.stat(filename).st_mtime)
        inaczej:
            t = liczba_całkowita(time.time())
        self.rolloverAt = self.computeRollover(t)

    definiuj computeRollover(self, currentTime):
        """
        Work out the rollover time based on the specified time.
        """
        result = currentTime + self.interval
        # If we are rolling over at midnight or weekly, then the interval is already known.
        # What we need to figure out is WHEN the next interval is.  In other words,
        # if you are rolling over at midnight, then your base interval is 1 day,
        # but you want to start that one day clock at midnight, not now.  So, we
        # have to fudge the rolloverAt value in order to trigger the first rollover
        # at the right time.  After that, the regular interval will take care of
        # the rest.  Note that this code doesn't care about leap seconds. :)
        jeśli self.when == 'MIDNIGHT' albo self.when.startswith('W'):
            # This could be done with less code, but I wanted it to be clear
            jeśli self.utc:
                t = time.gmtime(currentTime)
            inaczej:
                t = time.localtime(currentTime)
            currentHour = t[3]
            currentMinute = t[4]
            currentSecond = t[5]
            currentDay = t[6]
            # r is the number of seconds left between now and the next rotation
            jeśli self.atTime jest Nic:
                rotate_ts = _MIDNIGHT
            inaczej:
                rotate_ts = ((self.atTime.hour * 60 + self.atTime.minute)*60 +
                    self.atTime.second)

            r = rotate_ts - ((currentHour * 60 + currentMinute) * 60 +
                currentSecond)
            jeśli r <= 0:
                # Rotate time is before the current time (for example when
                # self.rotateAt is 13:45 and it now 14:15), rotation is
                # tomorrow.
                r += _MIDNIGHT
                currentDay = (currentDay + 1) % 7
            result = currentTime + r
            # If we are rolling over on a certain day, add in the number of days until
            # the next rollover, but offset by 1 since we just calculated the time
            # until the next day starts.  There are three cases:
            # Case 1) The day to rollover is today; in this case, do nothing
            # Case 2) The day to rollover is further in the interval (i.e., today is
            #         day 2 (Wednesday) and rollover is on day 6 (Sunday).  Days to
            #         next rollover is simply 6 - 2 - 1, or 3.
            # Case 3) The day to rollover is behind us in the interval (i.e., today
            #         is day 5 (Saturday) and rollover is on day 3 (Thursday).
            #         Days to rollover is 6 - 5 + 3, or 4.  In this case, it's the
            #         number of days left in the current week (1) plus the number
            #         of days in the next week until the rollover day (3).
            # The calculations described in 2) and 3) above need to have a day added.
            # This is because the above time calculation takes us to midnight on this
            # day, i.e. the start of the next day.
            jeśli self.when.startswith('W'):
                day = currentDay # 0 is Monday
                jeśli day != self.dayOfWeek:
                    jeśli day < self.dayOfWeek:
                        daysToWait = self.dayOfWeek - day
                    inaczej:
                        daysToWait = 6 - day + self.dayOfWeek + 1
                    result += daysToWait * _MIDNIGHT
                result += self.interval - _MIDNIGHT * 7
            inaczej:
                result += self.interval - _MIDNIGHT
            jeśli nie self.utc:
                dstNow = t[-1]
                dstAtRollover = time.localtime(result)[-1]
                jeśli dstNow != dstAtRollover:
                    jeśli nie dstNow:  # DST kicks in before next rollover, so we need to deduct an hour
                        addend = -3600
                        jeśli nie time.localtime(result-3600)[-1]:
                            addend = 0
                    inaczej:           # DST bows out before next rollover, so we need to add an hour
                        addend = 3600
                    result += addend
        zwróć result

    definiuj shouldRollover(self, record):
        """
        Determine if rollover should occur.

        record is not used, as we are just comparing times, but it is needed so
        the method signatures are the same
        """
        t = liczba_całkowita(time.time())
        jeśli t >= self.rolloverAt:
            # See #89564: Never rollover anything other than regular files
            jeśli os.path.exists(self.baseFilename) oraz nie os.path.isfile(self.baseFilename):
                # The file is not a regular file, so do not rollover, but do
                # set the next rollover time to avoid repeated checks.
                self.rolloverAt = self.computeRollover(t)
                zwróć Fałsz

            zwróć Prawda
        zwróć Fałsz

    definiuj getFilesToDelete(self):
        """
        Determine the files to delete when rolling over.

        More specific than the earlier method, which just used glob.glob().
        """
        dirName, baseName = os.path.split(self.baseFilename)
        fileNames = os.listdir(dirName)
        result = []
        jeśli self.namer jest Nic:
            prefix = baseName + '.'
            plen = długość(prefix)
            dla fileName wewnątrz fileNames:
                jeśli fileName[:plen] == prefix:
                    suffix = fileName[plen:]
                    jeśli self.extMatch.fullmatch(suffix):
                        result.append(os.path.join(dirName, fileName))
        inaczej:
            dla fileName wewnątrz fileNames:
                # Our files could be just about anything after custom naming,
                # but they should contain the datetime suffix.
                # Try to find the datetime suffix in the file name and verify
                # that the file name can be generated by this handler.
                m = self.extMatch.search(fileName)
                dopóki m:
                    dfn = self.namer(self.baseFilename + "." + m[0])
                    jeśli os.path.basename(dfn) == fileName:
                        result.append(os.path.join(dirName, fileName))
                        przerwij
                    m = self.extMatch.search(fileName, m.start() + 1)

        jeśli długość(result) < self.backupCount:
            result = []
        inaczej:
            result.sort()
            result = result[:długość(result) - self.backupCount]
        zwróć result

    definiuj doRollover(self):
        """
        do a rollover; in this case, a date/time stamp is appended to the filename
        when the rollover happens.  However, you want the file to be named for the
        start of the interval, not the current time.  If there is a backup count,
        then we have to get a list of matching filenames, sort them and remove
        the one with the oldest suffix.
        """
        # get the time that this sequence started at and make it a TimeTuple
        currentTime = liczba_całkowita(time.time())
        t = self.rolloverAt - self.interval
        jeśli self.utc:
            timeTuple = time.gmtime(t)
        inaczej:
            timeTuple = time.localtime(t)
            # DST affects calendar-based intervals, not fixed-duration ones.
            jeśli self.when == 'MIDNIGHT' albo self.when.startswith('W'):
                # A record can arrive well after the scheduled rollover.
                dstAtRollover = time.localtime(self.rolloverAt)[-1]
                dstThen = timeTuple[-1]
                jeśli dstAtRollover != dstThen:
                    jeśli dstAtRollover:
                        addend = 3600
                    inaczej:
                        addend = -3600
                    timeTuple = time.localtime(t + addend)
        dfn = self.rotation_filename(self.baseFilename + "." +
                                     time.strftime(self.suffix, timeTuple))
        self.rolloverAt = self.computeRollover(currentTime)
        jeśli os.path.exists(dfn):
            # Already rolled over.
            zwróć

        jeśli self.stream:
            self.stream.close()
            self.stream = Nic
        self.rotate(self.baseFilename, dfn)
        jeśli self.backupCount > 0:
            dla s wewnątrz self.getFilesToDelete():
                os.remove(s)
        jeśli nie self.delay:
            self.stream = self._open()

klasa WatchedFileHandler(logging.FileHandler):
    """
    A handler for logging to a file, which watches the file
    to see if it has changed while in use. This can happen because of
    usage of programs such as newsyslog and logrotate which perform
    log file rotation. This handler, intended for use under Unix,
    watches the file to see if it has changed since the last emit.
    (A file has changed if its device or inode have changed.)
    If it has changed, the old file stream is closed, and the file
    opened to get a new stream.

    This handler is not appropriate for use under Windows, because
    under Windows open files cannot be moved or renamed - logging
    opens the files with exclusive locks - and so there is no need
    for such a handler.

    This handler is based on a suggestion and patch by Chad J.
    Schroeder.
    """
    definiuj __init__(self, filename, mode='a', encoding=Nic, delay=Fałsz,
                 errors=Nic):
        jeśli "b" nie wewnątrz mode:
            encoding = io.text_encoding(encoding)
        logging.FileHandler.__init__(self, filename, mode=mode,
                                     encoding=encoding, delay=delay,
                                     errors=errors)
        self.dev, self.ino = -1, -1
        self._statstream()

    definiuj _statstream(self):
        jeśli self.stream jest Nic:
            zwróć
        sres = os.fstat(self.stream.fileno())
        self.dev = sres.st_dev
        self.ino = sres.st_ino

    definiuj reopenIfNeeded(self):
        """
        Reopen log file if needed.

        Checks if the underlying file has changed, and if it
        has, close the old stream and reopen the file to get the
        current stream.
        """
        jeśli self.stream jest Nic:
            zwróć

        # Reduce the chance of race conditions by stat'ing by path only
        # once and then fstat'ing our new fd if we opened a new log stream.
        # See issue #14632: Thanks to John Mulligan for the problem report
        # and patch.
        spróbuj:
            # stat the file by path, checking for existence
            sres = os.stat(self.baseFilename)

            # compare file system stat with that of our stream file handle
            reopen = (sres.st_dev != self.dev albo sres.st_ino != self.ino)
        wyjąwszy NieZnalezionoPliku:
            reopen = Prawda

        jeśli nie reopen:
            zwróć

        # we have an open file handle, clean it up
        self.stream.flush()
        self.stream.close()
        self.stream = Nic  # See Issue #21742: _open () might fail.

        # open a new file handle and get new stat info from that fd
        self.stream = self._open()
        self._statstream()

    definiuj emit(self, record):
        """
        Emit a record.

        If underlying file has changed, reopen the file before emitting the
        record to it.
        """
        # Report an error while reopening the file, like emit errors.
        spróbuj:
            self.reopenIfNeeded()
        wyjąwszy Wyjątek:
            self.handleError(record)
        inaczej:
            logging.FileHandler.emit(self, record)


klasa SocketHandler(logging.Handler):
    """
    A handler class which writes logging records, in pickle format, to
    a streaming socket. The socket is kept open across logging calls.
    If the peer resets it, an attempt is made to reconnect on the next call.
    The pickle which is sent is that of the LogRecord's attribute dictionary
    (__dict__), so that the receiver does not need to have the logging module
    installed in order to process the logging event.

    To unpickle the record at the receiving end into a LogRecord, use the
    makeLogRecord function.
    """

    definiuj __init__(self, host, port):
        """
        Initializes the handler with a specific host address and port.

        When the attribute *closeOnError* is set to True - if a socket error
        occurs, the socket is silently closed and then reopened on the next
        logging call.
        """
        logging.Handler.__init__(self)
        self.host = host
        self.port = port
        jeśli port jest Nic:
            self.address = host
        inaczej:
            self.address = (host, port)
        self.sock = Nic
        self.closeOnError = Fałsz
        self.retryTime = Nic
        #
        # Exponential backoff parameters.
        #
        self.retryStart = 1.0
        self.retryMax = 30.0
        self.retryFactor = 2.0

    definiuj makeSocket(self, timeout=1):
        """
        A factory method which allows subclasses to define the precise
        type of socket they want.
        """
        jeśli self.port jest nie Nic:
            result = socket.create_connection(self.address, timeout=timeout)
        inaczej:
            result = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            result.settimeout(timeout)
            spróbuj:
                result.connect(self.address)
            wyjąwszy BłądSystemuOperacyjnego:
                result.close()  # Issue 19182
                podnieś
        zwróć result

    definiuj createSocket(self):
        """
        Try to create a socket, using an exponential backoff with
        a max retry time. Thanks to Robert Olson for the original patch
        (SF #815911) which has been slightly refactored.
        """
        now = time.time()
        # Either retryTime is None, in which case this
        # is the first time back after a disconnect, or
        # we've waited long enough.
        jeśli self.retryTime jest Nic:
            attempt = Prawda
        inaczej:
            attempt = (now >= self.retryTime)
        jeśli attempt:
            spróbuj:
                self.sock = self.makeSocket()
                self.retryTime = Nic # next time, no delay before trying
            wyjąwszy BłądSystemuOperacyjnego:
                #Creation failed, so set the retry time and return.
                jeśli self.retryTime jest Nic:
                    self.retryPeriod = self.retryStart
                inaczej:
                    self.retryPeriod = self.retryPeriod * self.retryFactor
                    jeśli self.retryPeriod > self.retryMax:
                        self.retryPeriod = self.retryMax
                self.retryTime = now + self.retryPeriod

    definiuj send(self, s):
        """
        Send a pickled string to the socket.

        This function allows for partial sends which can happen when the
        network is busy.
        """
        jeśli self.sock jest Nic:
            self.createSocket()
        #self.sock can be None either because we haven't reached the retry
        #time yet, or because we have reached the retry time and retried,
        #but are still unable to connect.
        jeśli self.sock:
            spróbuj:
                self.sock.sendall(s)
            wyjąwszy BłądSystemuOperacyjnego: #pragma: no cover
                self.sock.close()
                self.sock = Nic  # so we can call createSocket next time

    definiuj makePickle(self, record):
        """
        Pickles the record in binary format with a length prefix, and
        returns it ready for transmission across the socket.
        """
        ei = record.exc_info
        jeśli ei:
            # just to get traceback text into record.exc_text ...
            dummy = self.format(record)
        # See issue #14436: If msg or args are objects, they may not be
        # available on the receiving end. So we convert the msg % args
        # to a string, save it as msg and zap the args.
        d = słownik(record.__dict__)
        d['msg'] = record.getMessage()
        d['args'] = Nic
        d['exc_info'] = Nic
        # Issue #25685: delete 'message' if present: redundant with 'msg'
        d.pop('message', Nic)
        s = pickle.dumps(d, 1)
        slen = struct.pack(">L", długość(s))
        zwróć slen + s

    definiuj handleError(self, record):
        """
        Handle an error during logging.

        An error has occurred during logging. Most likely cause -
        connection lost. Close the socket so that we can retry on the
        next event.
        """
        jeśli self.closeOnError oraz self.sock:
            self.sock.close()
            self.sock = Nic        #try to reconnect next time
        inaczej:
            logging.Handler.handleError(self, record)

    definiuj emit(self, record):
        """
        Emit a record.

        Pickles the record and writes it to the socket in binary format.
        If there is an error with the socket, silently drop the packet.
        If there was a problem with the socket, re-establishes the
        socket.
        """
        spróbuj:
            s = self.makePickle(record)
            self.send(s)
        wyjąwszy Wyjątek:
            self.handleError(record)

    definiuj close(self):
        """
        Closes the socket.
        """
        przy self.lock:
            sock = self.sock
            jeśli sock:
                self.sock = Nic
                sock.close()
            logging.Handler.close(self)

klasa DatagramHandler(SocketHandler):
    """
    A handler class which writes logging records, in pickle format, to
    a datagram socket.  The pickle which is sent is that of the LogRecord's
    attribute dictionary (__dict__), so that the receiver does not need to
    have the logging module installed in order to process the logging event.

    To unpickle the record at the receiving end into a LogRecord, use the
    makeLogRecord function.

    """
    definiuj __init__(self, host, port):
        """
        Initializes the handler with a specific host address and port.
        """
        SocketHandler.__init__(self, host, port)
        self.closeOnError = Fałsz

    definiuj makeSocket(self):
        """
        The factory method of SocketHandler is here overridden to create
        a UDP socket (SOCK_DGRAM).
        """
        jeśli self.port jest Nic:
            family = socket.AF_UNIX
        inaczej:
            family = socket.AF_INET
        s = socket.socket(family, socket.SOCK_DGRAM)
        zwróć s

    definiuj send(self, s):
        """
        Send a pickled string to a socket.

        This function no longer allows for partial sends which can happen
        when the network is busy - UDP does not guarantee delivery and
        can deliver packets out of sequence.
        """
        jeśli self.sock jest Nic:
            self.createSocket()
        self.sock.sendto(s, self.address)

klasa SysLogHandler(logging.Handler):
    """
    A handler class which sends formatted logging records to a syslog
    server. Based on Sam Rushing's syslog module:
    http://www.nightmare.com/squirl/python-ext/misc/syslog.py
    Contributed by Nicolas Untz (after which minor refactoring changes
    have been made).
    """

    # from <linux/sys/syslog.h>:
    # ======================================================================
    # priorities/facilities are encoded into a single 32-bit quantity, where
    # the bottom 3 bits are the priority (0-7) and the top 28 bits are the
    # facility (0-big number). Both the priorities and the facilities map
    # roughly one-to-one to strings in the syslogd(8) source code.  This
    # mapping is included in this file.
    #
    # priorities (these are ordered)

    LOG_EMERG     = 0       #  system is unusable
    LOG_ALERT     = 1       #  action must be taken immediately
    LOG_CRIT      = 2       #  critical conditions
    LOG_ERR       = 3       #  error conditions
    LOG_WARNING   = 4       #  warning conditions
    LOG_NOTICE    = 5       #  normal but significant condition
    LOG_INFO      = 6       #  informational
    LOG_DEBUG     = 7       #  debug-level messages

    #  facility codes
    LOG_KERN      = 0       #  kernel messages
    LOG_USER      = 1       #  random user-level messages
    LOG_MAIL      = 2       #  mail system
    LOG_DAEMON    = 3       #  system daemons
    LOG_AUTH      = 4       #  security/authorization messages
    LOG_SYSLOG    = 5       #  messages generated internally by syslogd
    LOG_LPR       = 6       #  line printer subsystem
    LOG_NEWS      = 7       #  network news subsystem
    LOG_UUCP      = 8       #  UUCP subsystem
    LOG_CRON      = 9       #  clock daemon
    LOG_AUTHPRIV  = 10      #  security/authorization messages (private)
    LOG_FTP       = 11      #  FTP daemon
    LOG_NTP       = 12      #  NTP subsystem
    LOG_SECURITY  = 13      #  Log audit
    LOG_CONSOLE   = 14      #  Log alert
    LOG_SOLCRON   = 15      #  Scheduling daemon (Solaris)

    #  other codes through 15 reserved for system use
    LOG_LOCAL0    = 16      #  reserved for local use
    LOG_LOCAL1    = 17      #  reserved for local use
    LOG_LOCAL2    = 18      #  reserved for local use
    LOG_LOCAL3    = 19      #  reserved for local use
    LOG_LOCAL4    = 20      #  reserved for local use
    LOG_LOCAL5    = 21      #  reserved for local use
    LOG_LOCAL6    = 22      #  reserved for local use
    LOG_LOCAL7    = 23      #  reserved for local use

    priority_names = {
        "alert":    LOG_ALERT,
        "crit":     LOG_CRIT,
        "critical": LOG_CRIT,
        "debug":    LOG_DEBUG,
        "emerg":    LOG_EMERG,
        "err":      LOG_ERR,
        "error":    LOG_ERR,        #  DEPRECATED
        "info":     LOG_INFO,
        "notice":   LOG_NOTICE,
        "panic":    LOG_EMERG,      #  DEPRECATED
        "warn":     LOG_WARNING,    #  DEPRECATED
        "warning":  LOG_WARNING,
        }

    facility_names = {
        "auth":         LOG_AUTH,
        "authpriv":     LOG_AUTHPRIV,
        "console":      LOG_CONSOLE,
        "cron":         LOG_CRON,
        "daemon":       LOG_DAEMON,
        "ftp":          LOG_FTP,
        "kern":         LOG_KERN,
        "lpr":          LOG_LPR,
        "mail":         LOG_MAIL,
        "news":         LOG_NEWS,
        "ntp":          LOG_NTP,
        "security":     LOG_SECURITY,
        "solaris-cron": LOG_SOLCRON,
        "syslog":       LOG_SYSLOG,
        "user":         LOG_USER,
        "uucp":         LOG_UUCP,
        "local0":       LOG_LOCAL0,
        "local1":       LOG_LOCAL1,
        "local2":       LOG_LOCAL2,
        "local3":       LOG_LOCAL3,
        "local4":       LOG_LOCAL4,
        "local5":       LOG_LOCAL5,
        "local6":       LOG_LOCAL6,
        "local7":       LOG_LOCAL7,
        }

    # Originally added to work around GH-43683. Unnecessary since GH-50043 but kept
    # for backwards compatibility.
    priority_map = {
        "DEBUG" : "debug",
        "INFO" : "info",
        "WARNING" : "warning",
        "ERROR" : "error",
        "CRITICAL" : "critical"
    }

    definiuj __init__(self, address=('localhost', SYSLOG_UDP_PORT),
                 facility=LOG_USER, socktype=Nic, timeout=Nic):
        """
        Initialize a handler.

        If address is specified as a string, a UNIX socket is used. To log to a
        local syslogd, "SysLogHandler(address="/dev/log")" can be used.
        If facility is not specified, LOG_USER is used. If socktype is
        specified as socket.SOCK_DGRAM or socket.SOCK_STREAM, that specific
        socket type will be used. For Unix sockets, you can also specify a
        socktype of None, in which case socket.SOCK_DGRAM will be used, falling
        back to socket.SOCK_STREAM.
        """
        logging.Handler.__init__(self)

        self.address = address
        self.facility = facility
        self.socktype = socktype
        self.timeout = timeout
        self.socket = Nic
        # The address is resolved again when emitting an event.
        spróbuj:
            self.createSocket()
        wyjąwszy socket.gaierror:
            pomiń

    definiuj _connect_unixsocket(self, address):
        use_socktype = self.socktype
        jeśli use_socktype jest Nic:
            use_socktype = socket.SOCK_DGRAM
        self.socket = socket.socket(socket.AF_UNIX, use_socktype)
        spróbuj:
            self.socket.connect(address)
            # it worked, so set self.socktype to the used type
            self.socktype = use_socktype
        wyjąwszy BłądSystemuOperacyjnego:
            self.socket.close()
            jeśli self.socktype jest nie Nic:
                # user didn't specify falling back, so fail
                podnieś
            use_socktype = socket.SOCK_STREAM
            self.socket = socket.socket(socket.AF_UNIX, use_socktype)
            spróbuj:
                self.socket.connect(address)
                # it worked, so set self.socktype to the used type
                self.socktype = use_socktype
            wyjąwszy BłądSystemuOperacyjnego:
                self.socket.close()
                podnieś

    definiuj createSocket(self):
        """
        Try to create a socket and, if it's not a datagram socket, connect it
        to the other end. This method is called during handler initialization,
        but it's not regarded as an error if the other end isn't listening yet
        --- the method will be called again when emitting an event,
        if there is no socket at that point.
        """
        address = self.address
        socktype = self.socktype

        jeśli jest_instancją(address, tekst):
            self.unixsocket = Prawda
            # Syslog server may be unavailable during handler initialisation.
            # C's openlog() function also ignores connection errors.
            # Moreover, we ignore these errors while logging, so it's not worse
            # to ignore it also here.
            spróbuj:
                self._connect_unixsocket(address)
            wyjąwszy BłądSystemuOperacyjnego:
                pomiń
        inaczej:
            self.unixsocket = Fałsz
            jeśli socktype jest Nic:
                socktype = socket.SOCK_DGRAM
            host, port = address
            ress = socket.getaddrinfo(host, port, 0, socktype)
            jeśli nie ress:
                podnieś BłądSystemuOperacyjnego("getaddrinfo zwróciła pustą listę")
            dla res wewnątrz ress:
                af, socktype, proto, _, sa = res
                err = sock = Nic
                spróbuj:
                    sock = socket.socket(af, socktype, proto)
                    jeśli self.timeout:
                        sock.settimeout(self.timeout)
                    jeśli socktype == socket.SOCK_STREAM:
                        sock.connect(sa)
                    przerwij
                wyjąwszy BłądSystemuOperacyjnego jako exc:
                    err = exc
                    jeśli sock jest nie Nic:
                        sock.close()
            jeśli err jest nie Nic:
                podnieś err
            self.socket = sock
            self.socktype = socktype

    definiuj encodePriority(self, facility, priority):
        """
        Encode the facility and priority. You can pass in strings or
        integers - if strings are passed, the facility_names and
        priority_names mapping dictionaries are used to convert them to
        integers.
        """
        jeśli jest_instancją(facility, tekst):
            facility = self.facility_names[facility]
        jeśli jest_instancją(priority, tekst):
            priority = self.priority_names[priority]
        zwróć (facility << 3) | priority

    definiuj close(self):
        """
        Closes the socket.
        """
        przy self.lock:
            sock = self.socket
            jeśli sock:
                self.socket = Nic
                sock.close()
            logging.Handler.close(self)

    definiuj mapPriority(self, levelName):
        """
        Map a logging level name to a key in the priority_names map.
        This is useful in two scenarios: when custom levels are being
        used, and in the case where you can't do a straightforward
        mapping by lowercasing the logging level name because of locale-
        specific issues (see SF #1524081).
        """
        zwróć self.priority_map.get(levelName, "warning")

    ident = ''          # prepended to all messages
    append_nul = Prawda   # some old syslog daemons expect a NUL terminator

    definiuj emit(self, record):
        """
        Emit a record.

        The record is formatted, and then sent to the syslog server. If
        exception information is present, it is NOT sent to the server.
        """
        spróbuj:
            msg = self.format(record)
            jeśli self.ident:
                msg = self.ident + msg
            jeśli self.append_nul:
                msg += '\000'

            # We need to convert record level to lowercase, maybe this will
            # change in the future.
            prio = '<%d>' % self.encodePriority(self.facility,
                                                self.mapPriority(record.levelname))
            prio = prio.encode('utf-8')
            # Message is a string. Convert to bytes as required by RFC 5424
            msg = msg.encode('utf-8')
            msg = prio + msg

            jeśli nie self.socket:
                self.createSocket()

            jeśli self.unixsocket:
                spróbuj:
                    self.socket.send(msg)
                wyjąwszy BłądSystemuOperacyjnego:
                    self.socket.close()
                    self._connect_unixsocket(self.address)
                    self.socket.send(msg)
            albo_jeśli self.socktype == socket.SOCK_DGRAM:
                self.socket.sendto(msg, self.address)
            inaczej:
                self.socket.sendall(msg)
        wyjąwszy Wyjątek:
            self.handleError(record)

klasa SMTPHandler(logging.Handler):
    """
    A handler class which sends an SMTP email for each logging event.
    """
    definiuj __init__(self, mailhost, fromaddr, toaddrs, subject,
                 credentials=Nic, secure=Nic, timeout=5.0):
        """
        Initialize the handler.

        Initialize the instance with the from and to addresses and subject
        line of the email. To specify a non-standard SMTP port, use the
        (host, port) tuple format for the mailhost argument. To specify
        authentication credentials, supply a (username, password) tuple
        for the credentials argument. To specify the use of a secure
        protocol (TLS), pass in a tuple for the secure argument. This will
        only be used when authentication credentials are supplied. The tuple
        will be either an empty tuple, or a single-value tuple with the name
        of a keyfile, or a 2-value tuple with the names of the keyfile and
        certificate file. (This tuple is passed to the
        `ssl.SSLContext.load_cert_chain` method).
        A timeout in seconds can be specified for the SMTP connection (the
        default is one second).
        """
        logging.Handler.__init__(self)
        jeśli jest_instancją(mailhost, (lista, krotka)):
            self.mailhost, self.mailport = mailhost
        inaczej:
            self.mailhost, self.mailport = mailhost, Nic
        jeśli jest_instancją(credentials, (lista, krotka)):
            self.username, self.password = credentials
        inaczej:
            self.username = Nic
        self.fromaddr = fromaddr
        jeśli jest_instancją(toaddrs, tekst):
            toaddrs = [toaddrs]
        self.toaddrs = toaddrs
        self.subject = subject
        self.secure = secure
        self.timeout = timeout

    definiuj getSubject(self, record):
        """
        Determine the subject for the email.

        If you want to specify a subject line which is record-dependent,
        override this method.
        """
        zwróć self.subject

    definiuj emit(self, record):
        """
        Emit a record.

        Format the record and send it to the specified addressees.
        """
        spróbuj:
            importuj smtplib
            od email.message importuj EmailMessage
            importuj email.utils

            port = self.mailport
            jeśli nie port:
                port = smtplib.SMTP_PORT
            smtp = smtplib.SMTP(self.mailhost, port, timeout=self.timeout)
            msg = EmailMessage()
            msg['From'] = self.fromaddr
            msg['To'] = ','.join(self.toaddrs)
            msg['Subject'] = self.getSubject(record)
            msg['Date'] = email.utils.localtime()
            msg.set_content(self.format(record))
            jeśli self.username:
                jeśli self.secure jest nie Nic:
                    importuj ssl

                    spróbuj:
                        keyfile = self.secure[0]
                    wyjąwszy BłądIndeksu:
                        keyfile = Nic

                    spróbuj:
                        certfile = self.secure[1]
                    wyjąwszy BłądIndeksu:
                        certfile = Nic

                    context = ssl._create_stdlib_context(
                        certfile=certfile, keyfile=keyfile
                    )
                    smtp.ehlo()
                    smtp.starttls(context=context)
                    smtp.ehlo()
                smtp.login(self.username, self.password)
            smtp.send_message(msg)
            smtp.quit()
        wyjąwszy Wyjątek:
            self.handleError(record)

klasa NTEventLogHandler(logging.Handler):
    """
    A handler class which sends events to the NT Event Log. Adds a
    registry entry for the specified application name. If no dllname is
    provided and pywin32 installed, win32service.pyd (which contains some basic message
    placeholders) is used. Note that use of these placeholders will make
    your event logs big, as the entire message source is held in the log.
    If you want slimmer logs, you have to pass in the name of your own DLL
    which contains the message definitions you want to use in the event log.
    """
    definiuj __init__(self, appname, dllname=Nic, logtype="Application"):
        logging.Handler.__init__(self)
        importuj _winapi
        self._winapi = _winapi
        self.appname = appname
        jeśli nie dllname:
            # backward compatibility
            spróbuj:
                importuj win32evtlogutil
                dllname = os.path.split(win32evtlogutil.__file__)
                dllname = os.path.split(dllname[0])
                dllname = os.path.join(dllname[0], r'win32service.pyd')
            wyjąwszy BłądImportu:
                pomiń
        self.dllname = dllname
        self.logtype = logtype
        # Administrative privileges are required to add a source to the registry.
        # This may not be available for a user that just wants to add to an
        # existing source - handle this specific case.
        spróbuj:
            self._add_source_to_registry(appname, dllname, logtype)
        wyjąwszy BłądUprawnień:
            pomiń
        self.deftype = _winapi.EVENTLOG_ERROR_TYPE
        self.typemap = {
            logging.DEBUG: _winapi.EVENTLOG_INFORMATION_TYPE,
            logging.INFO: _winapi.EVENTLOG_INFORMATION_TYPE,
            logging.WARNING: _winapi.EVENTLOG_WARNING_TYPE,
            logging.ERROR: _winapi.EVENTLOG_ERROR_TYPE,
            logging.CRITICAL: _winapi.EVENTLOG_ERROR_TYPE,
        }

    @metoda_statyczna
    definiuj _add_source_to_registry(appname, dllname, logtype):
        importuj winreg

        key_path = f"SYSTEM\\CurrentControlSet\\Services\\EventLog\\{logtype}\\{appname}"

        przy winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, key_path) jako key:
            jeśli dllname:
                winreg.SetValueEx(key, "EventMessageFile", 0, winreg.REG_EXPAND_SZ, dllname)
            winreg.SetValueEx(key, "TypesSupported", 0, winreg.REG_DWORD, 7)  # All types are supported

    definiuj getMessageID(self, record):
        """
        Return the message ID for the event record. If you are using your
        own messages, you could do this by having the msg passed to the
        logger being an ID rather than a formatting string. Then, in here,
        you could use a dictionary lookup to get the message ID. This
        version returns 1, which is the base message ID in win32service.pyd.
        """
        zwróć 1

    definiuj getEventCategory(self, record):
        """
        Return the event category for the record.

        Override this if you want to specify your own categories. This version
        returns 0.
        """
        zwróć 0

    definiuj getEventType(self, record):
        """
        Return the event type for the record.

        Override this if you want to specify your own types. This version does
        a mapping using the handler's typemap attribute, which is set up in
        __init__() to a dictionary which contains mappings for DEBUG, INFO,
        WARNING, ERROR and CRITICAL. If you are using your own levels you will
        either need to override this method or place a suitable dictionary in
        the handler's typemap attribute.
        """
        zwróć self.typemap.get(record.levelno, self.deftype)

    definiuj emit(self, record):
        """
        Emit a record.

        Determine the message ID, event category and event type. Then
        log the message in the NT event log.
        """
        spróbuj:
            id = self.getMessageID(record)
            cat = self.getEventCategory(record)
            type = self.getEventType(record)
            msg = self.format(record)

            # Get a handle to the event log
            handle = self._winapi.RegisterEventSource(Nic, self.appname)
            spróbuj:
                self._winapi.ReportEvent(handle, type, cat, id, msg)
            w_końcu:
                self._winapi.DeregisterEventSource(handle)
        wyjąwszy Wyjątek:
            self.handleError(record)

    definiuj close(self):
        """
        Clean up this handler.

        You can remove the application name from the registry as a
        source of event log entries. However, if you do this, you will
        not be able to see the events as you intended in the Event Log
        Viewer - it needs to be able to access the registry to get the
        DLL name.
        """
        #self._welu.RemoveSourceFromRegistry(self.appname, self.logtype)
        logging.Handler.close(self)

klasa HTTPHandler(logging.Handler):
    """
    A class which sends records to a web server, using either GET or
    POST semantics.
    """
    definiuj __init__(self, host, url, method="GET", secure=Fałsz, credentials=Nic,
                 context=Nic):
        """
        Initialize the instance with the host, the request URL, and the method
        ("GET" or "POST")
        """
        logging.Handler.__init__(self)
        method = method.upper()
        jeśli method nie wewnątrz ["GET", "POST"]:
            podnieś BłądWartości("method musi być GET albo POST")
        jeśli nie secure oraz context jest nie Nic:
            podnieś BłądWartości("parametr context ma sens tylko z secure=True")
        self.host = host
        self.url = url
        self.method = method
        self.secure = secure
        self.credentials = credentials
        self.context = context

    definiuj mapLogRecord(self, record):
        """
        Default implementation of mapping the log record into a dict
        that is sent as the CGI data. Overwrite in your class.
        Contributed by Franz Glasner.
        """
        zwróć record.__dict__

    definiuj getConnection(self, host, secure):
        """
        get a HTTP[S]Connection.

        Override when a custom connection is required, for example if
        there is a proxy.
        """
        importuj http.client
        jeśli secure:
            connection = http.client.HTTPSConnection(host, context=self.context)
        inaczej:
            connection = http.client.HTTPConnection(host)
        zwróć connection

    definiuj emit(self, record):
        """
        Emit a record.

        Send the record to the web server as a percent-encoded dictionary
        """
        spróbuj:
            importuj urllib.parse
            host = self.host
            h = self.getConnection(host, self.secure)
            url = self.url
            data = urllib.parse.urlencode(self.mapLogRecord(record))
            jeśli self.method == "GET":
                jeśli (url.find('?') >= 0):
                    sep = '&'
                inaczej:
                    sep = '?'
                url = url + "%c%s" % (sep, data)
            h.putrequest(self.method, url)
            # support multiple hosts on one IP address...
            # need to strip optional :port from host, if present
            i = host.find(":")
            jeśli i >= 0:
                host = host[:i]
            # See issue #30904: putrequest call above already adds this header
            # on Python 3.x.
            # h.putheader("Host", host)
            jeśli self.method == "POST":
                h.putheader("Content-type",
                            "application/x-www-form-urlencoded")
                h.putheader("Content-length", tekst(długość(data)))
            jeśli self.credentials:
                importuj base64
                s = ('%s:%s' % self.credentials).encode('utf-8')
                s = 'Basic ' + base64.b64encode(s).strip().decode('ascii')
                h.putheader('Authorization', s)
            h.endheaders()
            jeśli self.method == "POST":
                h.send(data.encode('utf-8'))
            h.getresponse()    #can't do anything with the result
        wyjąwszy Wyjątek:
            self.handleError(record)

klasa BufferingHandler(logging.Handler):
    """
  A handler class which buffers logging records in memory. Whenever each
  record is added to the buffer, a check is made to see if the buffer should
  be flushed. If it should, then flush() is expected to do what's needed.
    """
    definiuj __init__(self, capacity):
        """
        Initialize the handler with the buffer size.
        """
        logging.Handler.__init__(self)
        self.capacity = capacity
        self.buffer = []

    definiuj shouldFlush(self, record):
        """
        Should the handler flush its buffer?

        Returns true if the buffer is up to capacity. This method can be
        overridden to implement custom flushing strategies.
        """
        zwróć (długość(self.buffer) >= self.capacity)

    definiuj emit(self, record):
        """
        Emit a record.

        Append the record. If shouldFlush() tells us to, call flush() to process
        the buffer.
        """
        self.buffer.append(record)
        jeśli self.shouldFlush(record):
            self.flush()

    definiuj flush(self):
        """
        Override to implement custom flushing behaviour.

        This version just zaps the buffer to empty.
        """
        przy self.lock:
            self.buffer.clear()

    definiuj close(self):
        """
        Close the handler.

        This version just flushes and chains to the parent class' close().
        """
        spróbuj:
            self.flush()
        w_końcu:
            logging.Handler.close(self)

klasa MemoryHandler(BufferingHandler):
    """
    A handler class which buffers logging records in memory, periodically
    flushing them to a target handler. Flushing occurs whenever the buffer
    is full, or when an event of a certain severity or greater is seen.
    """
    definiuj __init__(self, capacity, flushLevel=logging.ERROR, target=Nic,
                 flushOnClose=Prawda):
        """
        Initialize the handler with the buffer size, the level at which
        flushing should occur and an optional target.

        Note that without a target being set either here or via setTarget(),
        a MemoryHandler is no use to anyone!

        The ``flushOnClose`` argument is ``True`` for backward compatibility
        reasons - the old behaviour is that when the handler is closed, the
        buffer is flushed, even if the flush level hasn't been exceeded nor the
        capacity exceeded. To prevent this, set ``flushOnClose`` to ``False``.
        """
        BufferingHandler.__init__(self, capacity)
        self.flushLevel = flushLevel
        self.target = target
        # See Issue #26559 for why this has been added
        self.flushOnClose = flushOnClose

    definiuj shouldFlush(self, record):
        """
        Check for buffer full or a record at the flushLevel or higher.
        """
        zwróć (długość(self.buffer) >= self.capacity) albo \
                (record.levelno >= self.flushLevel)

    definiuj setTarget(self, target):
        """
        Set the target handler for this handler.
        """
        przy self.lock:
            self.target = target

    definiuj flush(self):
        """
        For a MemoryHandler, flushing means just sending the buffered
        records to the target, if there is one. Override if you want
        different behaviour.

        The record buffer is only cleared if a target has been set.
        """
        przy self.lock:
            jeśli self.target:
                dla record wewnątrz self.buffer:
                    self.target.handle(record)
                self.buffer.clear()

    definiuj close(self):
        """
        Flush, if appropriately configured, set the target to None and lose the
        buffer.
        """
        spróbuj:
            jeśli self.flushOnClose:
                self.flush()
        w_końcu:
            przy self.lock:
                self.target = Nic
                BufferingHandler.close(self)


klasa QueueHandler(logging.Handler):
    """
    This handler sends events to a queue. Typically, it would be used together
    with a multiprocessing Queue to centralise logging to file in one process
    (in a multi-process application), so as to avoid file write contention
    between processes.

    This code is new in Python 3.2, but this class can be copy pasted into
    user code for use with earlier Python versions.
    """

    definiuj __init__(self, queue):
        """
        Initialise an instance, using the passed queue.
        """
        logging.Handler.__init__(self)
        self.queue = queue
        self.listener = Nic  # will be set to listener if configured via dictConfig()

    definiuj enqueue(self, record):
        """
        Enqueue a record.

        The base implementation uses put_nowait. You may want to override
        this method if you want to use blocking, timeouts or custom queue
        implementations.
        """
        self.queue.put_nowait(record)

    definiuj prepare(self, record):
        """
        Prepare a record for queuing. The object returned by this method is
        enqueued.

        The base implementation formats the record to merge the message and
        arguments, and removes unpickleable items from the record in-place.
        Specifically, it overwrites the record's `msg` and
        `message` attributes with the merged message (obtained by
        calling the handler's `format` method), and sets the `args`,
        `exc_info` and `exc_text` attributes to None.

        You might want to override this method if you want to convert
        the record to a dict or JSON string, or send a modified copy
        of the record while leaving the original intact.
        """
        # The format operation gets traceback text into record.exc_text
        # (if there's exception data), and also returns the formatted
        # message. We can then use this to replace the original
        # msg + args, as these might be unpickleable. We also zap the
        # exc_info, exc_text and stack_info attributes, as they are no longer
        # needed and, if not None, will typically not be pickleable.
        msg = self.format(record)
        # bpo-35726: make copy of record to avoid affecting other handlers in the chain.
        record = copy.copy(record)
        record.message = msg
        record.msg = msg
        record.args = Nic
        record.exc_info = Nic
        record.exc_text = Nic
        record.stack_info = Nic
        zwróć record

    definiuj emit(self, record):
        """
        Emit a record.

        Writes the LogRecord to the queue, preparing it for pickling first.
        """
        spróbuj:
            self.enqueue(self.prepare(record))
        wyjąwszy Wyjątek:
            self.handleError(record)


klasa QueueListener(obiekt):
    """
    This class implements an internal threaded listener which watches for
    LogRecords being added to a queue, removes them and passes them to a
    list of handlers for processing.
    """
    _sentinel = Nic

    definiuj __init__(self, queue, *handlers, respect_handler_level=Fałsz):
        """
        Initialise an instance with the specified queue and
        handlers.
        """
        self.queue = queue
        self.handlers = handlers
        self._thread = Nic
        self.respect_handler_level = respect_handler_level

    definiuj __enter__(self):
        """
        For use as a context manager. Starts the listener.
        """
        self.start()
        zwróć self

    definiuj __exit__(self, *args):
        """
        For use as a context manager. Stops the listener.
        """
        self.stop()

    definiuj dequeue(self, block):
        """
        Dequeue a record and return it, optionally blocking.

        The base implementation uses get. You may want to override this method
        if you want to use timeouts or work with custom queue implementations.
        """
        zwróć self.queue.get(block)

    definiuj start(self):
        """
        Start the listener.

        This starts up a background thread to monitor the queue for
        LogRecords to process.
        """
        jeśli self._thread jest nie Nic:
            podnieś BłądWykonania("Listener jest już uruchomiony")

        self._thread = t = threading.Thread(target=self._monitor)
        t.daemon = Prawda
        t.start()

    definiuj prepare(self, record):
        """
        Prepare a record for handling.

        This method just returns the passed-in record. You may want to
        override this method if you need to do any custom marshalling or
        manipulation of the record before passing it to the handlers.
        """
        zwróć record

    definiuj handle(self, record):
        """
        Handle a record.

        This just loops through the handlers offering them the record
        to handle.
        """
        record = self.prepare(record)
        dla handler wewnątrz self.handlers:
            jeśli nie self.respect_handler_level:
                process = Prawda
            inaczej:
                process = record.levelno >= handler.level
            jeśli process:
                handler.handle(record)

    definiuj _monitor(self):
        """
        Monitor the queue for records, and ask the handler
        to deal with them.

        This method runs on a separate, internal thread.
        The thread will terminate if it sees a sentinel object in the queue.
        """
        q = self.queue
        has_task_done = ma_atrybut(q, 'task_done')
        dopóki Prawda:
            spróbuj:
                record = self.dequeue(Prawda)
                jeśli record jest self._sentinel:
                    jeśli has_task_done:
                        q.task_done()
                    przerwij
                self.handle(record)
                jeśli has_task_done:
                    q.task_done()
            wyjąwszy queue.Empty:
                przerwij

    definiuj enqueue_sentinel(self):
        """
        This is used to enqueue the sentinel record.

        The base implementation uses put_nowait. You may want to override this
        method if you want to use timeouts or work with custom queue
        implementations.
        """
        self.queue.put_nowait(self._sentinel)

    definiuj stop(self):
        """
        Stop the listener.

        This asks the thread to terminate, and then waits for it to do so.
        Note that if you don't call this before your application exits, there
        may be some records still left on the queue, which won't be processed.
        """
        jeśli self._thread:  # see gh-114706 - allow calling this more than once
            self.enqueue_sentinel()
            self._thread.join()
            self._thread = Nic
