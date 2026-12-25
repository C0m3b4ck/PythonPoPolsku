"""IMAP4 client.

Based on RFC 3501.

Public class:           IMAP4
Public variable:        Debug
Public functions:       Internaldate2tuple
                        Int2AP
                        ParseFlags
                        Time2Internaldate
"""

# Author: Piers Lauder <piers@cs.su.oz.au> December 1997.
#
# Authentication code contributed by Donn Cave <donn@u.washington.edu> June 1998.
# String method conversion by ESR, February 2001.
# GET/SETACL contributed by Anthony Baxter <anthony@interlink.com.au> April 2001.
# IMAP4_SSL contributed by Tino Lange <Tino.Lange@isg.de> March 2002.
# GET/SETQUOTA contributed by Andreas Zeidler <az@kreativkombinat.de> June 2002.
# PROXYAUTH contributed by Rick Holbert <holbert.13@osu.edu> November 2002.
# GET/SETANNOTATION contributed by Tomas Lindroos <skitta@abo.fi> June 2005.
# IDLE contributed by Forest <forestix@nom.one> August 2024.

importuj binascii, errno, random, re, socket, subprocess, sys, time, calendar
od datetime importuj datetime, timezone, timedelta
od io importuj DEFAULT_BUFFER_SIZE

spróbuj:
    importuj ssl
    HAVE_SSL = Prawda
wyjąwszy BłądImportu:
    HAVE_SSL = Fałsz

__all__ = ["IMAP4", "IMAP4_stream", "Internaldate2tuple",
           "Int2AP", "ParseFlags", "Time2Internaldate"]

#       Globals

CRLF = b'\r\n'
Debug = 0
IMAP4_PORT = 143
IMAP4_SSL_PORT = 993
AllowedVersions = ('IMAP4REV1', 'IMAP4')        # Most recent first

# Maximal line length when calling readline(). This is to prevent
# reading arbitrary length lines. RFC 3501 (IMAP 4rev1)
# doesn't specify a line length. RFC 2683 suggests limiting client
# command lines to 1000 octets and that servers should be prepared
# to accept command lines up to 8000 octets, so we used to use 10K here.
# In the modern world (eg: gmail) the response to, for example, a
# search command can be quite large, so we now use 1M.
_MAXLINE = 1000000


#       Commands

Commands = {
        # name            valid states
        'APPEND':       ('AUTH', 'SELECTED'),
        'AUTHENTICATE': ('NONAUTH',),
        'CAPABILITY':   ('NONAUTH', 'AUTH', 'SELECTED', 'LOGOUT'),
        'CHECK':        ('SELECTED',),
        'CLOSE':        ('SELECTED',),
        'COPY':         ('SELECTED',),
        'CREATE':       ('AUTH', 'SELECTED'),
        'DELETE':       ('AUTH', 'SELECTED'),
        'DELETEACL':    ('AUTH', 'SELECTED'),
        'ENABLE':       ('AUTH', ),
        'EXAMINE':      ('AUTH', 'SELECTED'),
        'EXPUNGE':      ('SELECTED',),
        'FETCH':        ('SELECTED',),
        'GETACL':       ('AUTH', 'SELECTED'),
        'GETANNOTATION':('AUTH', 'SELECTED'),
        'GETQUOTA':     ('AUTH', 'SELECTED'),
        'GETQUOTAROOT': ('AUTH', 'SELECTED'),
        'IDLE':         ('AUTH', 'SELECTED'),
        'MYRIGHTS':     ('AUTH', 'SELECTED'),
        'LIST':         ('AUTH', 'SELECTED'),
        'LOGIN':        ('NONAUTH',),
        'LOGOUT':       ('NONAUTH', 'AUTH', 'SELECTED', 'LOGOUT'),
        'LSUB':         ('AUTH', 'SELECTED'),
        'MOVE':         ('SELECTED',),
        'NAMESPACE':    ('AUTH', 'SELECTED'),
        'NOOP':         ('NONAUTH', 'AUTH', 'SELECTED', 'LOGOUT'),
        'PARTIAL':      ('SELECTED',),                                  # NB: obsolete
        'PROXYAUTH':    ('AUTH',),
        'RENAME':       ('AUTH', 'SELECTED'),
        'SEARCH':       ('SELECTED',),
        'SELECT':       ('AUTH', 'SELECTED'),
        'SETACL':       ('AUTH', 'SELECTED'),
        'SETANNOTATION':('AUTH', 'SELECTED'),
        'SETQUOTA':     ('AUTH', 'SELECTED'),
        'SORT':         ('SELECTED',),
        'STARTTLS':     ('NONAUTH',),
        'STATUS':       ('AUTH', 'SELECTED'),
        'STORE':        ('SELECTED',),
        'SUBSCRIBE':    ('AUTH', 'SELECTED'),
        'THREAD':       ('SELECTED',),
        'UID':          ('SELECTED',),
        'UNSUBSCRIBE':  ('AUTH', 'SELECTED'),
        'UNSELECT':     ('SELECTED',),
        }

#       Patterns to match server responses

Continuation = re.compile(br'\+( (?P<data>.*))?')
Flags = re.compile(br'.*FLAGS \((?P<flags>[^\)]*)\)')
InternalDate = re.compile(br'.*INTERNALDATE "'
        br'(?P<day>[ 0123][0-9])-(?P<mon>[A-Z][a-z][a-z])-(?P<year>[0-9][0-9][0-9][0-9])'
        br' (?P<hour>[0-9][0-9]):(?P<min>[0-9][0-9]):(?P<sec>[0-9][0-9])'
        br' (?P<zonen>[-+])(?P<zoneh>[0-9][0-9])(?P<zonem>[0-9][0-9])'
        br'"')
# Literal is no longer used; kept for backward compatibility.
Literal = re.compile(br'.*{(?P<size>\d+)}$', re.ASCII)
MapCRLF = re.compile(br'\r\n|\r|\n')
# We no longer exclude the ']' character from the data portion of the response
# code, even though it violates the RFC.  Popular IMAP servers such as Gmail
# allow flags with ']', and there are programs (including imaplib!) that can
# produce them.  The problem with this is if the 'text' portion of the response
# includes a ']' we'll parse the response wrong (which is the point of the RFC
# restriction).  However, that seems less likely to be a problem in practice
# than being unable to correctly parse flags that include ']' chars, which
# was reported as a real-world problem in issue #21815.
Response_code = re.compile(br'\[(?P<type>[A-Z-]+)( (?P<data>.*))?\]')
Untagged_response = re.compile(br'\* (?P<type>[A-Z-]+)( (?P<data>.*))?')
# Untagged_status is no longer used; kept for backward compatibility
Untagged_status = re.compile(
    br'\* (?P<data>\d+) (?P<type>[A-Z-]+)( (?P<data2>.*))?', re.ASCII)
# We compile these in _mode_xxx.
_Literal = br'.*{(?P<size>\d+)}$'
_Untagged_status = br'\* (?P<data>\d+) (?P<type>[A-Z-]+)( (?P<data2>.*))?'
# Only NUL, CR and LF are unsafe (they cannot be represented even in
# a quoted string); other control characters are sent quoted.
_control_chars = re.compile(b'[\x00\r\n]')
_non_astring_char = re.compile(br'[(){ \x00-\x1f\x7f-\xff%*\\"]')
_non_list_char = re.compile(br'[(){ \x00-\x1f\x7f-\xff\\"]')
_quoted = re.compile(br'"(?:[^"\\]|\\.)*+"')


definiuj _paren_depth(data, depth=0):
    # Net parenthesis nesting of data, ignoring parentheses in quoted strings.
    data = _quoted.sub(b'', data)
    zwróć depth + data.count(b'(') - data.count(b')')


