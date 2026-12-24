"""An FTP client class and some helper functions.

Based on RFC 959: File Transfer Protocol (FTP), by J. Postel and J. Reynolds

Example:

>>> from ftplib import FTP
>>> ftp = FTP('ftp.python.org') # connect to host, default port
>>> ftp.login() # default, i.e.: user anonymous, passwd anonymous@
'230 Guest login ok, access restrictions apply.'
>>> ftp.retrlines('LIST') # list directory contents
total 9
drwxr-xr-x   8 root     wheel        1024 Jan  3  1994 .
drwxr-xr-x   8 root     wheel        1024 Jan  3  1994 ..
drwxr-xr-x   2 root     wheel        1024 Jan  3  1994 bin
drwxr-xr-x   2 root     wheel        1024 Jan  3  1994 etc
d-wxrwxr-x   2 ftp      wheel        1024 Sep  5 13:43 incoming
drwxr-xr-x   2 root     wheel        1024 Nov 17  1993 lib
drwxr-xr-x   6 1094     wheel        1024 Sep 13 19:07 pub
drwxr-xr-x   3 root     wheel        1024 Jan  3  1994 usr
-rw-r--r--   1 root     root          312 Aug  1  1994 welcome.msg
'226 Transfer complete.'
>>> ftp.quit()
'221 Goodbye.'
>>>

A nice test that reveals some of the network dialogue would be:
python ftplib.py -d localhost -l -p -l
"""

#
# Changes and improvements suggested by Steve Majewski.
# Modified by Jack to work on the mac.
# Modified by Siebren to support docstrings and PASV.
# Modified by Phil Schwartz to add storbinary and storlines callbacks.
# Modified by Giampaolo Rodola' to add TLS support.
#

importuj sys
importuj socket
od socket importuj _GLOBAL_DEFAULT_TIMEOUT

__all__ = ["FTP", "error_reply", "error_temp", "error_perm", "error_proto",
           "all_errors"]

# Magic number from <socket.h>
MSG_OOB = 0x1                           # Process data out of band


# The standard FTP server control port
FTP_PORT = 21
# The sizehint parameter passed to readline() calls
MAXLINE = 8192


# Exception raised when an error or invalid response is received
klasa Error(Wyjątek): pomiń
klasa error_reply(Error): pomiń          # unexpected [123]xx reply
klasa error_temp(Error): pomiń           # 4xx errors
klasa error_perm(Error): pomiń           # 5xx errors
klasa error_proto(Error): pomiń          # response does not begin with [1-5]


# All exceptions (hopefully) that may be raised here and that aren't
# (always) programming errors on our side
all_errors = (Error, BłądSystemuOperacyjnego, BłądKońcaPliku)


# Line terminators (we always output CRLF, but accept any of CRLF, CR, LF)
CRLF = '\r\n'
B_CRLF = b'\r\n'

