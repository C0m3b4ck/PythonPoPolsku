'''SMTP/ESMTP client class.

This should follow RFC 821 (SMTP), RFC 1869 (ESMTP), RFC 2554 (SMTP
Authentication) and RFC 2487 (Secure SMTP over TLS).

Notes:

Please remember, when doing ESMTP, that the names of the SMTP service
extensions are NOT the same thing as the option keywords for the RCPT
and MAIL commands!

Example:

  >>> import smtplib
  >>> s=smtplib.SMTP("localhost")
  >>> print(s.help())
  This is Sendmail version 8.8.4
  Topics:
      HELO    EHLO    MAIL    RCPT    DATA
      RSET    NOOP    QUIT    HELP    VRFY
      EXPN    VERB    ETRN    DSN
  For more info use "HELP <topic>".
  To report bugs in the implementation send email to
      sendmail-bugs@sendmail.org.
  For local information send email to Postmaster at your site.
  End of HELP info
  >>> s.putcmd("vrfy","someone@here")
  >>> s.getreply()
  (250, "Somebody OverHere <somebody@here.my.org>")
  >>> s.quit()
'''

# Author: The Dragon De Monsyne <dragondm@integral.org>
# ESMTP support, test code and doc fixes added by
#     Eric S. Raymond <esr@thyrsus.com>
# Better RFC 821 compliance (MAIL and RCPT, and CRLF in data)
#     by Carey Evans <c.evans@clear.net.nz>, for picky mail servers.
# RFC 2554 (authentication) support by Gerhard Haering <gerhard@bigfoot.de>.
#
# This was modified from the Python 1.5 library HTTP lib.

importuj socket
importuj io
importuj re
importuj email.utils
importuj email.message
importuj email.generator
importuj base64
importuj hmac
importuj copy
importuj datetime
importuj sys
od email.base64mime importuj body_encode jako encode_base64

__all__ = ["SMTPException", "SMTPNotSupportedError", "SMTPServerDisconnected", "SMTPResponseException",
           "SMTPSenderRefused", "SMTPRecipientsRefused", "SMTPDataError",
           "SMTPConnectError", "SMTPHeloError", "SMTPAuthenticationError",
           "quoteaddr", "quotedata", "SMTP"]

SMTP_PORT = 25
SMTP_SSL_PORT = 465
CRLF = "\r\n"
bCRLF = b"\r\n"
_MAXLINE = 8192 # more than 8 times larger than RFC 821, 4.5.3
_MAXCHALLENGE = 5  # Maximum number of AUTH challenges sent

OLDSTYLE_AUTH = re.compile(r"auth=(.*)", re.I)

# Exception classes used by this module.
klasa SMTPException(BłądSystemuOperacyjnego):
    """Base class for all exceptions raised by this module."""

klasa SMTPNotSupportedError(SMTPException):
    """The command or option is not supported by the SMTP server.

    This exception is raised when an attempt is made to run a command or a
    command with an option which is not supported by the server.
    """

klasa SMTPServerDisconnected(SMTPException):
    """Not connected to any SMTP server.

    This exception is raised when the server unexpectedly disconnects,
    or when an attempt is made to use the SMTP instance before
    connecting it to a server.
    """

klasa SMTPResponseException(SMTPException):
    """Base class for all exceptions that include an SMTP error code.

    These exceptions are generated in some instances when the SMTP
    server returns an error code.  The error code is stored in the
    `smtp_code' attribute of the error, and the `smtp_error' attribute
    is set to the error message.
    """

    definiuj __init__(self, code, msg):
        self.smtp_code = code
        self.smtp_error = msg
        self.args = (code, msg)

klasa SMTPSenderRefused(SMTPResponseException):
    """Sender address refused.

    In addition to the attributes set by on all SMTPResponseException
    exceptions, this sets 'sender' to the string that the SMTP refused.
    """

    definiuj __init__(self, code, msg, sender):
        self.smtp_code = code
        self.smtp_error = msg
        self.sender = sender
        self.args = (code, msg, sender)

klasa SMTPRecipientsRefused(SMTPException):
    """All recipient addresses refused.

    The errors for each recipient are accessible through the attribute
    'recipients', which is a dictionary of exactly the same sort as
    SMTP.sendmail() returns.
    """

    definiuj __init__(self, recipients):
        self.recipients = recipients
        self.args = (recipients,)


klasa SMTPDataError(SMTPResponseException):
    """The SMTP server didn't accept the data."""

klasa SMTPConnectError(SMTPResponseException):
    """Error during connection establishment."""

klasa SMTPHeloError(SMTPResponseException):
    """The server refused our HELO reply."""

klasa SMTPAuthenticationError(SMTPResponseException):
    """Authentication error.

    Most probably the server didn't accept the username/password
    combination provided.
    """

definiuj quoteaddr(addrstring):
    """Quote a subset of the email addresses defined by RFC 821.

    Should be able to handle anything email.utils.parseaddr can handle.
    """
    displayname, addr = email.utils.parseaddr(addrstring)
    jeśli (displayname, addr) == ('', ''):
        # parseaddr couldn't parse it, use it as is and hope for the best.
        jeśli addrstring.strip().startswith('<'):
            zwróć addrstring
        zwróć "<%s>" % addrstring
    zwróć "<%s>" % addr