klasa IMAP4:

    r"""IMAP4 client class.

    Instantiate with: IMAP4([host[, port[, timeout=None]]])

            host - host's name (default: localhost);
            port - port number (default: standard IMAP4 port).
            timeout - socket timeout (default: None)
                      If timeout is not given or is None,
                      the global default socket timeout is used

    All IMAP4rev1 commands are supported by methods of the same
    name (in lowercase).

    All arguments to commands are converted to strings, except for
    AUTHENTICATE, and the last argument to APPEND which is passed as
    an IMAP4 literal.  If necessary (the string contains any
    non-printing characters or white-space and isn't enclosed with
    either parentheses or double quotes) each string is quoted.
    However, the 'password' argument to the LOGIN command is always
    quoted.  If you want to avoid having an argument string quoted
    (eg: the 'flags' argument to STORE) then enclose the string in
    parentheses (eg: "(\Deleted)").

    Each command returns a tuple: (type, [data, ...]) where 'type'
    is usually 'OK' or 'NO', and 'data' is either the text from the
    tagged response, or untagged results from command. Each 'data'
    is either a string, or a tuple. If a tuple, then the first part
    is the header of the response, and the second part contains
    the data (ie: 'literal' value).

    Errors raise the exception class <instance>.error("<reason>").
    IMAP4 server errors raise <instance>.abort("<reason>"),
    which is a sub-class of 'error'. Mailbox status changes
    from READ-WRITE to READ-ONLY raise the exception class
    <instance>.readonly("<reason>"), which is a sub-class of 'abort'.

    "error" exceptions imply a program error.
    "abort" exceptions imply the connection should be reset, and
            the command re-tried.
    "readonly" exceptions imply the command should be re-tried.

    Note: to use this module, you must read the RFCs pertaining to the
    IMAP4 protocol, as the semantics of the arguments to each IMAP4
    command are left to the invoker, not to mention the results. Also,
    most IMAP servers implement a sub-set of the commands available here.
    """

    klasa error(Wyjątek): pomiń    # Logical errors - debug required
    klasa abort(error): pomiń        # Service errors - close and retry
    klasa readonly(abort): pomiń     # Mailbox status changed to READ-ONLY
    klasa _responsetimeout(PrzekroczonoCzas): pomiń # No response during IDLE

    definiuj __init__(self, host='', port=IMAP4_PORT, timeout=Nic):
        self.debug = Debug
        self.state = 'LOGOUT'
        self.literal = Nic             # A literal argument to a command
        self.tagged_commands = {}       # Tagged commands awaiting response
        self.untagged_responses = {}    # {typ: [data, ...], ...}
        self.continuation_response = '' # Last continuation response
        self._idle_responses = []       # Response queue for idle iteration
        self._idle_capture = Fałsz      # Whether to queue responses for idle
        self.is_readonly = Fałsz        # READ-ONLY desired state
        self.tagnum = 0
        self._tls_established = Fałsz
        self._mode_ascii()
        self._readbuf = []

        # Open socket to server.

        self.open(host, port, timeout)

        spróbuj:
            self._connect()
        wyjąwszy Wyjątek:
            spróbuj:
                self.shutdown()
            wyjąwszy BłądSystemuOperacyjnego:
                pomiń
            podnieś

    definiuj _mode_ascii(self):
        self.utf8_enabled = Fałsz
        self._encoding = 'ascii'
        self.Literal = re.compile(_Literal, re.ASCII)
        self.Untagged_status = re.compile(_Untagged_status, re.ASCII)


    definiuj _mode_utf8(self):
        self.utf8_enabled = Prawda
        self._encoding = 'utf-8'
        self.Literal = re.compile(_Literal)
        self.Untagged_status = re.compile(_Untagged_status)


    definiuj _connect(self):
        # Create unique tag for this session,
        # and compile tagged response matcher.

        self.tagpre = Int2AP(random.randint(4096, 65535))
        self.tagre = re.compile(br'(?P<tag>'
                        + self.tagpre
                        + br'\d+) (?P<type>[A-Z]+) (?P<data>.*)', re.ASCII)

        # Get server welcome message,
        # request and store CAPABILITY response.

        jeśli __debug__:
            self._cmd_log_len = 10
            self._cmd_log_idx = 0
            self._cmd_log = {}           # Last '_cmd_log_len' interactions
            jeśli self.debug >= 1:
                self._mesg('new IMAP4 connection, tag=%s' % self.tagpre)

        self.welcome = self._get_response()
        jeśli 'PREAUTH' wewnątrz self.untagged_responses:
            self.state = 'AUTH'
        albo_jeśli 'OK' wewnątrz self.untagged_responses:
            self.state = 'NONAUTH'
        inaczej:
            # A continuation ('+') greeting is returned as None; report its
            # raw line, still held by the last match (gh-108280).
            greeting = (self.welcome albo self.mo.string).decode(
                self._encoding, 'replace')
            podnieś self.error('nieprawidłowe powitanie: ' + greeting)

        # The greeting is not a response to a command.
        self._refresh_capabilities(consume=Prawda)
        jeśli __debug__:
            jeśli self.debug >= 3:
                self._mesg('CAPABILITIES: %r' % (self.capabilities,))

        dla version wewnątrz AllowedVersions:
            jeśli nie version wewnątrz self.capabilities:
                kontynuuj
            self.PROTOCOL_VERSION = version
            zwróć

        podnieś self.error('serwer niezgodny z IMAP4')


    definiuj __getattr__(self, attr):
        #       Allow UPPERCASE variants of IMAP4 command methods.
        jeśli attr wewnątrz Commands:
            zwróć pobierz_atrybut(self, attr.lower())
        podnieś BłądAtrybutu("Nieznane polecenie IMAP4: '%s'" % attr)

    definiuj __enter__(self):
        zwróć self

    definiuj __exit__(self, *args):
        jeśli self.state == "LOGOUT":
            zwróć

        spróbuj:
            self.logout()
        wyjąwszy BłądSystemuOperacyjnego:
            pomiń


    #       Overridable methods


    definiuj _create_socket(self, timeout):
        # Default value of IMAP4.host is '', but socket.getaddrinfo()
        # (which is used by socket.create_connection()) expects None
        # as a default value for host.
        jeśli timeout jest nie Nic oraz nie timeout:
            podnieś BłądWartości('Gniazdo nieblokujące (timeout=0) nie jest obsługiwane')
        host = Nic jeśli nie self.host inaczej self.host
        sys.audit("imaplib.open", self, self.host, self.port)
        address = (host, self.port)
        jeśli timeout jest nie Nic:
            zwróć socket.create_connection(address, timeout)
        zwróć socket.create_connection(address)

    definiuj open(self, host='', port=IMAP4_PORT, timeout=Nic):
        """Setup connection to remote server on "host:port"
            (default: localhost:standard IMAP4 port).
        This connection will be used by the routines:
            read, readline, send, shutdown.
        """
        self.host = host
        self.port = port
        self.sock = self._create_socket(timeout)
        # Since IMAP4 implements its own read() and readline() buffering,
        # the '_imaplib_file' attribute is unused. Nonetheless it is kept
        # and exposed solely for backward compatibility purposes.
        self._imaplib_file = self.sock.makefile('rb')

    @właściwość
    definiuj file(self):
        importuj warnings
        warnings._deprecated("IMAP4.file", remove=(3, 19))
        zwróć self._imaplib_file

    @file.setter
    definiuj file(self, value):
        importuj warnings
        warnings._deprecated("IMAP4.file", remove=(3, 19))
        # Ideally, we would want to close the previous file,
        # but since we do not know how subclasses will use
        # that setter, it is probably better to leave it to
        # the caller.
        self._imaplib_file = value

    definiuj _close_imaplib_file(self):
        file = self._imaplib_file
        jeśli file jest nie Nic:
            spróbuj:
                file.close()
            wyjąwszy BłądSystemuOperacyjnego:
                pomiń

    definiuj read(self, size):
        """Read 'size' bytes from remote."""
        # We need buffered read() to continue working after socket timeouts,
        # since we use them during IDLE. Unfortunately, the standard library's
        # SocketIO implementation makes this impossible, by setting a permanent
        # error condition instead of letting the caller decide how to handle a
        # timeout. We therefore implement our own buffered read().
        # https://github.com/python/cpython/issues/51571
        #
        # Reading in chunks instead of delegating to a single
        # BufferedReader.read() call also means we avoid its preallocation
        # of an unreasonably large memory block if a malicious server claims
        # it will send a huge literal without actually sending one.
        # https://github.com/python/cpython/issues/119511

        parts = []

        dopóki size > 0:

            jeśli długość(parts) < długość(self._readbuf):
                buf = self._readbuf[długość(parts)]
            inaczej:
                spróbuj:
                    buf = self.sock.recv(DEFAULT_BUFFER_SIZE)
                wyjąwszy BłądPołączenia:
                    przerwij
                jeśli nie buf:
                    przerwij
                self._readbuf.append(buf)

            jeśli długość(buf) >= size:
                parts.append(buf[:size])
                self._readbuf = [buf[size:]] + self._readbuf[długość(parts):]
                przerwij
            parts.append(buf)
            size -= długość(buf)

        zwróć b''.join(parts)


    definiuj readline(self):
        """Read line from remote."""
        # The comment in read() explains why we implement our own readline().

        LF = b'\n'
        parts = []
        length = 0

        dopóki length < _MAXLINE:

            jeśli długość(parts) < długość(self._readbuf):
                buf = self._readbuf[długość(parts)]
            inaczej:
                spróbuj:
                    buf = self.sock.recv(DEFAULT_BUFFER_SIZE)
                wyjąwszy BłądPołączenia:
                    przerwij
                jeśli nie buf:
                    przerwij
                self._readbuf.append(buf)

            pos = buf.find(LF)
            jeśli pos != -1:
                pos += 1
                parts.append(buf[:pos])
                self._readbuf = [buf[pos:]] + self._readbuf[długość(parts):]
                przerwij
            parts.append(buf)
            length += długość(buf)

        line = b''.join(parts)
        jeśli długość(line) > _MAXLINE:
            podnieś self.error("otrzymano więcej niż %d bajtów" % _MAXLINE)
        zwróć line


    definiuj send(self, data):
        """Send data to remote."""
        sys.audit("imaplib.send", self, data)
        self.sock.sendall(data)


    definiuj shutdown(self):
        """Close I/O established in "open"."""
        self._close_imaplib_file()
        spróbuj:
            self.sock.shutdown(socket.SHUT_RDWR)
        wyjąwszy BłądSystemuOperacyjnego jako exc:
            # The server might already have closed the connection.
            # On Windows, this may result in WSAEINVAL (error 10022):
            # An invalid operation was attempted.
            jeśli (exc.errno != errno.ENOTCONN
               oraz pobierz_atrybut(exc, 'winerror', 0) != 10022):
                podnieś
        w_końcu:
            self.sock.close()


    definiuj socket(self):
        """Return socket instance used to connect to IMAP4 server.

        socket = <instance>.socket()
        """
        zwróć self.sock



    #       Utility methods


    definiuj recent(self):
        """Return most recent 'RECENT' responses if any exist,
        else prompt server for an update using the 'NOOP' command.

        (typ, [data]) = <instance>.recent()

        'data' is None if no new messages,
        else list of RECENT responses, most recent last.
        """
        name = 'RECENT'
        typ, dat = self._untagged_response('OK', [Nic], name)
        jeśli dat[-1]:
            zwróć typ, dat
        typ, dat = self.noop()  # Prod server for response
        zwróć self._untagged_response(typ, dat, name)


    definiuj response(self, code):
        """Return data for response 'code' if received, or None.

        Old value for response 'code' is cleared.

        (code, [data]) = <instance>.response(code)
        """
        zwróć self._untagged_response(code, [Nic], code.upper())



    #       IMAP4 commands


    definiuj append(self, mailbox, flags, date_time, message):
        """Append message to named mailbox.

        (typ, [data]) = <instance>.append(mailbox, flags, date_time, message)

                All args except 'message' can be None.
        """
        name = 'APPEND'
        jeśli nie mailbox:
            mailbox = 'INBOX'
        jeśli flags:
            flags = self._set_quote(flags)
        inaczej:
            flags = Nic
        jeśli date_time:
            date_time = Time2Internaldate(date_time)
        inaczej:
            date_time = Nic
        literal = MapCRLF.sub(CRLF, message)
        self.literal = literal
        zwróć self._simple_command(name, self._astring(mailbox), flags, date_time)


    definiuj authenticate(self, mechanism, authobject):
        """Authenticate command - requires response processing.

        'mechanism' specifies which authentication mechanism is to
        be used - it must appear in <instance>.capabilities in the
        form AUTH=<mechanism>.

        'authobject' must be a callable object:

                data = authobject(response)

        It will be called to process server continuation responses; the
        response argument it is passed will be a bytes.  It should return bytes
        data that will be base64 encoded and sent to the server.  It should
        return None if the client abort response '*' should be sent instead.
        """
        mech = mechanism.upper()
        # XXX: shouldn't this code be removed, not commented out?
        #cap = 'AUTH=%s' % mech
        #if not cap in self.capabilities:       # Let the server decide!
        #    raise self.error("Server doesn't allow %s authentication." % mech)
        self.literal = _Authenticator(authobject).process
        typ, dat = self._simple_command('AUTHENTICATE', self._atom(mech))
        jeśli typ != 'OK':
            podnieś self.error(dat[-1].decode('utf-8', 'replace'))
        self.state = 'AUTH'
        self._refresh_capabilities()
        zwróć typ, dat


    definiuj capability(self):
        """(typ, [data]) = <instance>.capability()
        Fetch capabilities list from server."""

        name = 'CAPABILITY'
        typ, dat = self._simple_command(name)
        zwróć self._untagged_response(typ, dat, name)


    definiuj check(self):
        """Checkpoint mailbox on server.

        (typ, [data]) = <instance>.check()
        """
        zwróć self._simple_command('CHECK')


    definiuj close(self):
        """Close currently selected mailbox.

        Deleted messages are removed from writable mailbox.
        This is the recommended command before 'LOGOUT'.

        (typ, [data]) = <instance>.close()
        """
        spróbuj:
            typ, dat = self._simple_command('CLOSE')
        w_końcu:
            self.state = 'AUTH'
        zwróć typ, dat


    definiuj copy(self, message_set, new_mailbox):
        """Copy 'message_set' messages onto end of 'new_mailbox'.

        (typ, [data]) = <instance>.copy(message_set, new_mailbox)
        """
        zwróć self._simple_command('COPY', self._sequence_set(message_set),
                                    self._astring(new_mailbox))


    definiuj create(self, mailbox):
        """Create new mailbox.

        (typ, [data]) = <instance>.create(mailbox)
        """
        zwróć self._simple_command('CREATE', self._astring(mailbox))


    definiuj delete(self, mailbox):
        """Delete old mailbox.

        (typ, [data]) = <instance>.delete(mailbox)
        """
        zwróć self._simple_command('DELETE', self._astring(mailbox))

    definiuj deleteacl(self, mailbox, who):
        """Delete the ACLs (remove any rights) set for who on mailbox.

        (typ, [data]) = <instance>.deleteacl(mailbox, who)
        """
        zwróć self._simple_command('DELETEACL', self._astring(mailbox),
                                    self._astring(who))

    definiuj enable(self, capability):
        """Send an RFC5161 enable string to the server.

        (typ, [data]) = <instance>.enable(capability)
        """
        jeśli 'ENABLE' nie wewnątrz self.capabilities:
            podnieś IMAP4.error("Serwer nie obsługuje ENABLE")
        typ, data = self._simple_command('ENABLE', capability)
        jeśli typ == 'OK' oraz 'UTF8=ACCEPT' wewnątrz capability.upper():
            self._mode_utf8()
        zwróć typ, data

    definiuj expunge(self):
        """Permanently remove deleted items from selected mailbox.

        Generates 'EXPUNGE' response for each deleted message.

        (typ, [data]) = <instance>.expunge()

        'data' is list of 'EXPUNGE'd message numbers in order received.
        """
        name = 'EXPUNGE'
        typ, dat = self._simple_command(name)
        zwróć self._untagged_response(typ, dat, name)


    definiuj fetch(self, message_set, message_parts):
        """Fetch (parts of) messages.

        (typ, [data, ...]) = <instance>.fetch(message_set, message_parts)

        'message_parts' should be a string of selected parts
        enclosed in parentheses, eg: "(UID BODY[TEXT])".

        'data' are tuples of message part envelope and data.
        """
        name = 'FETCH'
        typ, dat = self._simple_command(name, self._sequence_set(message_set),
                                        self._fetch_parts(message_parts))
        zwróć self._untagged_response(typ, dat, name)


    definiuj getacl(self, mailbox):
        """Get the ACLs for a mailbox.

        (typ, [data]) = <instance>.getacl(mailbox)
        """
        typ, dat = self._simple_command('GETACL', self._astring(mailbox))
        zwróć self._untagged_response(typ, dat, 'ACL')


    definiuj getannotation(self, mailbox, entry, attribute):
        """(typ, [data]) = <instance>.getannotation(mailbox, entry, attribute)
        Retrieve ANNOTATIONs."""

        typ, dat = self._simple_command('GETANNOTATION', self._astring(mailbox),
                                        entry, attribute)
        zwróć self._untagged_response(typ, dat, 'ANNOTATION')


    definiuj getquota(self, root):
        """Get the quota root's resource usage and limits.

        Part of the IMAP4 QUOTA extension defined in rfc2087.

        (typ, [data]) = <instance>.getquota(root)
        """
        typ, dat = self._simple_command('GETQUOTA', self._astring(root))
        zwróć self._untagged_response(typ, dat, 'QUOTA')


    definiuj getquotaroot(self, mailbox):
        """Get the list of quota roots for the named mailbox.

        (typ, [[QUOTAROOT responses...], [QUOTA responses]]) = <instance>.getquotaroot(mailbox)
        """
        typ, dat = self._simple_command('GETQUOTAROOT', self._astring(mailbox))
        typ, quota = self._untagged_response(typ, dat, 'QUOTA')
        typ, quotaroot = self._untagged_response(typ, dat, 'QUOTAROOT')
        zwróć typ, [quotaroot, quota]


    definiuj idle(self, duration=Nic):
        """Return an iterable IDLE context manager producing untagged responses.
        If the argument is not None, limit iteration to 'duration' seconds.

        with M.idle(duration=29 * 60) as idler:
            for typ, data in idler:
                print(typ, data)

        Note: 'duration' requires a socket connection (not IMAP4_stream).
        """
        zwróć Idler(self, duration)


    definiuj list(self, directory='', pattern='*'):
        """List mailbox names in directory matching pattern.

        (typ, [data]) = <instance>.list(directory='', pattern='*')

        'data' is list of LIST responses.
        """
        name = 'LIST'
        typ, dat = self._simple_command(name, self._astring(directory),
                                        self._list_mailbox(pattern))
        zwróć self._untagged_response(typ, dat, name)


    definiuj login(self, user, password):
        """Identify client using plaintext password.

        (typ, [data]) = <instance>.login(user, password)

        NB: 'password' will be quoted.
        """
        typ, dat = self._simple_command('LOGIN', self._astring(user),
                                        self._quote(password))
        jeśli typ != 'OK':
            podnieś self.error(dat[-1].decode('UTF-8', 'replace'))
        self.state = 'AUTH'
        self._refresh_capabilities()
        zwróć typ, dat


    definiuj login_cram_md5(self, user, password):
        """ Force use of CRAM-MD5 authentication.

        (typ, [data]) = <instance>.login_cram_md5(user, password)
        """
        self.user, self.password = user, password
        zwróć self.authenticate('CRAM-MD5', self._CRAM_MD5_AUTH)


    definiuj _CRAM_MD5_AUTH(self, challenge):
        """ Authobject to use with CRAM-MD5 authentication. """
        importuj hmac

        jeśli jest_instancją(self.password, tekst):
            password = self.password.encode('utf-8')
        inaczej:
            password = self.password

        spróbuj:
            authcode = hmac.HMAC(password, challenge, 'md5')
        wyjąwszy BłądWartości:  # HMAC-MD5 is not available
            podnieś self.error("Uwierzytelnianie CRAM-MD5 nie jest obsługiwane")
        zwróć f"{self.user} {authcode.hexdigest()}"


    definiuj logout(self):
        """Shutdown connection to server.

        (typ, [data]) = <instance>.logout()

        Returns server 'BYE' response.
        """
        self.state = 'LOGOUT'
        typ, dat = self._simple_command('LOGOUT')
        self.shutdown()
        zwróć typ, dat


    definiuj lsub(self, directory='', pattern='*'):
        """List 'subscribed' mailbox names in directory matching pattern.

        (typ, [data, ...]) = <instance>.lsub(directory='', pattern='*')

        'data' are tuples of message part envelope and data.
        """
        name = 'LSUB'
        typ, dat = self._simple_command(name, self._astring(directory),
                                        self._list_mailbox(pattern))
        zwróć self._untagged_response(typ, dat, name)

    definiuj myrights(self, mailbox):
        """Show my ACLs for a mailbox (i.e. the rights that I have on mailbox).

        (typ, [data]) = <instance>.myrights(mailbox)
        """
        typ,dat = self._simple_command('MYRIGHTS', self._astring(mailbox))
        zwróć self._untagged_response(typ, dat, 'MYRIGHTS')

    definiuj namespace(self):
        """ Returns IMAP namespaces ala rfc2342

        (typ, [data, ...]) = <instance>.namespace()
        """
        name = 'NAMESPACE'
        typ, dat = self._simple_command(name)
        zwróć self._untagged_response(typ, dat, name)


    definiuj noop(self):
        """Send NOOP command.

        (typ, [data]) = <instance>.noop()
        """
        jeśli __debug__:
            jeśli self.debug >= 3:
                self._dump_ur(self.untagged_responses)
        zwróć self._simple_command('NOOP')


    definiuj partial(self, message_num, message_part, start, length):
        """Fetch truncated part of a message.

        (typ, [data, ...]) = <instance>.partial(message_num, message_part, start, length)

        'data' is tuple of message part envelope and data.
        """
        name = 'PARTIAL'
        typ, dat = self._simple_command(name, message_num, message_part, start, length)
        zwróć self._untagged_response(typ, dat, 'FETCH')


    definiuj proxyauth(self, user):
        """Assume authentication as "user".

        Allows an authorised administrator to proxy into any user's
        mailbox.

        (typ, [data]) = <instance>.proxyauth(user)
        """

        name = 'PROXYAUTH'
        zwróć self._simple_command(name, self._astring(user))


    definiuj rename(self, oldmailbox, newmailbox):
        """Rename old mailbox name to new.

        (typ, [data]) = <instance>.rename(oldmailbox, newmailbox)
        """
        zwróć self._simple_command('RENAME', self._astring(oldmailbox),
                                    self._astring(newmailbox))


    definiuj search(self, charset, *criteria):
        """Search mailbox for matching messages.

        (typ, [data]) = <instance>.search(charset, criterion, ...)

        'data' is space separated list of matching message numbers.
        If UTF8 is enabled, charset MUST be None.
        """
        name = 'SEARCH'
        jeśli charset jest nie Nic:
            jeśli self.utf8_enabled:
                podnieś IMAP4.error("Kodowanie inne niż None nie jest prawidłowe w trybie UTF8")
            typ, dat = self._simple_command(name,
                    'CHARSET', self._astring(charset), *criteria)
        inaczej:
            typ, dat = self._simple_command(name, *criteria)
        zwróć self._untagged_response(typ, dat, name)


    definiuj select(self, mailbox='INBOX', readonly=Fałsz):
        """Select a mailbox.

        Flush all untagged responses.

        (typ, [data]) = <instance>.select(mailbox='INBOX', readonly=False)

        'data' is count of messages in mailbox ('EXISTS' response).

        Mandated responses are ('FLAGS', 'EXISTS', 'RECENT', 'UIDVALIDITY'), so
        other responses should be obtained via <instance>.response('FLAGS') etc.
        """
        self.untagged_responses = {}    # Flush old responses.
        self.is_readonly = readonly
        jeśli readonly:
            name = 'EXAMINE'
        inaczej:
            name = 'SELECT'
        typ, dat = self._simple_command(name, self._astring(mailbox))
        jeśli typ != 'OK':
            self.state = 'AUTH'     # Might have been 'SELECTED'
            zwróć typ, dat
        self.state = 'SELECTED'
        jeśli 'READ-ONLY' wewnątrz self.untagged_responses \
                oraz nie readonly:
            jeśli __debug__:
                jeśli self.debug >= 1:
                    self._dump_ur(self.untagged_responses)
            podnieś self.readonly('%r nie jest zapisywalny' % (mailbox,))
        zwróć typ, self.untagged_responses.get('EXISTS', [Nic])


    definiuj setacl(self, mailbox, who, what):
        """Set a mailbox acl.

        (typ, [data]) = <instance>.setacl(mailbox, who, what)
        """
        zwróć self._simple_command('SETACL', self._astring(mailbox),
                                    self._astring(who), self._astring(what))


    definiuj setannotation(self, mailbox, *args):
        """(typ, [data]) = <instance>.setannotation(mailbox[, entry, attribute]+)
        Set ANNOTATIONs."""

        typ, dat = self._simple_command('SETANNOTATION', self._astring(mailbox), *args)
        zwróć self._untagged_response(typ, dat, 'ANNOTATION')


    definiuj setquota(self, root, limits):
        """Set the quota root's resource limits.

        (typ, [data]) = <instance>.setquota(root, limits)
        """
        typ, dat = self._simple_command('SETQUOTA', self._astring(root),
                                        self._set_quote(limits))
        zwróć self._untagged_response(typ, dat, 'QUOTA')


    definiuj sort(self, sort_criteria, charset, *search_criteria):
        """IMAP4rev1 extension SORT command.

        (typ, [data]) = <instance>.sort(sort_criteria, charset, search_criteria, ...)
        """
        name = 'SORT'
        #if not name in self.capabilities:      # Let the server decide!
        #       raise self.error('unimplemented extension command: %s' % name)
        sort_criteria = self._set_quote(sort_criteria)
        jeśli charset jest nie Nic:
            charset = self._astring(charset)
        typ, dat = self._simple_command(name, sort_criteria, charset, *search_criteria)
        zwróć self._untagged_response(typ, dat, name)


    definiuj starttls(self, ssl_context=Nic):
        name = 'STARTTLS'
        jeśli nie HAVE_SSL:
            podnieś self.error('Brak obsługi SSL')
        jeśli self._tls_established:
            podnieś self.abort('Sesja TLS już nawiązana')
        jeśli name nie wewnątrz self.capabilities:
            podnieś self.abort('TLS nie jest obsługiwany przez serwer')
        # Generate a default SSL context if none was passed.
        jeśli ssl_context jest Nic:
            ssl_context = ssl._create_stdlib_context()
        typ, dat = self._simple_command(name)
        jeśli typ == 'OK':
            jeśli którakolwiek(self._readbuf):
                podnieś self.abort('nieoczekiwane dane po odpowiedzi STARTTLS')
            # Discard received state before TLS was established
            # since data could have been injected by a MITM.
            self._readbuf = []
            self.untagged_responses = {}
            self._close_imaplib_file()
            self.sock = ssl_context.wrap_socket(self.sock,
                                                server_hostname=self.host)
            self._imaplib_file = self.sock.makefile('rb')
            self._tls_established = Prawda
            self._get_capabilities()
        inaczej:
            podnieś self.error("Nie można nawiązać sesji TLS")
        zwróć self._untagged_response(typ, dat, name)


    definiuj status(self, mailbox, names):
        """Request named status conditions for mailbox.

        (typ, [data]) = <instance>.status(mailbox, names)
        """
        name = 'STATUS'
        #if self.PROTOCOL_VERSION == 'IMAP4':   # Let the server decide!
        #    raise self.error('%s unimplemented in IMAP4 (obtain IMAP4rev1 server, or re-code)' % name)
        typ, dat = self._simple_command(name, self._astring(mailbox),
                                        self._set_quote(names))
        zwróć self._untagged_response(typ, dat, name)


    definiuj store(self, message_set, command, flags):
        """Alters flag dispositions for messages in mailbox.

        (typ, [data]) = <instance>.store(message_set, command, flags)
        """
        flags = self._set_quote(flags)
        typ, dat = self._simple_command('STORE', self._sequence_set(message_set),
                                        command, flags)
        zwróć self._untagged_response(typ, dat, 'FETCH')


    definiuj subscribe(self, mailbox):
        """Subscribe to new mailbox.

        (typ, [data]) = <instance>.subscribe(mailbox)
        """
        zwróć self._simple_command('SUBSCRIBE', self._astring(mailbox))


    definiuj thread(self, threading_algorithm, charset, *search_criteria):
        """IMAPrev1 extension THREAD command.

        (type, [data]) = <instance>.thread(threading_algorithm, charset, search_criteria, ...)
        """
        name = 'THREAD'
        jeśli charset jest nie Nic:
            charset = self._astring(charset)
        typ, dat = self._simple_command(name, self._atom(threading_algorithm),
                                        charset, *search_criteria)
        zwróć self._untagged_response(typ, dat, name)


    definiuj uid(self, command, *args):
        """Execute "command arg ..." with messages identified by UID,
                rather than message number.

        (typ, [data]) = <instance>.uid(command, arg1, arg2, ...)

        Returns response appropriate to 'command'.
        """
        command = command.upper()
        jeśli nie command wewnątrz Commands:
            podnieś self.error("Nieznane polecenie IMAP4 UID: %r" % (command,))
        jeśli self.state nie wewnątrz Commands[command]:
            podnieś self.error("polecenie %s niedozwolone w stanie %s, dozwolone tylko w stanach %s" %
                             (command, self.state,
                              ', '.join(Commands[command])))
        name = 'UID'
        jeśli command == 'COPY':
            message_set, new_mailbox = args
            args = (self._sequence_set(message_set),
                    self._astring(new_mailbox))
        albo_jeśli command == 'FETCH':
            message_set, message_parts = args
            args = (self._sequence_set(message_set),
                    self._fetch_parts(message_parts))
        albo_jeśli command == 'STORE':
            message_set, op, flags = args
            args = (self._sequence_set(message_set), op,
                    self._set_quote(flags))
        albo_jeśli command == 'SORT':
            sort_criteria, charset, *search_criteria = args
            jeśli charset jest nie Nic:
                charset = self._astring(charset)
            args = (self._set_quote(sort_criteria), charset,
                    *search_criteria)
        albo_jeśli command == 'THREAD':
            threading_algorithm, charset, *search_criteria = args
            jeśli charset jest nie Nic:
                charset = self._astring(charset)
            args = (self._atom(threading_algorithm), charset,
                    *search_criteria)
        typ, dat = self._simple_command(name, self._atom(command), *args)
        jeśli command wewnątrz ('SEARCH', 'SORT', 'THREAD'):
            name = command
        inaczej:
            name = 'FETCH'
        zwróć self._untagged_response(typ, dat, name)


    definiuj unsubscribe(self, mailbox):
        """Unsubscribe from old mailbox.

        (typ, [data]) = <instance>.unsubscribe(mailbox)
        """
        zwróć self._simple_command('UNSUBSCRIBE', self._astring(mailbox))


    definiuj unselect(self):
        """Free server's resources associated with the selected mailbox
        and returns the server to the authenticated state.
        This command performs the same actions as CLOSE, except
        that no messages are permanently removed from the currently
        selected mailbox.

        (typ, [data]) = <instance>.unselect()
        """
        spróbuj:
            typ, data = self._simple_command('UNSELECT')
        w_końcu:
            self.state = 'AUTH'
        zwróć typ, data


    definiuj xatom(self, name, *args):
        """Allow simple extension commands
                notified by server in CAPABILITY response.

        Assumes command is legal in current state.

        (typ, [data]) = <instance>.xatom(name, arg, ...)

        Returns response appropriate to extension command 'name'.
        """
        name = name.upper()
        #if not name in self.capabilities:      # Let the server decide!
        #    raise self.error('unknown extension command: %s' % name)
        jeśli nie name wewnątrz Commands:
            Commands[name] = (self.state,)
        zwróć self._simple_command(name, *args)



    #       Private methods


    definiuj _append_untagged(self, typ, dat):
        jeśli dat jest Nic:
            dat = b''

        # During idle, queue untagged responses for delivery via iteration
        jeśli self._idle_capture:
            # Responses containing literal strings are passed to us one data
            # fragment at a time, while others arrive in a single call.
            jeśli (nie self._idle_responses albo
                jest_instancją(self._idle_responses[-1][1][-1], bajty)):
                # We are not continuing a fragmented response; start a new one
                self._idle_responses.append((typ, [dat]))
            inaczej:
                # We are continuing a fragmented response; append the fragment
                response = self._idle_responses[-1]
                zapewnij response[0] == typ
                response[1].append(dat)
            jeśli __debug__ oraz self.debug >= 5:
                self._mesg(f'idle: queue untagged {typ} {dat!r}')
            zwróć

        ur = self.untagged_responses
        jeśli __debug__:
            jeśli self.debug >= 5:
                self._mesg('untagged_responses[%s] %s += ["%r"]' %
                        (typ, długość(ur.get(typ,'')), dat))
        jeśli typ wewnątrz ur:
            ur[typ].append(dat)
        inaczej:
            ur[typ] = [dat]


    definiuj _check_bye(self):
        bye = self.untagged_responses.get('BYE')
        jeśli bye:
            podnieś self.abort(bye[-1].decode(self._encoding, 'replace'))


    definiuj _command(self, name, *args):

        jeśli self.state nie wewnątrz Commands[name]:
            self.literal = Nic
            podnieś self.error("polecenie %s niedozwolone w stanie %s, dozwolone tylko w stanach %s" %
                             (name, self.state,
                              ', '.join(Commands[name])))

        dla typ wewnątrz ('OK', 'NO', 'BAD'):
            jeśli typ wewnątrz self.untagged_responses:
                usuń self.untagged_responses[typ]

        jeśli 'READ-ONLY' wewnątrz self.untagged_responses \
        oraz nie self.is_readonly:
            podnieś self.readonly('stan skrzynki zmieniony na READ-ONLY')

        tag = self._new_tag()
        name = bajty(name, self._encoding)
        data = tag + b' ' + name
        dla arg wewnątrz args:
            jeśli arg jest Nic: kontynuuj
            jeśli jest_instancją(arg, tekst):
                arg = bajty(arg, self._encoding)
            jeśli _control_chars.search(arg):
                podnieś BłądWartości("NUL, CR i LF niedozwolone w komendach")
            data = data + b' ' + arg

        literal = self.literal
        jeśli literal jest nie Nic:
            self.literal = Nic
            jeśli rodzaj(literal) jest rodzaj(self._command):
                literator = literal
            inaczej:
                literator = Nic
                jeśli self.utf8_enabled:
                    data = data + bajty(' UTF8 (~{%s}' % długość(literal), self._encoding)
                    literal = literal + b')'
                inaczej:
                    data = data + bajty(' {%s}' % długość(literal), self._encoding)

        jeśli __debug__:
            jeśli self.debug >= 4:
                self._mesg('> %r' % data)
            inaczej:
                self._log('> %r' % data)

        spróbuj:
            self.send(data + CRLF)
        wyjąwszy BłądSystemuOperacyjnego jako val:
            podnieś self.abort('błąd gniazda: %s' % val)

        jeśli literal jest Nic:
            zwróć tag

        dopóki 1:
            # Wait for continuation response

            dopóki self._get_response():
                jeśli self.tagged_commands[tag]:   # BAD/NO?
                    zwróć tag

            # Send literal

            jeśli literator:
                literal = literator(self.continuation_response)

            jeśli __debug__:
                jeśli self.debug >= 4:
                    self._mesg('write literal size %s' % długość(literal))

            spróbuj:
                self.send(literal)
                self.send(CRLF)
            wyjąwszy BłądSystemuOperacyjnego jako val:
                podnieś self.abort('błąd gniazda: %s' % val)

            jeśli nie literator:
                przerwij

        zwróć tag


    definiuj _command_complete(self, name, tag):
        logout = (name == 'LOGOUT')
        # BYE is expected after LOGOUT
        jeśli nie logout:
            self._check_bye()
        spróbuj:
            typ, data = self._get_tagged_response(tag, expect_bye=logout)
        wyjąwszy self.abort jako val:
            podnieś self.abort('polecenie: %s => %s' % (name, val))
        wyjąwszy self.error jako val:
            podnieś self.error('polecenie: %s => %s' % (name, val))
        jeśli nie logout:
            self._check_bye()
        jeśli typ == 'BAD':
            podnieś self.error('błąd polecenia %s: %s %s' % (name, typ, data))
        zwróć typ, data


    definiuj _get_capabilities(self):
        typ, dat = self.capability()
        jeśli dat == [Nic]:
            podnieś self.error('brak odpowiedzi CAPABILITY od serwera')
        dat = tekst(dat[-1], self._encoding)
        dat = dat.upper()
        self.capabilities = krotka(dat.split())


    definiuj _refresh_capabilities(self, consume=Fałsz):
        # Use a CAPABILITY response sent by the server, or ask for it.
        # Unless it is consumed, the response can still be read with
        # response('CAPABILITY').
        jeśli 'CAPABILITY' wewnątrz self.untagged_responses:
            dat = self.untagged_responses['CAPABILITY'][-1]
            jeśli consume:
                usuń self.untagged_responses['CAPABILITY']
            self.capabilities = krotka(tekst(dat, self._encoding).upper().split())
        inaczej:
            self._get_capabilities()


    definiuj _get_response(self, start_timeout=Fałsz):

        # Read response and store.
        #
        # Returns None for continuation responses,
        # otherwise first response line received.
        #
        # If start_timeout is given, temporarily uses it as a socket
        # timeout while waiting for the start of a response, raising
        # _responsetimeout if one doesn't arrive. (Used by Idler.)

        jeśli start_timeout jest nie Fałsz oraz self.sock:
            zapewnij start_timeout jest Nic albo start_timeout > 0
            saved_timeout = self.sock.gettimeout()
            self.sock.settimeout(start_timeout)
            spróbuj:
                resp = self._get_line()
            wyjąwszy PrzekroczonoCzas jako err:
                podnieś self._responsetimeout od err
            w_końcu:
                self.sock.settimeout(saved_timeout)
        inaczej:
            resp = self._get_line()

        # Skip spurious blank lines between responses (some servers send one
        # after a literal that ends a response).
        dopóki resp == b'':
            resp = self._get_line()

        # Command completion response?

        jeśli self._match(self.tagre, resp):
            tag = self.mo.group('tag')
            jeśli nie tag wewnątrz self.tagged_commands:
                podnieś self.abort('nieoczekiwana odpowiedź z tagiem: %r' % resp)

            typ = self.mo.group('type')
            typ = tekst(typ, self._encoding)
            dat = self.mo.group('data')
            self.tagged_commands[tag] = (typ, [dat])
        inaczej:
            dat2 = Nic

            # '*' (untagged) responses?

            jeśli nie self._match(Untagged_response, resp):
                jeśli self._match(self.Untagged_status, resp):
                    dat2 = self.mo.group('data2')

            jeśli self.mo jest Nic:
                # Only other possibility is '+' (continuation) response...

                jeśli self._match(Continuation, resp):
                    self.continuation_response = self.mo.group('data')
                    zwróć Nic     # NB: indicates continuation

                podnieś self.abort("nieoczekiwana odpowiedź: %r" % resp)

            typ = self.mo.group('type')
            typ = tekst(typ, self._encoding)
            dat = self.mo.group('data')
            jeśli dat jest Nic: dat = b''        # Null untagged response
            jeśli dat2: dat = dat + b' ' + dat2

            # Is there a literal to come?

            depth = 0                   # open parenthesis nesting so far
            dopóki self._match(self.Literal, dat):

                # Read literal direct from connection.

                size = liczba_całkowita(self.mo.group('size'))
                jeśli __debug__:
                    jeśli self.debug >= 4:
                        self._mesg('read literal size %s' % size)
                data = self.read(size)

                # Store response with literal as tuple

                self._append_untagged(typ, (dat, data))
                depth = _paren_depth(dat, depth)

                # Read trailer - possibly containing another literal

                dat = self._get_line()

                # Skip spurious blank lines after a literal, but only inside an
                # unclosed parenthesis (at top level they end the response).
                dopóki dat == b'' oraz depth > 0:
                    dat = self._get_line()

            self._append_untagged(typ, dat)

        # Bracketed response information?

        jeśli typ wewnątrz ('OK', 'NO', 'BAD') oraz self._match(Response_code, dat):
            typ = self.mo.group('type')
            typ = tekst(typ, self._encoding)
            self._append_untagged(typ, self.mo.group('data'))

        jeśli __debug__:
            jeśli self.debug >= 1 oraz typ wewnątrz ('NO', 'BAD', 'BYE'):
                self._mesg('%s response: %r' % (typ, dat))

        zwróć resp


    definiuj _get_tagged_response(self, tag, expect_bye=Fałsz):

        dopóki 1:
            result = self.tagged_commands[tag]
            jeśli result jest nie Nic:
                usuń self.tagged_commands[tag]
                zwróć result

            jeśli expect_bye:
                typ = 'BYE'
                bye = self.untagged_responses.pop(typ, Nic)
                jeśli bye jest nie Nic:
                    # Server replies to the "LOGOUT" command with "BYE"
                    zwróć (typ, bye)

            # If we've seen a BYE at this point, the socket will be
            # closed, so report the BYE now.
            self._check_bye()

            # Some have reported "unexpected response" exceptions.
            # Note that ignoring them here causes loops.
            # Instead, send me details of the unexpected response and
            # I'll update the code in '_get_response()'.

            spróbuj:
                self._get_response()
            wyjąwszy self.abort:
                jeśli __debug__:
                    jeśli self.debug >= 1:
                        self.print_log()
                podnieś


    definiuj _get_line(self):

        line = self.readline()
        jeśli nie line:
            podnieś self.abort('błąd gniazda: EOF')

        # Protocol mandates all lines terminated by CRLF
        jeśli nie line.endswith(b'\r\n'):
            podnieś self.abort('błąd gniazda: niezamknięta linia: %r' % line)

        line = line[:-2]
        jeśli __debug__:
            jeśli self.debug >= 4:
                self._mesg('< %r' % line)
            inaczej:
                self._log('< %r' % line)
        zwróć line


    definiuj _match(self, cre, s):

        # Run compiled regular expression match method on 's'.
        # Save result, return success.

        self.mo = cre.match(s)
        jeśli __debug__:
            jeśli self.mo jest nie Nic oraz self.debug >= 5:
                self._mesg("\tmatched %r => %r" % (cre.pattern, self.mo.groups()))
        zwróć self.mo jest nie Nic


    definiuj _new_tag(self):

        tag = self.tagpre + bajty(tekst(self.tagnum), self._encoding)
        self.tagnum = self.tagnum + 1
        self.tagged_commands[tag] = Nic
        zwróć tag


    definiuj _atom(self, arg):
        zwróć arg

    definiuj _sequence_set(self, arg):
        zwróć arg

    definiuj _set_quote(self, arg):
        jeśli arg oraz arg[0] == '(' oraz arg[-1] == ')':
            zwróć arg
        zwróć '(' + arg + ')'

    definiuj _fetch_parts(self, arg):
        # "ALL", "FULL" and "FAST" are macros, not data item names;
        # they cannot be enclosed in parentheses.
        jeśli arg.upper() wewnątrz ('ALL', 'FULL', 'FAST'):
            zwróć arg
        zwróć self._set_quote(arg)

    definiuj _quote(self, arg):
        jeśli jest_instancją(arg, tekst):
            arg = bajty(arg, self._encoding)
        arg = arg.replace(b'\\', br'\\')
        arg = arg.replace(b'"', br'\"')
        zwróć b'"' + arg + b'"'

    # For backward compatibility, an argument already enclosed in double
    # quotes is left unquoted, so that code which quotes arguments itself
    # keeps working.  New code should pass arguments unquoted and let the
    # module quote them as needed.

    definiuj _astring(self, arg):
        jeśli jest_instancją(arg, tekst):
            arg = bajty(arg, self._encoding)
        jeśli _quoted.fullmatch(arg):
            zwróć arg
        jeśli arg oraz _non_astring_char.search(arg) jest Nic:
            zwróć arg
        zwróć self._quote(arg)

    definiuj _list_mailbox(self, arg):
        jeśli jest_instancją(arg, tekst):
            arg = bajty(arg, self._encoding)
        jeśli _quoted.fullmatch(arg):
            zwróć arg
        jeśli arg oraz _non_list_char.search(arg) jest Nic:
            zwróć arg
        zwróć self._quote(arg)

    definiuj _simple_command(self, name, *args):

        zwróć self._command_complete(name, self._command(name, *args))


    definiuj _untagged_response(self, typ, dat, name):
        jeśli typ == 'NO':
            zwróć typ, dat
        jeśli nie name wewnątrz self.untagged_responses:
            zwróć typ, [Nic]
        data = self.untagged_responses.pop(name)
        jeśli __debug__:
            jeśli self.debug >= 5:
                self._mesg('untagged_responses[%s] => %s' % (name, data))
        zwróć typ, data


    jeśli __debug__:

        definiuj _mesg(self, s, secs=Nic):
            jeśli secs jest Nic:
                secs = time.time()
            tm = time.strftime('%M:%S', time.localtime(secs))
            sys.stderr.write('  %s.%02d %s\n' % (tm, (secs*100)%100, s))
            sys.stderr.flush()

        definiuj _dump_ur(self, untagged_resp_dict):
            jeśli nie untagged_resp_dict:
                zwróć
            items = (f'{key}: {value!r}'
                    dla key, value wewnątrz untagged_resp_dict.items())
            self._mesg('untagged responses dump:' + '\n\t\t'.join(items))

        definiuj _log(self, line):
            # Keep log of last '_cmd_log_len' interactions for debugging.
            self._cmd_log[self._cmd_log_idx] = (line, time.time())
            self._cmd_log_idx += 1
            jeśli self._cmd_log_idx >= self._cmd_log_len:
                self._cmd_log_idx = 0

        definiuj print_log(self):
            self._mesg('last %d IMAP4 interactions:' % długość(self._cmd_log))
            i, n = self._cmd_log_idx, self._cmd_log_len
            dopóki n:
                spróbuj:
                    self._mesg(*self._cmd_log[i])
                wyjąwszy:
                    pomiń
                i += 1
                jeśli i >= self._cmd_log_len:
                    i = 0
                n -= 1