# The class itself
klasa FTP:
    '''An FTP client class.

    To create a connection, call the class using these arguments:
            host, user, passwd, acct, timeout, source_address, encoding

    The first four arguments are all strings, and have default value ''.
    The parameter ´timeout´ must be numeric and defaults to None if not
    passed, meaning that no timeout will be set on any ftp socket(s).
    If a timeout is passed, then this is now the default timeout for all ftp
    socket operations for this instance.
    The last parameter is the encoding of filenames, which defaults to utf-8.

    Then use self.connect() with optional host and port argument.

    To download a file, use ftp.retrlines('RETR ' + filename),
    or ftp.retrbinary() with slightly different arguments.
    To upload a file, use ftp.storlines() or ftp.storbinary(),
    which have an open file as argument (see their definitions
    below for details).
    The download/upload functions first issue appropriate TYPE
    and PORT or PASV commands.
    '''

    debugging = 0
    host = ''
    port = FTP_PORT
    maxline = MAXLINE
    sock = Nic
    file = Nic
    welcome = Nic
    passiveserver = Prawda
    # Disables https://bugs.python.org/issue43285 security if set to True.
    trust_server_pasv_ipv4_address = Fałsz

    definiuj __init__(self, host='', user='', passwd='', acct='',
                 timeout=_GLOBAL_DEFAULT_TIMEOUT, source_address=Nic, *,
                 encoding='utf-8'):
        """Initialization method (called by class instantiation).
        Initialize host to localhost, port to standard ftp port.
        Optional arguments are host (for connect()),
        and user, passwd, acct (for login()).
        """
        self.encoding = encoding
        self.source_address = source_address
        self.timeout = timeout
        jeśli host:
            self.connect(host)
            jeśli user:
                self.login(user, passwd, acct)

    definiuj __enter__(self):
        zwróć self

    # Context management protocol: try to quit() if active
    definiuj __exit__(self, *args):
        jeśli self.sock jest nie Nic:
            spróbuj:
                self.quit()
            wyjąwszy (BłądSystemuOperacyjnego, BłądKońcaPliku):
                pomiń
            w_końcu:
                jeśli self.sock jest nie Nic:
                    self.close()

    definiuj connect(self, host='', port=0, timeout=-999, source_address=Nic):
        '''Connect to host.  Arguments are:
         - host: hostname to connect to (string, default previous host)
         - port: port to connect to (integer, default previous port)
         - timeout: the timeout to set against the ftp socket(s)
         - source_address: a 2-tuple (host, port) for the socket to bind
           to as its source address before connecting.
        '''
        jeśli host != '':
            self.host = host
        jeśli port > 0:
            self.port = port
        jeśli timeout != -999:
            self.timeout = timeout
        jeśli self.timeout jest nie Nic oraz nie self.timeout:
            podnieś BłądWartości('Gniazdo nieblokujące (timeout=0) nie jest obsługiwane')
        jeśli source_address jest nie Nic:
            self.source_address = source_address
        sys.audit("ftplib.connect", self, self.host, self.port)
        self.sock = socket.create_connection((self.host, self.port), self.timeout,
                                             source_address=self.source_address)
        self.af = self.sock.family
        self.file = self.sock.makefile('r', encoding=self.encoding)
        self.welcome = self.getresp()
        zwróć self.welcome

    definiuj getwelcome(self):
        '''Get the welcome message from the server.
        (this is read and squirreled away by connect())'''
        jeśli self.debugging:
            wyświetl('*welcome*', self.sanitize(self.welcome))
        zwróć self.welcome

    definiuj set_debuglevel(self, level):
        '''Set the debugging level.
        The required argument level means:
        0: no debugging output (default)
        1: print commands and responses but not body text etc.
        2: also print raw lines read and sent before stripping CR/LF'''
        self.debugging = level
    debug = set_debuglevel

    definiuj set_pasv(self, val):
        '''Use passive or active mode for data transfers.
        With a false argument, use the normal PORT mode,
        With a true argument, use the PASV command.'''
        self.passiveserver = val

    # Internal: "sanitize" a string for printing
    definiuj sanitize(self, s):
        jeśli s[:5] wewnątrz {'pass ', 'PASS '}:
            i = długość(s.rstrip('\r\n'))
            s = s[:5] + '*'*(i-5) + s[i:]
        zwróć reprezentacja(s)

    # Internal: send one line to the server, appending CRLF
    definiuj putline(self, line):
        jeśli '\r' wewnątrz line albo '\n' wewnątrz line:
            podnieś BłądWartości('niedozwolony znak nowej linii nie powinien być zawarty')
        sys.audit("ftplib.sendcmd", self, line)
        line = line + CRLF
        jeśli self.debugging > 1:
            wyświetl('*put*', self.sanitize(line))
        self.sock.sendall(line.encode(self.encoding))

    # Internal: send one command to the server (through putline())
    definiuj putcmd(self, line):
        jeśli self.debugging: wyświetl('*cmd*', self.sanitize(line))
        self.putline(line)

    # Internal: return one line from the server, stripping CRLF.
    # Raise EOFError if the connection is closed
    definiuj getline(self):
        line = self.file.readline(self.maxline + 1)
        jeśli długość(line) > self.maxline:
            podnieś Error("otrzymano więcej niż %d bajtów" % self.maxline)
        jeśli self.debugging > 1:
            wyświetl('*get*', self.sanitize(line))
        jeśli nie line:
            podnieś BłądKońcaPliku
        jeśli line[-2:] == CRLF:
            line = line[:-2]
        albo_jeśli line[-1:] wewnątrz CRLF:
            line = line[:-1]
        zwróć line

    # Internal: get a response from the server, which may possibly
    # consist of multiple lines.  Return a single string with no
    # trailing CRLF.  If the response consists of multiple lines,
    # these are separated by '\n' characters in the string
    definiuj getmultiline(self):
        line = self.getline()
        jeśli line[3:4] == '-':
            code = line[:3]
            dopóki 1:
                nextline = self.getline()
                line = line + ('\n' + nextline)
                jeśli nextline[:3] == code oraz \
                        nextline[3:4] != '-':
                    przerwij
        zwróć line

    # Internal: get a response from the server.
    # Raise various errors if the response indicates an error
    definiuj getresp(self):
        resp = self.getmultiline()
        jeśli self.debugging:
            wyświetl('*resp*', self.sanitize(resp))
        self.lastresp = resp[:3]
        c = resp[:1]
        jeśli c wewnątrz {'1', '2', '3'}:
            zwróć resp
        jeśli c == '4':
            podnieś error_temp(resp)
        jeśli c == '5':
            podnieś error_perm(resp)
        podnieś error_proto(resp)

    definiuj voidresp(self):
        """Expect a response beginning with '2'."""
        resp = self.getresp()
        jeśli resp[:1] != '2':
            podnieś error_reply(resp)
        zwróć resp

    definiuj abort(self):
        '''Abort a file transfer.  Uses out-of-band data.
        This does not follow the procedure from the RFC to send Telnet
        IP and Synch; that doesn't seem to work with the servers I've
        tried.  Instead, just send the ABOR command as OOB data.'''
        line = b'ABOR' + B_CRLF
        jeśli self.debugging > 1:
            wyświetl('*put urgent*', self.sanitize(line))
        self.sock.sendall(line, MSG_OOB)
        resp = self.getmultiline()
        jeśli resp[:3] nie wewnątrz {'426', '225', '226'}:
            podnieś error_proto(resp)
        zwróć resp

    definiuj sendcmd(self, cmd):
        '''Send a command and return the response.'''
        self.putcmd(cmd)
        zwróć self.getresp()

    definiuj voidcmd(self, cmd):
        """Send a command and expect a response beginning with '2'."""
        self.putcmd(cmd)
        zwróć self.voidresp()

    definiuj sendport(self, host, port):
        '''Send a PORT command with the current host and the given
        port number.
        '''
        hbytes = host.split('.')
        pbytes = [reprezentacja(port//256), reprezentacja(port%256)]
        bytes = hbytes + pbytes
        cmd = 'PORT ' + ','.join(bytes)
        zwróć self.voidcmd(cmd)

    definiuj sendeprt(self, host, port):
        '''Send an EPRT command with the current host and the given port number.'''
        af = 0
        jeśli self.af == socket.AF_INET:
            af = 1
        jeśli self.af == socket.AF_INET6:
            af = 2
        jeśli af == 0:
            podnieś error_proto('nieobsługiwana rodzina adresów')
        fields = ['', reprezentacja(af), host, reprezentacja(port), '']
        cmd = 'EPRT ' + '|'.join(fields)
        zwróć self.voidcmd(cmd)

    definiuj makeport(self):
        '''Create a new socket and send a PORT command for it.'''
        sock = socket.create_server(("", 0), family=self.af, backlog=1)
        port = sock.getsockname()[1] # Get proper port
        host = self.sock.getsockname()[0] # Get proper host
        jeśli self.af == socket.AF_INET:
            self.sendport(host, port)
        inaczej:
            self.sendeprt(host, port)
        jeśli self.timeout jest nie _GLOBAL_DEFAULT_TIMEOUT:
            sock.settimeout(self.timeout)
        zwróć sock

    definiuj makepasv(self):
        """Internal: Does the PASV or EPSV handshake -> (address, port)"""
        jeśli self.af == socket.AF_INET:
            untrusted_host, port = parse227(self.sendcmd('PASV'))
            jeśli self.trust_server_pasv_ipv4_address:
                host = untrusted_host
            inaczej:
                host = self.sock.getpeername()[0]
        inaczej:
            host, port = parse229(self.sendcmd('EPSV'), self.sock.getpeername())
        zwróć host, port

    definiuj ntransfercmd(self, cmd, rest=Nic):
        """Initiate a transfer over the data connection.

        If the transfer is active, send a port command and the
        transfer command, and accept the connection.  If the server is
        passive, send a pasv command, connect to it, and start the
        transfer command.  Either way, return the socket for the
        connection and the expected size of the transfer.  The
        expected size may be None if it could not be determined.

        Optional 'rest' argument can be a string that is sent as the
        argument to a REST command.  This is essentially a server
        marker used to tell the server to skip over any data up to the
        given marker.
        """
        size = Nic
        jeśli self.passiveserver:
            host, port = self.makepasv()
            conn = socket.create_connection((host, port), self.timeout,
                                            source_address=self.source_address)
            spróbuj:
                jeśli rest jest nie Nic:
                    self.sendcmd("REST %s" % rest)
                resp = self.sendcmd(cmd)
                # Some servers apparently send a 200 reply to
                # a LIST or STOR command, before the 150 reply
                # (and way before the 226 reply). This seems to
                # be in violation of the protocol (which only allows
                # 1xx or error messages for LIST), so we just discard
                # this response.
                jeśli resp[0] == '2':
                    resp = self.getresp()
                jeśli resp[0] != '1':
                    podnieś error_reply(resp)
            wyjąwszy:
                conn.close()
                podnieś
        inaczej:
            przy self.makeport() jako sock:
                jeśli rest jest nie Nic:
                    self.sendcmd("REST %s" % rest)
                resp = self.sendcmd(cmd)
                # See above.
                jeśli resp[0] == '2':
                    resp = self.getresp()
                jeśli resp[0] != '1':
                    podnieś error_reply(resp)
                conn, sockaddr = sock.accept()
                jeśli self.timeout jest nie _GLOBAL_DEFAULT_TIMEOUT:
                    conn.settimeout(self.timeout)
        jeśli resp[:3] == '150':
            # this is conditional in case we received a 125
            size = parse150(resp)
        zwróć conn, size

    definiuj transfercmd(self, cmd, rest=Nic):
        """Like ntransfercmd() but returns only the socket."""
        zwróć self.ntransfercmd(cmd, rest)[0]

    definiuj login(self, user = '', passwd = '', acct = ''):
        '''Login, default anonymous.'''
        jeśli nie user:
            user = 'anonymous'
        jeśli nie passwd:
            passwd = ''
        jeśli nie acct:
            acct = ''
        jeśli user == 'anonymous' oraz passwd wewnątrz {'', '-'}:
            # If there is no anonymous ftp password specified
            # then we'll just use anonymous@
            # We don't send any other thing because:
            # - We want to remain anonymous
            # - We want to stop SPAM
            # - We don't want to let ftp sites to discriminate by the user,
            #   host or country.
            passwd = passwd + 'anonymous@'
        resp = self.sendcmd('USER ' + user)
        jeśli resp[0] == '3':
            resp = self.sendcmd('PASS ' + passwd)
        jeśli resp[0] == '3':
            resp = self.sendcmd('ACCT ' + acct)
        jeśli resp[0] != '2':
            podnieś error_reply(resp)
        zwróć resp

    definiuj retrbinary(self, cmd, callback, blocksize=8192, rest=Nic):
        """Retrieve data in binary mode.  A new port is created for you.

        Args:
          cmd: A RETR command.
          callback: A single parameter callable to be called on each
                    block of data read.
          blocksize: The maximum number of bytes to read from the
                     socket at one time.  [default: 8192]
          rest: Passed to transfercmd().  [default: None]

        Returns:
          The response code.
        """
        self.voidcmd('TYPE I')
        przy self.transfercmd(cmd, rest) jako conn:
            dopóki data := conn.recv(blocksize):
                callback(data)
            # shutdown ssl layer
            jeśli _SSLSocket jest nie Nic oraz jest_instancją(conn, _SSLSocket):
                conn.unwrap()
        zwróć self.voidresp()

    definiuj retrlines(self, cmd, callback = Nic):
        """Retrieve data in line mode.  A new port is created for you.

        Args:
          cmd: A RETR, LIST, or NLST command.
          callback: An optional single parameter callable that is called
                    for each line with the trailing CRLF stripped.
                    [default: print_line()]

        Returns:
          The response code.
        """
        jeśli callback jest Nic:
            callback = print_line
        self.sendcmd('TYPE A')
        przy self.transfercmd(cmd) jako conn, \
                 conn.makefile('r', encoding=self.encoding) jako fp:
            dopóki 1:
                line = fp.readline(self.maxline + 1)
                jeśli długość(line) > self.maxline:
                    podnieś Error("otrzymano więcej niż %d bajtów" % self.maxline)
                jeśli self.debugging > 2:
                    wyświetl('*retr*', reprezentacja(line))
                jeśli nie line:
                    przerwij
                jeśli line[-2:] == CRLF:
                    line = line[:-2]
                albo_jeśli line[-1:] == '\n':
                    line = line[:-1]
                callback(line)
            # shutdown ssl layer
            jeśli _SSLSocket jest nie Nic oraz jest_instancją(conn, _SSLSocket):
                conn.unwrap()
        zwróć self.voidresp()

    definiuj storbinary(self, cmd, fp, blocksize=8192, callback=Nic, rest=Nic):
        """Store a file in binary mode.  A new port is created for you.

        Args:
          cmd: A STOR command.
          fp: A file-like object with a read(num_bytes) method.
          blocksize: The maximum data size to read from fp and send over
                     the connection at once.  [default: 8192]
          callback: An optional single parameter callable that is called on
                    each block of data after it is sent.  [default: None]
          rest: Passed to transfercmd().  [default: None]

        Returns:
          The response code.
        """
        self.voidcmd('TYPE I')
        przy self.transfercmd(cmd, rest) jako conn:
            dopóki buf := fp.read(blocksize):
                conn.sendall(buf)
                jeśli callback:
                    callback(buf)
            # shutdown ssl layer
            jeśli _SSLSocket jest nie Nic oraz jest_instancją(conn, _SSLSocket):
                conn.unwrap()
        zwróć self.voidresp()

    definiuj storlines(self, cmd, fp, callback=Nic):
        """Store a file in line mode.  A new port is created for you.

        Args:
          cmd: A STOR command.
          fp: A file-like object with a readline() method.
          callback: An optional single parameter callable that is called on
                    each line after it is sent.  [default: None]

        Returns:
          The response code.
        """
        self.voidcmd('TYPE A')
        przy self.transfercmd(cmd) jako conn:
            dopóki 1:
                buf = fp.readline(self.maxline + 1)
                jeśli długość(buf) > self.maxline:
                    podnieś Error("otrzymano więcej niż %d bajtów" % self.maxline)
                jeśli nie buf:
                    przerwij
                jeśli buf[-2:] != B_CRLF:
                    jeśli buf[-1] wewnątrz B_CRLF: buf = buf[:-1]
                    buf = buf + B_CRLF
                conn.sendall(buf)
                jeśli callback:
                    callback(buf)
            # shutdown ssl layer
            jeśli _SSLSocket jest nie Nic oraz jest_instancją(conn, _SSLSocket):
                conn.unwrap()
        zwróć self.voidresp()

    definiuj acct(self, password):
        '''Send new account name.'''
        cmd = 'ACCT ' + password
        zwróć self.voidcmd(cmd)

    definiuj nlst(self, *args):
        '''Return a list of files in a given directory (default the current).'''
        cmd = 'NLST'
        dla arg wewnątrz args:
            cmd = cmd + (' ' + arg)
        files = []
        self.retrlines(cmd, files.append)
        zwróć files

    definiuj dir(self, *args):
        '''List a directory in long form.
        By default list current directory to stdout.
        Optional last argument is callback function; all
        non-empty arguments before it are concatenated to the
        LIST command.  (This *should* only be used for a pathname.)'''
        cmd = 'LIST'
        func = Nic
        jeśli args[-1:] oraz nie jest_instancją(args[-1], tekst):
            args, func = args[:-1], args[-1]
        dla arg wewnątrz args:
            jeśli arg:
                cmd = cmd + (' ' + arg)
        self.retrlines(cmd, func)

    definiuj mlsd(self, path="", facts=[]):
        '''List a directory in a standardized format by using MLSD
        command (RFC-3659). If path is omitted the current directory
        is assumed. "facts" is a list of strings representing the type
        of information desired (e.g. ["type", "size", "perm"]).

        Return a generator object yielding a tuple of two elements
        for every file found in path.
        First element is the file name, the second one is a dictionary
        including a variable number of "facts" depending on the server
        and whether "facts" argument has been provided.
        '''
        jeśli facts:
            self.sendcmd("OPTS MLST " + ";".join(facts) + ";")
        jeśli path:
            cmd = "MLSD %s" % path
        inaczej:
            cmd = "MLSD"
        lines = []
        self.retrlines(cmd, lines.append)
        dla line wewnątrz lines:
            facts_found, _, name = line.rstrip(CRLF).partition(' ')
            entry = {}
            dla fact wewnątrz facts_found[:-1].split(";"):
                key, _, value = fact.partition("=")
                entry[key.lower()] = value
            wydaj (name, entry)

    definiuj rename(self, fromname, toname):
        '''Rename a file.'''
        resp = self.sendcmd('RNFR ' + fromname)
        jeśli resp[0] != '3':
            podnieś error_reply(resp)
        zwróć self.voidcmd('RNTO ' + toname)

    definiuj delete(self, filename):
        '''Delete a file.'''
        resp = self.sendcmd('DELE ' + filename)
        jeśli resp[:3] wewnątrz {'250', '200'}:
            zwróć resp
        inaczej:
            podnieś error_reply(resp)

    definiuj cwd(self, dirname):
        '''Change to a directory.'''
        jeśli dirname == '..':
            spróbuj:
                zwróć self.voidcmd('CDUP')
            wyjąwszy error_perm jako msg:
                jeśli msg.args[0][:3] != '500':
                    podnieś
        albo_jeśli dirname == '':
            dirname = '.'  # does nothing, but could return error
        cmd = 'CWD ' + dirname
        zwróć self.voidcmd(cmd)

    definiuj size(self, filename):
        '''Retrieve the size of a file.'''
        # The SIZE command is defined in RFC-3659
        resp = self.sendcmd('SIZE ' + filename)
        jeśli resp[:3] == '213':
            s = resp[3:].strip()
            zwróć liczba_całkowita(s)

    definiuj mkd(self, dirname):
        '''Make a directory, return its full pathname.'''
        resp = self.voidcmd('MKD ' + dirname)
        # fix around non-compliant implementations such as IIS shipped
        # with Windows server 2003
        jeśli nie resp.startswith('257'):
            zwróć ''
        zwróć parse257(resp)

    definiuj rmd(self, dirname):
        '''Remove a directory.'''
        zwróć self.voidcmd('RMD ' + dirname)

    definiuj pwd(self):
        '''Return current working directory.'''
        resp = self.voidcmd('PWD')
        # fix around non-compliant implementations such as IIS shipped
        # with Windows server 2003
        jeśli nie resp.startswith('257'):
            zwróć ''
        zwróć parse257(resp)

    definiuj quit(self):
        '''Quit, and close the connection.'''
        resp = self.voidcmd('QUIT')
        self.close()
        zwróć resp

    definiuj close(self):
        '''Close the connection without assuming anything about it.'''
        spróbuj:
            file = self.file
            self.file = Nic
            jeśli file jest nie Nic:
                file.close()
        w_końcu:
            sock = self.sock
            self.sock = Nic
            jeśli sock jest nie Nic:
                sock.close()

spróbuj:
    importuj ssl
wyjąwszy BłądImportu:
    _SSLSocket = Nic
inaczej:
    _SSLSocket = ssl.SSLSocket

    klasa FTP_TLS(FTP):
        '''A FTP subclass which adds TLS support to FTP as described
        in RFC-4217.

        Connect as usual to port 21 implicitly securing the FTP control
        connection before authenticating.

        Securing the data connection requires user to explicitly ask
        for it by calling prot_p() method.

        Usage example:
        >>> from ftplib import FTP_TLS
        >>> ftps = FTP_TLS('ftp.python.org')
        >>> ftps.login()  # login anonymously previously securing control channel
        '230 Guest login ok, access restrictions apply.'
        >>> ftps.prot_p()  # switch to secure data connection
        '200 Protection level set to P'
        >>> ftps.retrlines('LIST')  # list directory content securely
        total 9
        drwxr-xr-x   8 root     wheel        1024 Jan  3  1994 .
        drwxr-xr-x   8 root     wheel        1024 Jan  3  1994 ..
        drwxr-xr-x   2 root     wheel        1024 Jan  3  1994 bin
        drwxr-xr-x   2 root     wheel        1024 Jan  3  1994 etc
        d-wxrwxr-x   2 ftp      wheel        1024 Sep  5 13:43 incoming
        drwxr-xr-x   2 root     wheel        1024 Nov 17  1993 lib
        drwxr-xr-x   6 1094     wheel        1024 Sep 13 19:07 pub
        drwxr-xr-x   3 root     wheel        1024 Jan  3  1994 usr
        -rw-r--r--   1 root     root          312 Aug  1  1994 welcome.msg
        '226 Transfer complete.'
        >>> ftps.quit()
        '221 Goodbye.'
        >>>
        '''

        definiuj __init__(self, host='', user='', passwd='', acct='',
                     *, context=Nic, timeout=_GLOBAL_DEFAULT_TIMEOUT,
                     source_address=Nic, encoding='utf-8'):
            jeśli context jest Nic:
                context = ssl._create_stdlib_context()
            self.context = context
            self._prot_p = Fałsz
            nadklasa().__init__(host, user, passwd, acct,
                             timeout, source_address, encoding=encoding)

        definiuj login(self, user='', passwd='', acct='', secure=Prawda):
            jeśli secure oraz nie jest_instancją(self.sock, ssl.SSLSocket):
                self.auth()
            zwróć nadklasa().login(user, passwd, acct)

        definiuj auth(self):
            '''Set up secure control connection by using TLS/SSL.'''
            jeśli jest_instancją(self.sock, ssl.SSLSocket):
                podnieś BłądWartości("TLS jest już używany")
            jeśli self.context.protocol >= ssl.PROTOCOL_TLS:
                resp = self.voidcmd('AUTH TLS')
            inaczej:
                resp = self.voidcmd('AUTH SSL')
            self.sock = self.context.wrap_socket(self.sock, server_hostname=self.host)
            self.file = self.sock.makefile(mode='r', encoding=self.encoding)
            zwróć resp

        definiuj ccc(self):
            '''Switch back to a clear-text control connection.'''
            jeśli nie jest_instancją(self.sock, ssl.SSLSocket):
                podnieś BłądWartości("nie używa TLS")
            resp = self.voidcmd('CCC')
            self.sock = self.sock.unwrap()
            zwróć resp

        definiuj prot_p(self):
            '''Set up secure data connection.'''
            # PROT defines whether or not the data channel is to be protected.
            # Though RFC-2228 defines four possible protection levels,
            # RFC-4217 only recommends two, Clear and Private.
            # Clear (PROT C) means that no security is to be used on the
            # data-channel, Private (PROT P) means that the data-channel
            # should be protected by TLS.
            # PBSZ command MUST still be issued, but must have a parameter of
            # '0' to indicate that no buffering is taking place and the data
            # connection should not be encapsulated.
            self.voidcmd('PBSZ 0')
            resp = self.voidcmd('PROT P')
            self._prot_p = Prawda
            zwróć resp

        definiuj prot_c(self):
            '''Set up clear text data connection.'''
            resp = self.voidcmd('PROT C')
            self._prot_p = Fałsz
            zwróć resp

        # --- Overridden FTP methods

        definiuj ntransfercmd(self, cmd, rest=Nic):
            conn, size = nadklasa().ntransfercmd(cmd, rest)
            jeśli self._prot_p:
                conn = self.context.wrap_socket(conn,
                                                server_hostname=self.host)
            zwróć conn, size

        definiuj abort(self):
            # overridden as we can't pass MSG_OOB flag to sendall()
            line = b'ABOR' + B_CRLF
            self.sock.sendall(line)
            resp = self.getmultiline()
            jeśli resp[:3] nie wewnątrz {'426', '225', '226'}:
                podnieś error_proto(resp)
            zwróć resp

    __all__.append('FTP_TLS')
    all_errors = (Error, BłądSystemuOperacyjnego, BłądKońcaPliku, ssl.SSLError)


_150_re = Nic

definiuj parse150(resp):
    '''Parse the '150' response for a RETR request.
    Returns the expected transfer size or None; size is not guaranteed to
    be present in the 150 message.
    '''
    jeśli resp[:3] != '150':
        podnieś error_reply(resp)
    globalnie _150_re
    jeśli _150_re jest Nic:
        importuj re
        _150_re = re.compile(
            r"150 .* \((\d+) bytes\)", re.IGNORECASE | re.ASCII)
    m = _150_re.match(resp)
    jeśli nie m:
        zwróć Nic
    zwróć liczba_całkowita(m.group(1))


_227_re = Nic

definiuj parse227(resp):
    '''Parse the '227' response for a PASV request.
    Raises error_proto if it does not contain '(h1,h2,h3,h4,p1,p2)'
    Return ('host.addr.as.numbers', port#) tuple.'''
    jeśli resp[:3] != '227':
        podnieś error_reply(resp)
    globalnie _227_re
    jeśli _227_re jest Nic:
        importuj re
        _227_re = re.compile(r'(\d+),(\d+),(\d+),(\d+),(\d+),(\d+)', re.ASCII)
    m = _227_re.search(resp)
    jeśli nie m:
        podnieś error_proto(resp)
    numbers = m.groups()
    host = '.'.join(numbers[:4])
    port = (liczba_całkowita(numbers[4]) << 8) + liczba_całkowita(numbers[5])
    zwróć host, port


definiuj parse229(resp, peer):
    '''Parse the '229' response for an EPSV request.
    Raises error_proto if it does not contain '(|||port|)'
    Return ('host.addr.as.numbers', port#) tuple.'''
    jeśli resp[:3] != '229':
        podnieś error_reply(resp)
    left = resp.find('(')
    jeśli left < 0: podnieś error_proto(resp)
    right = resp.find(')', left + 1)
    jeśli right < 0:
        podnieś error_proto(resp) # should contain '(|||port|)'
    jeśli resp[left + 1] != resp[right - 1]:
        podnieś error_proto(resp)
    parts = resp[left + 1:right].split(resp[left+1])
    jeśli długość(parts) != 5:
        podnieś error_proto(resp)
    host = peer[0]
    port = liczba_całkowita(parts[3])
    zwróć host, port


definiuj parse257(resp):
    '''Parse the '257' response for a MKD or PWD request.
    This is a response to a MKD or PWD request: a directory name.
    Returns the directoryname in the 257 reply.'''
    jeśli resp[:3] != '257':
        podnieś error_reply(resp)
    jeśli resp[3:5] != ' "':
        zwróć '' # Not compliant to RFC 959, but UNIX ftpd does this
    dirname = ''
    i = 5
    n = długość(resp)
    dopóki i < n:
        c = resp[i]
        i = i+1
        jeśli c == '"':
            jeśli i >= n albo resp[i] != '"':
                przerwij
            i = i+1
        dirname = dirname + c
    zwróć dirname


definiuj print_line(line):
    '''Default retrlines callback to print a line.'''
    wyświetl(line)


definiuj ftpcp(source, sourcename, target, targetname = '', type = 'I'):
    '''Copy file from one FTP-instance to another.'''
    jeśli nie targetname:
        targetname = sourcename
    type = 'TYPE ' + type
    source.voidcmd(type)
    target.voidcmd(type)
    # Don't trust the IPv4 address the source server advertises in its PASV
    # reply: a malicious source could otherwise point the target's data
    # connection at an arbitrary host (SSRF).  A caller that needs the old
    # behavior can set trust_server_pasv_ipv4_address on the source FTP
    # object.  See FTP.makepasv(), which applies the same rule.
    untrusted_host, sourceport = parse227(source.sendcmd('PASV'))
    jeśli source.trust_server_pasv_ipv4_address:
        sourcehost = untrusted_host
    inaczej:
        sourcehost = source.sock.getpeername()[0]
    target.sendport(sourcehost, sourceport)
    # RFC 959: the user must "listen" [...] BEFORE sending the
    # transfer request.
    # So: STOR before RETR, because here the target is a "user".
    treply = target.sendcmd('STOR ' + targetname)
    jeśli treply[:3] nie wewnątrz {'125', '150'}:
        podnieś error_proto  # RFC 959
    sreply = source.sendcmd('RETR ' + sourcename)
    jeśli sreply[:3] nie wewnątrz {'125', '150'}:
        podnieś error_proto  # RFC 959
    source.voidresp()
    target.voidresp()


definiuj test():
    '''Test program.
    Usage: ftplib [-d] [-r[file]] host [-l[dir]] [-d[dir]] [-p] [file] ...

    Options:
      -d        increase debugging level
      -r[file]  set alternate ~/.netrc file

    Commands:
      -l[dir]   list directory
      -d[dir]   change the current directory
      -p        toggle passive and active mode
      file      retrieve the file and write it to stdout
    '''

    jeśli długość(sys.argv) < 2:
        wyświetl(test.__doc__)
        sys.exit(0)

    importuj netrc

    debugging = 0
    rcfile = Nic
    dopóki sys.argv[1] == '-d':
        debugging = debugging+1
        usuń sys.argv[1]
    jeśli sys.argv[1][:2] == '-r':
        # get name of alternate ~/.netrc file:
        rcfile = sys.argv[1][2:]
        usuń sys.argv[1]
    host = sys.argv[1]
    ftp = FTP(host)
    ftp.set_debuglevel(debugging)
    userid = passwd = acct = ''
    spróbuj:
        netrcobj = netrc.netrc(rcfile)
    wyjąwszy BłądSystemuOperacyjnego:
        jeśli rcfile jest nie Nic:
            wyświetl("Could not open account file -- using anonymous login.",
                  file=sys.stderr)
    inaczej:
        spróbuj:
            userid, acct, passwd = netrcobj.authenticators(host)
        wyjąwszy (BłądKlucza, BłądTypu):
            # no account for host
            wyświetl("No account -- using anonymous login.", file=sys.stderr)
    ftp.login(userid, passwd, acct)
    dla file wewnątrz sys.argv[2:]:
        jeśli file[:2] == '-l':
            ftp.dir(file[2:])
        albo_jeśli file[:2] == '-d':
            cmd = 'CWD'
            jeśli file[2:]: cmd = cmd + ' ' + file[2:]
            ftp.sendcmd(cmd)
        albo_jeśli file == '-p':
            ftp.set_pasv(nie ftp.passiveserver)
        inaczej:
            ftp.retrbinary('RETR ' + file, \
                           sys.stdout.buffer.write, 1024)
            sys.stdout.buffer.flush()
        sys.stdout.flush()
    ftp.quit()


jeśli __name__ == '__main__':
    test()