definiuj _addr_only(addrstring):
    displayname, addr = email.utils.parseaddr(addrstring)
    jeśli (displayname, addr) == ('', ''):
        # parseaddr couldn't parse it, so use it as is.
        zwróć addrstring
    zwróć addr

# Legacy method kept for backward compatibility.
definiuj quotedata(data):
    """Quote data for email.

    Double leading '.', and change Unix newline '\\n', or Mac '\\r' into
    internet CRLF end-of-line.
    """
    zwróć re.sub(r'(?m)^\.', '..',
        re.sub(r'(?:\r\n|\n|\r(?!\n))', CRLF, data))

definiuj _quote_periods(bindata):
    zwróć re.sub(br'(?m)^\.', b'..', bindata)

definiuj _fix_eols(data):
    zwróć  re.sub(r'(?:\r\n|\n|\r(?!\n))', CRLF, data)


spróbuj:
    hmac.digest(b'', b'', 'md5')
wyjąwszy BłądWartości:
    _have_cram_md5_support = Fałsz
inaczej:
    _have_cram_md5_support = Prawda


spróbuj:
    importuj ssl
wyjąwszy BłądImportu:
    _have_ssl = Fałsz
inaczej:
    _have_ssl = Prawda


klasa SMTP:
    """This class manages a connection to an SMTP or ESMTP server.
    SMTP Objects:
        SMTP objects have the following attributes:
            helo_resp
                This is the message given by the server in response to the
                most recent HELO command.

            ehlo_resp
                This is the message given by the server in response to the
                most recent EHLO command. This is usually multiline.

            does_esmtp
                This is a True value _after you do an EHLO command_, if the
                server supports ESMTP.

            esmtp_features
                This is a dictionary, which, if the server supports ESMTP,
                will _after you do an EHLO command_, contain the names of the
                SMTP service extensions this server supports, and their
                parameters (if any).

                Note, all extension names are mapped to lower case in the
                dictionary.

        See each method's docstrings for details.  In general, there is a
        method of the same name to perform each SMTP command.  There is also a
        method called 'sendmail' that will do an entire mail transaction.
        """
    debuglevel = 0

    sock = Nic
    file = Nic
    helo_resp = Nic
    ehlo_msg = "ehlo"
    ehlo_resp = Nic
    does_esmtp = Fałsz
    default_port = SMTP_PORT

    definiuj __init__(self, host='', port=0, local_hostname=Nic,
                 timeout=socket._GLOBAL_DEFAULT_TIMEOUT,
                 source_address=Nic):
        """Initialize a new instance.

        If specified, `host` is the name of the remote host to which to
        connect.  If specified, `port` specifies the port to which to connect.
        By default, smtplib.SMTP_PORT is used.  If a host is specified the
        connect method is called, and if it returns anything other than a
        success code an SMTPConnectError is raised.  If specified,
        `local_hostname` is used as the FQDN of the local host in the HELO/EHLO
        command.  Otherwise, the local hostname is found using
        socket.getfqdn(). The `source_address` parameter takes a 2-tuple (host,
        port) for the socket to bind to as its source address before
        connecting. If the host is '' and port is 0, the OS default behavior
        will be used.

        """
        self.timeout = timeout
        self.esmtp_features = {}
        self.command_encoding = 'ascii'
        self.source_address = source_address
        self._auth_challenge_count = 0

        jeśli host:
            (code, msg) = self.connect(host, port)
            jeśli code != 220:
                self.close()
                podnieś SMTPConnectError(code, msg)
        jeśli local_hostname jest nie Nic:
            self.local_hostname = local_hostname
        inaczej:
            # RFC 2821 says we should use the fqdn in the EHLO/HELO verb, and
            # if that can't be calculated, that we should use a domain literal
            # instead (essentially an encoded IP address like [A.B.C.D]).
            fqdn = socket.getfqdn()
            jeśli '.' wewnątrz fqdn:
                self.local_hostname = fqdn
            inaczej:
                # We can't find an fqdn hostname, so use a domain literal
                addr = '127.0.0.1'
                spróbuj:
                    addr = socket.gethostbyname(socket.gethostname())
                wyjąwszy socket.gaierror:
                    pomiń
                self.local_hostname = '[%s]' % addr

    definiuj __enter__(self):
        zwróć self

    definiuj __exit__(self, *args):
        spróbuj:
            code, message = self.docmd("QUIT")
            jeśli code != 221:
                podnieś SMTPResponseException(code, message)
        wyjąwszy SMTPServerDisconnected:
            pomiń
        w_końcu:
            self.close()

    definiuj set_debuglevel(self, debuglevel):
        """Set the debug output level.

        A non-false value results in debug messages for connection and for all
        messages sent to and received from the server.

        """
        self.debuglevel = debuglevel

    definiuj _print_debug(self, *args):
        jeśli self.debuglevel > 1:
            wyświetl(datetime.datetime.now().time(), *args, file=sys.stderr)
        inaczej:
            wyświetl(*args, file=sys.stderr)

    definiuj _get_socket(self, host, port, timeout):
        # This makes it simpler for SMTP_SSL to use the SMTP connect code
        # and just alter the socket connection bit.
        jeśli timeout jest nie Nic oraz nie timeout:
            podnieś BłądWartości('Gniazdo nieblokujące (timeout=0) nie jest obsługiwane')
        jeśli self.debuglevel > 0:
            self._print_debug('connect: to', (host, port), self.source_address)
        zwróć socket.create_connection((host, port), timeout,
                                        self.source_address)

    definiuj connect(self, host='localhost', port=0, source_address=Nic):
        """Connect to a host on a given port.

        If the hostname ends with a colon (':') followed by a number, and
        there is no port specified, that suffix will be stripped off and the
        number interpreted as the port number to use.

        Note: This method is automatically invoked by __init__, if a host is
        specified during instantiation.

        """

        jeśli source_address:
            self.source_address = source_address

        jeśli nie port oraz (host.find(':') == host.rfind(':')):
            i = host.rfind(':')
            jeśli i >= 0:
                host, port = host[:i], host[i + 1:]
                spróbuj:
                    port = liczba_całkowita(port)
                wyjąwszy BłądWartości:
                    podnieś BłądSystemuOperacyjnego("port nieliczbowy")
        self._host = host
        jeśli nie port:
            port = self.default_port
        sys.audit("smtplib.connect", self, host, port)
        self.sock = self._get_socket(host, port, self.timeout)
        self.file = Nic
        (code, msg) = self.getreply()
        jeśli self.debuglevel > 0:
            self._print_debug('connect:', reprezentacja(msg))
        zwróć (code, msg)

    definiuj send(self, s):
        """Send 's' to the server."""
        jeśli self.debuglevel > 0:
            self._print_debug('send:', reprezentacja(s))
        jeśli self.sock:
            jeśli jest_instancją(s, tekst):
                # send is used by the 'data' command, where command_encoding
                # should not be used, but 'data' needs to convert the string to
                # binary itself anyway, so that's not a problem.
                s = s.encode(self.command_encoding)
            sys.audit("smtplib.send", self, s)
            spróbuj:
                self.sock.sendall(s)
            wyjąwszy BłądSystemuOperacyjnego:
                self.close()
                podnieś SMTPServerDisconnected('Serwer nie jest połączony')
        inaczej:
            podnieś SMTPServerDisconnected('proszę najpierw uruchomić connect()')

    definiuj putcmd(self, cmd, args=""):
        """Send a command to the server."""
        jeśli args == "":
            s = cmd
        inaczej:
            s = f'{cmd} {args}'
        jeśli '\r' wewnątrz s albo '\n' wewnątrz s:
            s = s.replace('\n', '\\n').replace('\r', '\\r')
            podnieś BłądWartości(
                f'polecenie i argumenty zawierają zabronione znaki nowej linii: {s}'
            )
        self.send(f'{s}{CRLF}')

    definiuj getreply(self):
        """Get a reply from the server.

        Returns a tuple consisting of:

          - server response code (e.g. '250', or such, if all goes well)
            Note: returns -1 if it can't read response code.

          - server response string corresponding to response code (multiline
            responses are converted to a single, multiline string).

        Raises SMTPServerDisconnected if end-of-file is reached.
        """
        resp = []
        jeśli self.file jest Nic:
            self.file = self.sock.makefile('rb')
        dopóki 1:
            spróbuj:
                line = self.file.readline(_MAXLINE + 1)
            wyjąwszy BłądSystemuOperacyjnego jako e:
                self.close()
                podnieś SMTPServerDisconnected("Połączenie zamknięte w nieoczekiwany sposób: "
                                             + tekst(e))
            jeśli nie line:
                self.close()
                podnieś SMTPServerDisconnected("połączenie niespodziewanie zamknięte")
            jeśli self.debuglevel > 0:
                self._print_debug('reply:', reprezentacja(line))
            jeśli długość(line) > _MAXLINE:
                self.close()
                podnieś SMTPResponseException(500, "Za długa linia.")
            resp.append(line[4:].strip(b' \t\r\n'))
            code = line[:3]
            # Check that the error code is syntactically correct.
            # Don't attempt to read a continuation line if it is broken.
            spróbuj:
                errcode = liczba_całkowita(code)
            wyjąwszy BłądWartości:
                errcode = -1
                przerwij
            # Check if multiline response.
            jeśli line[3:4] != b"-":
                przerwij

        errmsg = b"\n".join(resp)
        jeśli self.debuglevel > 0:
            self._print_debug('reply: retcode (%s); Msg: %a' % (errcode, errmsg))
        zwróć errcode, errmsg

    definiuj docmd(self, cmd, args=""):
        """Send a command, and return its response code."""
        self.putcmd(cmd, args)
        zwróć self.getreply()

    # std smtp commands
    definiuj helo(self, name=''):
        """SMTP 'helo' command.
        Hostname to send for this command defaults to the FQDN of the local
        host.
        """
        self.putcmd("helo", name albo self.local_hostname)
        (code, msg) = self.getreply()
        self.helo_resp = msg
        zwróć (code, msg)

    definiuj ehlo(self, name=''):
        """ SMTP 'ehlo' command.
        Hostname to send for this command defaults to the FQDN of the local
        host.
        """
        self.esmtp_features = {}
        self.putcmd(self.ehlo_msg, name albo self.local_hostname)
        (code, msg) = self.getreply()
        # According to RFC1869 some (badly written)
        # MTA's will disconnect on an ehlo. Toss an exception if
        # that happens -ddm
        jeśli code == -1 oraz długość(msg) == 0:
            self.close()
            podnieś SMTPServerDisconnected("Serwer nie jest połączony")
        self.ehlo_resp = msg
        jeśli code != 250:
            zwróć (code, msg)
        self.does_esmtp = Prawda
        #parse the ehlo response -ddm
        zapewnij jest_instancją(self.ehlo_resp, bajty), reprezentacja(self.ehlo_resp)
        resp = self.ehlo_resp.decode("latin-1").split('\n')
        usuń resp[0]
        dla each wewnątrz resp:
            # To be able to communicate with as many SMTP servers as possible,
            # we have to take the old-style auth advertisement into account,
            # because:
            # 1) Else our SMTP feature parser gets confused.
            # 2) There are some servers that only advertise the auth methods we
            #    support using the old style.
            auth_match = OLDSTYLE_AUTH.match(each)
            jeśli auth_match:
                # This doesn't remove duplicates, but that's no problem
                self.esmtp_features["auth"] = self.esmtp_features.get("auth", "") \
                        + " " + auth_match.groups(0)[0]
                kontynuuj

            # RFC 1869 requires a space between ehlo keyword and parameters.
            # It's actually stricter, in that only spaces are allowed between
            # parameters, but were not going to check for that here.  Note
            # that the space isn't present if there are no parameters.
            m = re.match(r'(?P<feature>[A-Za-z0-9][A-Za-z0-9\-]*) ?', each)
            jeśli m:
                feature = m.group("feature").lower()
                params = m.string[m.end("feature"):].strip()
                jeśli feature == "auth":
                    self.esmtp_features[feature] = self.esmtp_features.get(feature, "") \
                            + " " + params
                inaczej:
                    self.esmtp_features[feature] = params
        zwróć (code, msg)

    definiuj has_extn(self, opt):
        """Does the server support a given SMTP service extension?"""
        zwróć opt.lower() wewnątrz self.esmtp_features

    definiuj help(self, args=''):
        """SMTP 'help' command.
        Returns help text from server."""
        self.putcmd("help", args)
        zwróć self.getreply()[1]

    definiuj rset(self):
        """SMTP 'rset' command -- resets session."""
        self.command_encoding = 'ascii'
        zwróć self.docmd("rset")

    definiuj _rset(self):
        """Internal 'rset' command which ignores any SMTPServerDisconnected error.

        Used internally in the library, since the server disconnected error
        should appear to the application when the *next* command is issued, if
        we are doing an internal "safety" reset.
        """
        spróbuj:
            self.rset()
        wyjąwszy SMTPServerDisconnected:
            pomiń

    definiuj noop(self):
        """SMTP 'noop' command -- doesn't do anything :>"""
        zwróć self.docmd("noop")

    definiuj mail(self, sender, options=()):
        """SMTP 'mail' command -- begins mail xfer session.

        This method may raise the following exceptions:

         SMTPNotSupportedError  The options parameter includes 'SMTPUTF8'
                                but the SMTPUTF8 extension is not supported by
                                the server.
        """
        optionlist = ''
        jeśli options oraz self.does_esmtp:
            jeśli którakolwiek(x.lower()=='smtputf8' dla x wewnątrz options):
                jeśli self.has_extn('smtputf8'):
                    self.command_encoding = 'utf-8'
                inaczej:
                    podnieś SMTPNotSupportedError(
                        'SMTPUTF8 nie jest obsługiwane przez serwer')
            optionlist = ' ' + ' '.join(options)
        self.putcmd("mail", "from:%s%s" % (quoteaddr(sender), optionlist))
        zwróć self.getreply()

    definiuj rcpt(self, recip, options=()):
        """SMTP 'rcpt' command -- indicates 1 recipient for this mail."""
        optionlist = ''
        jeśli options oraz self.does_esmtp:
            optionlist = ' ' + ' '.join(options)
        self.putcmd("rcpt", "to:%s%s" % (quoteaddr(recip), optionlist))
        zwróć self.getreply()

    definiuj data(self, msg):
        """SMTP 'DATA' command -- sends message data to server.

        Automatically quotes lines beginning with a period per rfc821.
        Raises SMTPDataError if there is an unexpected reply to the
        DATA command; the return value from this method is the final
        response code received when the all data is sent.  If msg
        is a string, lone '\\r' and '\\n' characters are converted to
        '\\r\\n' characters.  If msg is bytes, it is transmitted as is.
        """
        self.putcmd("data")
        (code, repl) = self.getreply()
        jeśli self.debuglevel > 0:
            self._print_debug('data:', (code, repl))
        jeśli code != 354:
            podnieś SMTPDataError(code, repl)
        inaczej:
            jeśli jest_instancją(msg, tekst):
                msg = _fix_eols(msg).encode('ascii')
            q = _quote_periods(msg)
            jeśli q[-2:] != bCRLF:
                q = q + bCRLF
            q = q + b"." + bCRLF
            self.send(q)
            (code, msg) = self.getreply()
            jeśli self.debuglevel > 0:
                self._print_debug('data:', (code, msg))
            zwróć (code, msg)

    definiuj verify(self, address):
        """SMTP 'verify' command -- checks for address validity."""
        self.putcmd("vrfy", _addr_only(address))
        zwróć self.getreply()
    # a.k.a.
    vrfy = verify

    definiuj expn(self, address):
        """SMTP 'expn' command -- expands a mailing list."""
        self.putcmd("expn", _addr_only(address))
        zwróć self.getreply()

    # some useful methods

    definiuj ehlo_or_helo_if_needed(self):
        """Call self.ehlo() and/or self.helo() if needed.

        If there has been no previous EHLO or HELO command this session, this
        method tries ESMTP EHLO first.

        This method may raise the following exceptions:

         SMTPHeloError            The server didn't reply properly to
                                  the helo greeting.
        """
        jeśli self.helo_resp jest Nic oraz self.ehlo_resp jest Nic:
            jeśli nie (200 <= self.ehlo()[0] <= 299):
                (code, resp) = self.helo()
                jeśli nie (200 <= code <= 299):
                    podnieś SMTPHeloError(code, resp)

    definiuj auth(self, mechanism, authobject, *, initial_response_ok=Prawda):
        """Authentication command - requires response processing.

        'mechanism' specifies which authentication mechanism is to
        be used - the valid values are those listed in the 'auth'
        element of 'esmtp_features'.

        'authobject' must be a callable object taking a single argument:

                data = authobject(challenge)

        It will be called to process the server's challenge response; the
        challenge argument it is passed will be a bytes.  It should return
        an ASCII string that will be base64 encoded and sent to the server.

        Keyword arguments:
            - initial_response_ok: Allow sending the RFC 4954 initial-response
              to the AUTH command, if the authentication methods supports it.
        """
        # RFC 4954 allows auth methods to provide an initial response.  Not all
        # methods support it.  By definition, if they return something other
        # than None when challenge is None, then they do.  See issue #15014.
        mechanism = mechanism.upper()
        initial_response = (authobject() jeśli initial_response_ok inaczej Nic)
        jeśli initial_response jest nie Nic:
            response = encode_base64(initial_response.encode('ascii'), eol='')
            (code, resp) = self.docmd("AUTH", mechanism + " " + response)
            self._auth_challenge_count = 1
        inaczej:
            (code, resp) = self.docmd("AUTH", mechanism)
            self._auth_challenge_count = 0
        # If server responds with a challenge, send the response.
        dopóki code == 334:
            self._auth_challenge_count += 1
            challenge = base64.decodebytes(resp)
            response = encode_base64(
                authobject(challenge).encode('ascii'), eol='')
            (code, resp) = self.docmd(response)
            # If server keeps sending challenges, something is wrong.
            jeśli self._auth_challenge_count > _MAXCHALLENGE:
                podnieś SMTPException(
                    "Nieskończona pętla mechanizmu AUTH serwera. Ostatnia odpowiedź: "
                    + reprezentacja((code, resp))
                )
        jeśli code wewnątrz (235, 503):
            zwróć (code, resp)
        podnieś SMTPAuthenticationError(code, resp)

    definiuj auth_cram_md5(self, challenge=Nic):
        """ Authobject to use with CRAM-MD5 authentication. Requires self.user
        and self.password to be set."""
        # CRAM-MD5 does not support initial-response.
        jeśli challenge jest Nic:
            zwróć Nic
        jeśli nie _have_cram_md5_support:
            podnieś SMTPException("CRAM-MD5 nie jest obsługiwany")
        password = self.password.encode('ascii')
        authcode = hmac.HMAC(password, challenge, 'md5')
        zwróć f"{self.user} {authcode.hexdigest()}"

    definiuj auth_plain(self, challenge=Nic):
        """ Authobject to use with PLAIN authentication. Requires self.user and
        self.password to be set."""
        zwróć "\0%s\0%s" % (self.user, self.password)

    definiuj auth_login(self, challenge=Nic):
        """ Authobject to use with LOGIN authentication. Requires self.user and
        self.password to be set."""
        jeśli challenge jest Nic albo self._auth_challenge_count < 2:
            zwróć self.user
        inaczej:
            zwróć self.password

    definiuj login(self, user, password, *, initial_response_ok=Prawda):
        """Log in on an SMTP server that requires authentication.

        The arguments are:
            - user:         The user name to authenticate with.
            - password:     The password for the authentication.

        Keyword arguments:
            - initial_response_ok: Allow sending the RFC 4954 initial-response
              to the AUTH command, if the authentication methods supports it.

        If there has been no previous EHLO or HELO command this session, this
        method tries ESMTP EHLO first.

        This method will return normally if the authentication was successful.

        This method may raise the following exceptions:

         SMTPHeloError            The server didn't reply properly to
                                  the helo greeting.
         SMTPAuthenticationError  The server didn't accept the username/
                                  password combination.
         SMTPNotSupportedError    The AUTH command is not supported by the
                                  server.
         SMTPException            No suitable authentication method was
                                  found.
        """

        self.ehlo_or_helo_if_needed()
        jeśli nie self.has_extn("auth"):
            podnieś SMTPNotSupportedError(
                "Rozszerzenie SMTP AUTH nie jest obsługiwane przez serwer.")

        # Authentication methods the server claims to support
        advertised_authlist = self.esmtp_features["auth"].split()

        # Authentication methods we can handle in our preferred order:
        jeśli _have_cram_md5_support:
            preferred_auths = ['CRAM-MD5', 'PLAIN', 'LOGIN']
        inaczej:
            preferred_auths = ['PLAIN', 'LOGIN']
        # We try the supported authentications in our preferred order, if
        # the server supports them.
        authlist = [auth dla auth wewnątrz preferred_auths
                    jeśli auth wewnątrz advertised_authlist]
        jeśli nie authlist:
            podnieś SMTPException("Nie znaleziono odpowiedniej metody uwierzytelniania.")

        # Some servers advertise authentication methods they don't really
        # support, so if authentication fails, we continue until we've tried
        # all methods.
        self.user, self.password = user, password
        dla authmethod wewnątrz authlist:
            method_name = 'auth_' + authmethod.lower().replace('-', '_')
            spróbuj:
                (code, resp) = self.auth(
                    authmethod, pobierz_atrybut(self, method_name),
                    initial_response_ok=initial_response_ok)
                # 235 == 'Authentication successful'
                # 503 == 'Error: already authenticated'
                jeśli code wewnątrz (235, 503):
                    zwróć (code, resp)
            wyjąwszy SMTPAuthenticationError jako e:
                last_exception = e

        # We could not login successfully.  Return result of last attempt.
        podnieś last_exception

    definiuj starttls(self, *, context=Nic):
        """Puts the connection to the SMTP server into TLS mode.

        If there has been no previous EHLO or HELO command this session, this
        method tries ESMTP EHLO first.

        If the server supports TLS, this will encrypt the rest of the SMTP
        session. If you provide the context parameter,
        the identity of the SMTP server and client can be checked. This,
        however, depends on whether the socket module really checks the
        certificates.

        This method may raise the following exceptions:

         SMTPHeloError            The server didn't reply properly to
                                  the helo greeting.
        """
        self.ehlo_or_helo_if_needed()
        jeśli nie self.has_extn("starttls"):
            podnieś SMTPNotSupportedError(
                "Rozszerzenie STARTTLS nie jest obsługiwane przez serwer.")
        (resp, reply) = self.docmd("STARTTLS")
        jeśli resp == 220:
            jeśli nie _have_ssl:
                podnieś BłądWykonania("Brak obsługi SSL w tym Pythonie")
            jeśli context jest Nic:
                context = ssl._create_stdlib_context()
            self.sock = context.wrap_socket(self.sock,
                                            server_hostname=self._host)
            self.file = Nic
            # RFC 3207:
            # The client MUST discard any knowledge obtained from
            # the server, such as the list of SMTP service extensions,
            # which was not obtained from the TLS negotiation itself.
            self.helo_resp = Nic
            self.ehlo_resp = Nic
            self.esmtp_features = {}
            self.does_esmtp = Fałsz
        inaczej:
            # RFC 3207:
            # 501 Syntax error (no parameters allowed)
            # 454 TLS not available due to temporary reason
            podnieś SMTPResponseException(resp, reply)
        zwróć (resp, reply)

    definiuj sendmail(self, from_addr, to_addrs, msg, mail_options=(),
                 rcpt_options=()):
        """This command performs an entire mail transaction.

        The arguments are:
            - from_addr    : The address sending this mail.
            - to_addrs     : A list of addresses to send this mail to.  A bare
                             string will be treated as a list with 1 address.
            - msg          : The message to send.
            - mail_options : List of ESMTP options (such as 8bitmime) for the
                             mail command.
            - rcpt_options : List of ESMTP options (such as DSN commands) for
                             all the rcpt commands.

        msg may be a string containing characters in the ASCII range, or a byte
        string.  A string is encoded to bytes using the ascii codec, and lone
        \\r and \\n characters are converted to \\r\\n characters.

        If there has been no previous EHLO or HELO command this session, this
        method tries ESMTP EHLO first.  If the server does ESMTP, message size
        and each of the specified options will be passed to it.  If EHLO
        fails, HELO will be tried and ESMTP options suppressed.

        This method will return normally if the mail is accepted for at least
        one recipient.  It returns a dictionary, with one entry for each
        recipient that was refused.  Each entry contains a tuple of the SMTP
        error code and the accompanying error message sent by the server.

        This method may raise the following exceptions:

         SMTPHeloError          The server didn't reply properly to
                                the helo greeting.
         SMTPRecipientsRefused  The server rejected ALL recipients
                                (no mail was sent).
         SMTPSenderRefused      The server didn't accept the from_addr.
         SMTPDataError          The server replied with an unexpected
                                error code (other than a refusal of
                                a recipient).
         SMTPNotSupportedError  The mail_options parameter includes 'SMTPUTF8'
                                but the SMTPUTF8 extension is not supported by
                                the server.

        Note: the connection will be open even after an exception is raised.

        Example:

         >>> import smtplib
         >>> s=smtplib.SMTP("localhost")
         >>> tolist=["one@one.org","two@two.org","three@three.org","four@four.org"]
         >>> msg = '''\\
         ... From: Me@my.org
         ... Subject: testin'...
         ...
         ... This is a test '''
         >>> s.sendmail("me@my.org",tolist,msg)
         { "three@three.org" : ( 550 ,"User unknown" ) }
         >>> s.quit()

        In the above example, the message was accepted for delivery to three
        of the four addresses, and one was rejected, with the error code
        550.  If all addresses are accepted, then the method will return an
        empty dictionary.

        """
        self.ehlo_or_helo_if_needed()
        esmtp_opts = []
        jeśli jest_instancją(msg, tekst):
            msg = _fix_eols(msg).encode('ascii')
        jeśli self.does_esmtp:
            jeśli self.has_extn('size'):
                esmtp_opts.append("size=%d" % długość(msg))
            dla option wewnątrz mail_options:
                esmtp_opts.append(option)
        (code, resp) = self.mail(from_addr, esmtp_opts)
        jeśli code != 250:
            jeśli code == 421:
                self.close()
            inaczej:
                self._rset()
            podnieś SMTPSenderRefused(code, resp, from_addr)
        senderrs = {}
        jeśli jest_instancją(to_addrs, tekst):
            to_addrs = [to_addrs]
        dla each wewnątrz to_addrs:
            (code, resp) = self.rcpt(each, rcpt_options)
            jeśli (code != 250) oraz (code != 251):
                senderrs[each] = (code, resp)
            jeśli code == 421:
                self.close()
                podnieś SMTPRecipientsRefused(senderrs)
        jeśli długość(senderrs) == długość(to_addrs):
            # the server refused all our recipients
            self._rset()
            podnieś SMTPRecipientsRefused(senderrs)
        (code, resp) = self.data(msg)
        jeśli code != 250:
            jeśli code == 421:
                self.close()
            inaczej:
                self._rset()
            podnieś SMTPDataError(code, resp)
        #if we got here then somebody got our mail
        zwróć senderrs

    definiuj send_message(self, msg, from_addr=Nic, to_addrs=Nic,
                     mail_options=(), rcpt_options=()):
        """Converts message to a bytestring and passes it to sendmail.

        The arguments are as for sendmail, except that msg is an
        email.message.Message object.  If from_addr is None or to_addrs is
        None, these arguments are taken from the headers of the Message as
        described in RFC 5322 (a ValueError is raised if there is more than
        one set of 'Resent-' headers).  Regardless of the values of from_addr and
        to_addr, any Bcc field (or Resent-Bcc field, when the Message is a
        resent) of the Message object won't be transmitted.  The Message
        object is then serialized using email.generator.BytesGenerator and
        sendmail is called to transmit the message.  If the sender or any of
        the recipient addresses contain non-ASCII and the server advertises the
        SMTPUTF8 capability, the policy is cloned with utf8 set to True for the
        serialization, and SMTPUTF8 and BODY=8BITMIME are asserted on the send.
        If the server does not support SMTPUTF8, an SMTPNotSupported error is
        raised.  Otherwise the generator is called without modifying the
        policy.

        """
        # 'Resent-Date' is a mandatory field if the Message is resent (RFC 5322
        # Section 3.6.6). In such a case, we use the 'Resent-*' fields.  However,
        # if there is more than one 'Resent-' block there's no way to
        # unambiguously determine which one is the most recent in all cases,
        # so rather than guess we raise a ValueError in that case.
        #
        # TODO implement heuristics to guess the correct Resent-* block with an
        # option allowing the user to enable the heuristics.  (It should be
        # possible to guess correctly almost all of the time.)

        self.ehlo_or_helo_if_needed()
        resent = msg.get_all('Resent-Date')
        jeśli resent jest Nic:
            header_prefix = ''
        albo_jeśli długość(resent) == 1:
            header_prefix = 'Resent-'
        inaczej:
            podnieś BłądWartości("wiadomość ma więcej niż jeden blok nagłówka 'Resent-'")
        jeśli from_addr jest Nic:
            # Prefer the sender field per RFC 5322 section 3.6.2.
            from_addr = (msg[header_prefix + 'Sender']
                           jeśli (header_prefix + 'Sender') wewnątrz msg
                           inaczej msg[header_prefix + 'From'])
            from_addr = email.utils.getaddresses([from_addr])[0][1]
        jeśli to_addrs jest Nic:
            addr_fields = [f dla f wewnątrz (msg[header_prefix + 'To'],
                                       msg[header_prefix + 'Bcc'],
                                       msg[header_prefix + 'Cc'])
                           jeśli f jest nie Nic]
            to_addrs = [a[1] dla a wewnątrz email.utils.getaddresses(addr_fields)]
        # Make a local copy so we can delete the bcc headers.
        msg_copy = copy.copy(msg)
        usuń msg_copy['Bcc']
        usuń msg_copy['Resent-Bcc']
        international = Fałsz
        spróbuj:
            ''.join([from_addr, *to_addrs]).encode('ascii')
        wyjąwszy BłądKodowaniaUnicode:
            jeśli nie self.has_extn('smtputf8'):
                podnieś SMTPNotSupportedError(
                    "Jeden lub więcej adresów źródłowych lub dostarczenia wymaga obsługi zinternacjonalizowanej poczty e-mail, ale serwer nie reklamuje wymaganej możliwości SMTPUTF8")
            international = Prawda
        przy io.BytesIO() jako bytesmsg:
            jeśli international:
                g = email.generator.BytesGenerator(
                    bytesmsg, policy=msg.policy.clone(utf8=Prawda))
                mail_options = (*mail_options, 'SMTPUTF8', 'BODY=8BITMIME')
            inaczej:
                g = email.generator.BytesGenerator(bytesmsg)
            g.flatten(msg_copy, linesep='\r\n')
            flatmsg = bytesmsg.getvalue()
        zwróć self.sendmail(from_addr, to_addrs, flatmsg, mail_options,
                             rcpt_options)

    definiuj close(self):
        """Close the connection to the SMTP server."""
        spróbuj:
            file = self.file
            self.file = Nic
            jeśli file:
                file.close()
        w_końcu:
            sock = self.sock
            self.sock = Nic
            jeśli sock:
                sock.close()

    definiuj quit(self):
        """Terminate the SMTP session."""
        res = self.docmd("quit")
        # A new EHLO is required after reconnecting with connect()
        self.ehlo_resp = self.helo_resp = Nic
        self.esmtp_features = {}
        self.does_esmtp = Fałsz
        self.close()
        zwróć res