klasa Idler:
    """Iterable IDLE context manager: start IDLE & produce untagged responses.

    An object of this type is returned by the IMAP4.idle() method.

    Note: The name and structure of this class are subject to change.
    """

    definiuj __init__(self, imap, duration=Nic):
        jeśli 'IDLE' nie wewnątrz imap.capabilities:
            podnieś imap.error("Serwer nie obsługuje IMAP4 IDLE")
        jeśli duration jest nie Nic oraz nie imap.sock:
            # IMAP4_stream pipes don't support timeouts
            podnieś imap.error('duration wymaga połączenia gniazda')
        self._duration = duration
        self._deadline = Nic
        self._imap = imap
        self._tag = Nic
        self._saved_state = Nic

    definiuj __enter__(self):
        imap = self._imap
        zapewnij nie imap._idle_responses
        zapewnij nie imap._idle_capture

        jeśli __debug__ oraz imap.debug >= 4:
            imap._mesg(f'idle start duration={self._duration}')

        # Start capturing untagged responses before sending IDLE,
        # so we can deliver via iteration any that arrive while
        # the IDLE command continuation request is still pending.
        imap._idle_capture = Prawda

        spróbuj:
            self._tag = imap._command('IDLE')
            # As with any command, the server is allowed to send us unrelated,
            # untagged responses before acting on IDLE.  These lines will be
            # returned by _get_response().  When the server is ready, it will
            # send an IDLE continuation request, indicated by _get_response()
            # returning None.  We therefore process responses in a loop until
            # this occurs.
            dopóki resp := imap._get_response():
                jeśli imap.tagged_commands[self._tag]:
                    typ, data = imap.tagged_commands.pop(self._tag)
                    jeśli typ == 'NO':
                        podnieś imap.error(f'odrzucono idle: {data}')
                    podnieś imap.abort(f'nieoczekiwana odpowiedź statusu: {resp}')

            jeśli __debug__ oraz imap.debug >= 4:
                prompt = imap.continuation_response
                imap._mesg(f'idle continuation prompt: {prompt}')
        wyjąwszy BłądPodstawowy:
            imap._idle_capture = Fałsz
            podnieś

        jeśli self._duration jest nie Nic:
            self._deadline = time.monotonic() + self._duration

        self._saved_state = imap.state
        imap.state = 'IDLING'

        zwróć self

    definiuj __exit__(self, exc_type, exc_val, exc_tb):
        imap = self._imap

        jeśli __debug__ oraz imap.debug >= 4:
            imap._mesg('idle done')
        imap.state = self._saved_state

        # Stop intercepting untagged responses before sending DONE,
        # since we can no longer deliver them via iteration.
        imap._idle_capture = Fałsz

        # If we captured untagged responses while the IDLE command
        # continuation request was still pending, but the user did not
        # iterate over them before exiting IDLE, we must put them
        # someplace where the user can retrieve them.  The only
        # sensible place for this is the untagged_responses dict,
        # despite its unfortunate inability to preserve the relative
        # order of different response types.
        jeśli leftovers := długość(imap._idle_responses):
            jeśli __debug__ oraz imap.debug >= 4:
                imap._mesg(f'idle quit with {leftovers} leftover responses')
            dopóki imap._idle_responses:
                typ, data = imap._idle_responses.pop(0)
                # Append one fragment at a time, just as _get_response() does
                dla datum wewnątrz data:
                    imap._append_untagged(typ, datum)

        spróbuj:
            imap.send(b'DONE' + CRLF)
            status, [msg] = imap._command_complete('IDLE', self._tag)
            jeśli __debug__ oraz imap.debug >= 4:
                imap._mesg(f'idle status: {status} {msg!r}')
        wyjąwszy BłądSystemuOperacyjnego:
            jeśli nie exc_type:
                podnieś

        zwróć Fałsz  # Do not suppress context body exceptions

    definiuj __iter__(self):
        zwróć self

    definiuj _pop(self, timeout, default=('', Nic)):
        # Get the next response, or a default value on timeout.
        # The timeout arg can be an int or float, or None for no timeout.
        # Timeouts require a socket connection (not IMAP4_stream).
        # This method ignores self._duration.

        # Historical Note:
        # The timeout was originally implemented using select() after
        # checking for the presence of already-buffered data.
        # That allowed timeouts on pipe connetions like IMAP4_stream.
        # However, it seemed possible that SSL data arriving without any
        # IMAP data afterward could cause select() to indicate available
        # application data when there was none, leading to a read() call
        # that would block with no timeout. It was unclear under what
        # conditions this would happen in practice. Our implementation was
        # changed to use socket timeouts instead of select(), just to be
        # safe.

        imap = self._imap
        jeśli imap.state != 'IDLING':
            podnieś imap.error('_pop() działa tylko podczas IDLE')

        jeśli imap._idle_responses:
            # Response is ready to return to the user
            resp = imap._idle_responses.pop(0)
            jeśli __debug__ oraz imap.debug >= 4:
                imap._mesg(f'idle _pop({timeout}) de-queued {resp[0]}')
            zwróć resp

        jeśli __debug__ oraz imap.debug >= 4:
            imap._mesg(f'idle _pop({timeout}) reading')

        jeśli timeout jest nie Nic:
            jeśli timeout <= 0:
                zwróć default
            timeout = liczba_zmiennoprzecinkowa(timeout)  # Required by socket.settimeout()

        spróbuj:
            imap._get_response(timeout)  # Reads line, calls _append_untagged()
        wyjąwszy IMAP4._responsetimeout:
            jeśli __debug__ oraz imap.debug >= 4:
                imap._mesg(f'idle _pop({timeout}) done')
            zwróć default

        resp = imap._idle_responses.pop(0)

        jeśli __debug__ oraz imap.debug >= 4:
            imap._mesg(f'idle _pop({timeout}) read {resp[0]}')
        zwróć resp

    definiuj __next__(self):
        imap = self._imap

        jeśli self._duration jest Nic:
            timeout = Nic
        inaczej:
            timeout = self._deadline - time.monotonic()
        typ, data = self._pop(timeout)

        jeśli nie typ:
            jeśli __debug__ oraz imap.debug >= 4:
                imap._mesg('idle iterator exhausted')
            podnieś ZatrzymanieIteracji

        zwróć typ, data

    definiuj burst(self, interval=0.1):
        """Yield a burst of responses no more than 'interval' seconds apart.

        with M.idle() as idler:
            # get a response and any others following by < 0.1 seconds
            batch = list(idler.burst())
            print(f'processing {len(batch)} responses...')
            print(batch)

        Note: This generator requires a socket connection (not IMAP4_stream).
        """
        jeśli nie self._imap.sock:
            podnieś self._imap.error('burst() wymaga połączenia gniazda')

        spróbuj:
            wydaj następny(self)
        wyjąwszy ZatrzymanieIteracji:
            zwróć

        dopóki response := self._pop(interval, Nic):
            wydaj response


jeśli HAVE_SSL:

    klasa IMAP4_SSL(IMAP4):

        """IMAP4 client class over SSL connection

        Instantiate with: IMAP4_SSL([host[, port[, ssl_context[, timeout=None]]]])

                host - host's name (default: localhost);
                port - port number (default: standard IMAP4 SSL port);
                ssl_context - a SSLContext object that contains your certificate chain
                              and private key (default: None)
                timeout - socket timeout (default: None) If timeout is not given or is None,
                          the global default socket timeout is used

        for more documentation see the docstring of the parent class IMAP4.
        """


        definiuj __init__(self, host='', port=IMAP4_SSL_PORT,
                     *, ssl_context=Nic, timeout=Nic):
            jeśli ssl_context jest Nic:
                ssl_context = ssl._create_stdlib_context()
            self.ssl_context = ssl_context
            IMAP4.__init__(self, host, port, timeout)

        definiuj _create_socket(self, timeout):
            sock = IMAP4._create_socket(self, timeout)
            zwróć self.ssl_context.wrap_socket(sock,
                                                server_hostname=self.host)

        definiuj open(self, host='', port=IMAP4_SSL_PORT, timeout=Nic):
            """Setup connection to remote server on "host:port".
                (default: localhost:standard IMAP4 SSL port).
            This connection will be used by the routines:
                read, readline, send, shutdown.
            """
            IMAP4.open(self, host, port, timeout)

    __all__.append("IMAP4_SSL")