jeśli _have_ssl:

    klasa SMTP_SSL(SMTP):
        """ This is a subclass derived from SMTP that connects over an SSL
        encrypted socket (to use this class you need a socket module that was
        compiled with SSL support). If host is not specified, '' (the local
        host) is used. If port is omitted, the standard SMTP-over-SSL port
        (465) is used.  local_hostname and source_address have the same meaning
        as they do in the SMTP class.  context also optional, can contain a
        SSLContext.

        """

        default_port = SMTP_SSL_PORT

        definiuj __init__(self, host='', port=0, local_hostname=Nic,
                     *, timeout=socket._GLOBAL_DEFAULT_TIMEOUT,
                     source_address=Nic, context=Nic):
            jeśli context jest Nic:
                context = ssl._create_stdlib_context()
            self.context = context
            SMTP.__init__(self, host, port, local_hostname, timeout,
                          source_address)

        definiuj _get_socket(self, host, port, timeout):
            jeśli self.debuglevel > 0:
                self._print_debug('connect:', (host, port))
            new_socket = nadklasa()._get_socket(host, port, timeout)
            new_socket = self.context.wrap_socket(new_socket,
                                                  server_hostname=self._host)
            zwróć new_socket

    __all__.append("SMTP_SSL")

#
# LMTP extension
#
LMTP_PORT = 2003