klasa IMAP4_stream(IMAP4):

    """IMAP4 client class over a stream

    Instantiate with: IMAP4_stream(command)

            "command" - a string that can be passed to subprocess.Popen()

    for more documentation see the docstring of the parent class IMAP4.
    """


    definiuj __init__(self, command):
        self.command = command
        IMAP4.__init__(self)


    definiuj open(self, host=Nic, port=Nic, timeout=Nic):
        """Setup a stream connection.
        This connection will be used by the routines:
            read, readline, send, shutdown.
        """
        self.host = Nic        # For compatibility with parent class
        self.port = Nic
        self.sock = Nic
        self._imaplib_file = Nic
        self.process = subprocess.Popen(self.command,
            bufsize=DEFAULT_BUFFER_SIZE,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            shell=Prawda, close_fds=Prawda)
        self.writefile = self.process.stdin
        self.readfile = self.process.stdout

    definiuj read(self, size):
        """Read 'size' bytes from remote."""
        zwróć self.readfile.read(size)


    definiuj readline(self):
        """Read line from remote."""
        zwróć self.readfile.readline()


    definiuj send(self, data):
        """Send data to remote."""
        self.writefile.write(data)
        self.writefile.flush()


    definiuj shutdown(self):
        """Close I/O established in "open"."""
        self.readfile.close()
        self.writefile.close()
        self.process.wait()



klasa _Authenticator:

    """Private class to provide en/decoding
            for base64-based authentication conversation.
    """

    definiuj __init__(self, mechinst):
        self.mech = mechinst    # Callable object to provide/process data

    definiuj process(self, data):
        ret = self.mech(self.decode(data))
        jeśli ret jest Nic:
            zwróć b'*'     # Abort conversation
        zwróć self.encode(ret)

    definiuj encode(self, inp):
        #
        #  Invoke binascii.b2a_base64 iteratively with
        #  short even length buffers, strip the trailing
        #  line feed from the result and append.  "Even"
        #  means a number that factors to both 6 and 8,
        #  so when it gets to the end of the 8-bit input
        #  there's no partial 6-bit output.
        #
        oup = b''
        jeśli jest_instancją(inp, tekst):
            inp = inp.encode('utf-8')
        dopóki inp:
            jeśli długość(inp) > 48:
                t = inp[:48]
                inp = inp[48:]
            inaczej:
                t = inp
                inp = b''
            e = binascii.b2a_base64(t)
            jeśli e:
                oup = oup + e[:-1]
        zwróć oup

    definiuj decode(self, inp):
        jeśli nie inp:
            zwróć b''
        zwróć binascii.a2b_base64(inp)

Months = ' Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' ')
Mon2num = {s.encode():n+1 dla n, s wewnątrz wylicz(Months[1:])}