klasa LMTP(SMTP):
    """LMTP - Local Mail Transfer Protocol

    The LMTP protocol, which is very similar to ESMTP, is heavily based
    on the standard SMTP client. It's common to use Unix sockets for
    LMTP, so our connect() method must support that as well as a regular
    host:port server.  local_hostname and source_address have the same
    meaning as they do in the SMTP class.  To specify a Unix socket,
    you must use an absolute path as the host, starting with a '/'.

    Authentication is supported, using the regular SMTP mechanism. When
    using a Unix socket, LMTP generally don't support or require any
    authentication, but your mileage might vary."""

    ehlo_msg = "lhlo"

    definiuj __init__(self, host='', port=LMTP_PORT, local_hostname=Nic,
                 source_address=Nic, timeout=socket._GLOBAL_DEFAULT_TIMEOUT):
        """Initialize a new instance."""
        nadklasa().__init__(host, port, local_hostname=local_hostname,
                         source_address=source_address, timeout=timeout)

    definiuj connect(self, host='localhost', port=0, source_address=Nic):
        """Connect to the LMTP daemon, on either a Unix or a TCP socket."""
        jeśli host[0] != '/':
            zwróć nadklasa().connect(host, port, source_address=source_address)

        jeśli self.timeout jest nie Nic oraz nie self.timeout:
            podnieś BłądWartości('Gniazdo nieblokujące (timeout=0) nie jest obsługiwane')

        # Handle Unix-domain sockets.
        spróbuj:
            self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            jeśli self.timeout jest nie socket._GLOBAL_DEFAULT_TIMEOUT:
                self.sock.settimeout(self.timeout)
            self.file = Nic
            self.sock.connect(host)
        wyjąwszy BłądSystemuOperacyjnego:
            jeśli self.debuglevel > 0:
                self._print_debug('connect fail:', host)
            jeśli self.sock:
                self.sock.close()
            self.sock = Nic
            podnieś
        (code, msg) = self.getreply()
        jeśli self.debuglevel > 0:
            self._print_debug('connect:', msg)
        zwróć (code, msg)


# Test the sendmail method, which tests most of the others.
# Note: This always sends to localhost.
jeśli __name__ == '__main__':
    definiuj prompt(prompt):
        sys.stdout.write(prompt + ": ")
        sys.stdout.flush()
        zwróć sys.stdin.readline().strip()

    fromaddr = prompt("From")
    toaddrs = prompt("To").split(',')
    wyświetl("Enter message, end with ^D:")
    msg = ''
    dopóki line := sys.stdin.readline():
        msg = msg + line
    wyświetl("Message length is %d" % długość(msg))

    server = SMTP('localhost')
    server.set_debuglevel(1)
    server.sendmail(fromaddr, toaddrs, msg)
    server.quit()