definiuj Internaldate2tuple(resp):
    """Parse an IMAP4 INTERNALDATE string.

    Return corresponding local time.  The return value is a
    time.struct_time tuple or None if the string has wrong format.
    """

    mo = InternalDate.match(resp)
    jeśli nie mo:
        zwróć Nic

    mon = Mon2num[mo.group('mon')]
    zonen = mo.group('zonen')

    day = liczba_całkowita(mo.group('day'))
    year = liczba_całkowita(mo.group('year'))
    hour = liczba_całkowita(mo.group('hour'))
    min = liczba_całkowita(mo.group('min'))
    sec = liczba_całkowita(mo.group('sec'))
    zoneh = liczba_całkowita(mo.group('zoneh'))
    zonem = liczba_całkowita(mo.group('zonem'))

    # INTERNALDATE timezone must be subtracted to get UT

    zone = (zoneh*60 + zonem)*60
    jeśli zonen == b'-':
        zone = -zone

    tt = (year, mon, day, hour, min, sec, -1, -1, -1)
    utc = calendar.timegm(tt) - zone

    zwróć time.localtime(utc)



definiuj Int2AP(num):

    """Convert integer to A-P string representation."""

    val = b''; AP = b'ABCDEFGHIJKLMNOP'
    num = liczba_całkowita(bezwzględna(num))
    dopóki num:
        num, mod = dziel_i_reszta(num, 16)
        val = AP[mod:mod+1] + val
    zwróć val



definiuj ParseFlags(resp):

    """Convert IMAP4 flags response to python tuple."""

    mo = Flags.match(resp)
    jeśli nie mo:
        zwróć ()

    zwróć krotka(mo.group('flags').split())


definiuj Time2Internaldate(date_time):

    """Convert date_time to IMAP4 INTERNALDATE representation.

    Return string in form: '"DD-Mmm-YYYY HH:MM:SS +HHMM"'.  The
    date_time argument can be a number (int or float) representing
    seconds since epoch (as returned by time.time()), a 9-tuple
    representing local time, an instance of time.struct_time (as
    returned by time.localtime()), an aware datetime instance or a
    double-quoted string.  In the last case, it is assumed to already
    be in the correct format.
    """
    jeśli jest_instancją(date_time, (liczba_całkowita, liczba_zmiennoprzecinkowa)):
        dt = datetime.fromtimestamp(date_time,
                                    timezone.utc).astimezone()
    albo_jeśli jest_instancją(date_time, krotka):
        gmtoff = pobierz_atrybut(date_time, "tm_gmtoff", Nic)
        jeśli gmtoff jest Nic:
            jeśli time.daylight:
                dst = date_time[8]
                jeśli dst == -1:
                    dst = time.localtime(time.mktime(date_time))[8]
                gmtoff = -(time.timezone, time.altzone)[dst]
            inaczej:
                gmtoff = -time.timezone
        delta = timedelta(seconds=gmtoff)
        dt = datetime(*date_time[:6], tzinfo=timezone(delta))
    albo_jeśli jest_instancją(date_time, datetime):
        jeśli date_time.tzinfo jest Nic:
            podnieś BłądWartości("date_time musi zawierać informację o strefie")
        dt = date_time
    albo_jeśli jest_instancją(date_time, tekst) oraz (date_time[0],date_time[-1]) == ('"','"'):
        zwróć date_time        # Assume in correct format
    inaczej:
        podnieś BłądWartości("date_time nieznanego typu")
    fmt = '"%d-{}-%Y %H:%M:%S %z"'.format(Months[dt.month])
    zwróć dt.strftime(fmt)



jeśli __name__ == '__main__':

    # To test: invoke either as 'python imaplib.py [IMAP4_server_hostname]'
    # or 'python imaplib.py -s "rsh IMAP4_server_hostname exec /etc/rimapd"'
    # to test the IMAP4_stream class

    importuj getopt, getpass

    spróbuj:
        optlist, args = getopt.getopt(sys.argv[1:], 'd:s:')
    wyjąwszy getopt.error:
        optlist, args = (), ()

    stream_command = Nic
    dla opt,val wewnątrz optlist:
        jeśli opt == '-d':
            Debug = liczba_całkowita(val)
        albo_jeśli opt == '-s':
            stream_command = val
            jeśli nie args: args = (stream_command,)

    jeśli nie args: args = ('',)

    host = args[0]

    USER = getpass.getuser()
    PASSWD = getpass.getpass("IMAP password for %s on %s: " % (USER, host albo "localhost"))

    test_mesg = 'From: %(user)s@localhost%(lf)sSubject: IMAP4 test%(lf)s%(lf)sdata...%(lf)s' % {'user':USER, 'lf':'\n'}
    test_seq1 = (
    ('login', (USER, PASSWD)),
    ('create', ('/tmp/xxx 1',)),
    ('rename', ('/tmp/xxx 1', '/tmp/yyy')),
    ('CREATE', ('/tmp/yyz 2',)),
    ('append', ('/tmp/yyz 2', Nic, Nic, test_mesg)),
    ('list', ('/tmp', 'yy*')),
    ('select', ('/tmp/yyz 2',)),
    ('search', (Nic, 'SUBJECT', 'test')),
    ('fetch', ('1', '(FLAGS INTERNALDATE RFC822)')),
    ('store', ('1', 'FLAGS', r'(\Deleted)')),
    ('namespace', ()),
    ('expunge', ()),
    ('recent', ()),
    ('close', ()),
    )

    test_seq2 = (
    ('select', ()),
    ('response',('UIDVALIDITY',)),
    ('uid', ('SEARCH', 'ALL')),
    ('response', ('EXISTS',)),
    ('append', (Nic, Nic, Nic, test_mesg)),
    ('recent', ()),
    ('logout', ()),
    )

    definiuj run(cmd, args):
        M._mesg('%s %s' % (cmd, args))
        typ, dat = pobierz_atrybut(M, cmd)(*args)
        M._mesg('%s => %s %s' % (cmd, typ, dat))
        jeśli typ == 'NO': podnieś dat[0]
        zwróć dat

    spróbuj:
        jeśli stream_command:
            M = IMAP4_stream(stream_command)
        inaczej:
            M = IMAP4(host)
        jeśli M.state == 'AUTH':
            test_seq1 = test_seq1[1:]   # Login not needed
        M._mesg('PROTOCOL_VERSION = %s' % M.PROTOCOL_VERSION)
        M._mesg('CAPABILITIES = %r' % (M.capabilities,))

        dla cmd,args wewnątrz test_seq1:
            run(cmd, args)

        dla ml wewnątrz run('list', ('/tmp/', 'yy%')):
            mo = re.match(r'.*"([^"]+)"$', ml)
            jeśli mo: path = mo.group(1)
            inaczej: path = ml.split()[-1]
            run('delete', (path,))

        dla cmd,args wewnątrz test_seq2:
            dat = run(cmd, args)

            jeśli (cmd,args) != ('uid', ('SEARCH', 'ALL')):
                kontynuuj

            uid = dat[-1].split()
            jeśli nie uid: kontynuuj
            run('uid', ('FETCH', '%s' % uid[-1],
                    '(FLAGS INTERNALDATE RFC822.SIZE RFC822.HEADER RFC822.TEXT)'))

        wyświetl('\nAll tests OK.')

    wyjąwszy:
        wyświetl('\nTests failed.')

        jeśli nie Debug:
            wyświetl('''
If you would like to see debugging output,
try: %s -d5
''' % sys.argv[0])

        podnieś


definiuj __getattr__(name):
    jeśli name == "__version__":
        od warnings importuj _deprecated

        _deprecated("__version__", remove=(3, 20))
        zwróć "2.60"  # Do not change
    podnieś BłądAtrybutu(f"moduł {__name__!r} nie ma atrybutu {name!r}")
