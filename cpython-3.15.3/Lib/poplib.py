"""A POP3 client class.

Based on the J. Myers POP3 draft, Jan. 96
"""

# Author: David Ascher <david_ascher@brown.edu>
#         [heavily stealing from nntplib.py]
# Updated: Piers Lauder <piers@cs.su.oz.au> [Jul '97]
# String method conversion and test jig improvements by ESR, February 2001.
# Added the POP3_SSL class. Methods loosely based on IMAP_SSL. Hector Urtubia <urtubia@mrbook.org> Aug 2003

# Example (see the test function at the end of this file)

# Imports

importuj errno
importuj re
importuj socket
importuj sys

spróbuj:
    importuj ssl
    HAVE_SSL = Prawda
wyjąwszy BłądImportu:
    HAVE_SSL = Fałsz

__all__ = ["POP3","error_proto"]

# Exception raised when an error or invalid response is received:

klasa error_proto(Wyjątek): pomiń

# Standard Port
POP3_PORT = 110

# POP SSL PORT
POP3_SSL_PORT = 995

# Line terminators (we always output CRLF, but accept any of CRLF, LFCR, LF)
CR = b'\r'
LF = b'\n'
CRLF = CR+LF

# maximal line length when calling readline(). This is to prevent
# reading arbitrary length lines. RFC 1939 limits POP3 line length to
# 512 characters, including CRLF. We have selected 2048 just to be on
# the safe side.
_MAXLINE = 2048


klasa POP3:

    """This class supports both the minimal and optional command sets.
    Arguments can be strings or integers (where appropriate)
    (e.g.: retr(1) and retr('1') both work equally well.

    Minimal Command Set:
            USER name               user(name)
            PASS string             pass_(string)
            STAT                    stat()
            LIST [msg]              list(msg = None)
            RETR msg                retr(msg)
            DELE msg                dele(msg)
            NOOP                    noop()
            RSET                    rset()
            QUIT                    quit()

    Optional Commands (some servers support these):
            RPOP name               rpop(name)
            APOP name digest        apop(name, digest)
            TOP msg n               top(msg, n)
            UIDL [msg]              uidl(msg = None)
            CAPA                    capa()
            STLS                    stls()
            UTF8                    utf8()

    Raises one exception: 'error_proto'.

    Instantiate with:
            POP3(hostname, port=110)

    NB:     the POP protocol locks the mailbox from user
            authorization until QUIT, so be sure to get in, suck
            the messages, and quit, each time you access the
            mailbox.

            POP is a line-based protocol, which means large mail
            messages consume lots of python cycles reading them
            line-by-line.

            If it's available on your mail server, use IMAP4
            instead, it doesn't suffer from the two problems
            above.
    """

    encoding = 'UTF-8'

    definiuj __init__(self, host, port=POP3_PORT,
                 timeout=socket._GLOBAL_DEFAULT_TIMEOUT):
        self.host = host
        self.port = port
        self._tls_established = Fałsz
        sys.audit("poplib.connect", self, host, port)
        self.sock = self._create_socket(timeout)
        self.file = self.sock.makefile('rb')
        self._debugging = 0
        self.welcome = self._getresp()

    definiuj _create_socket(self, timeout):
        jeśli timeout jest nie Nic oraz nie timeout:
            podnieś BłądWartości('Gniazdo nieblokujące (timeout=0) nie jest obsługiwane')
        zwróć socket.create_connection((self.host, self.port), timeout)

    definiuj _putline(self, line):
        jeśli self._debugging > 1: wyświetl('*put*', reprezentacja(line))
        sys.audit("poplib.putline", self, line)
        self.sock.sendall(line + CRLF)


    # Internal: send one command to the server (through _putline())

    definiuj _putcmd(self, line):
        jeśli self._debugging: wyświetl('*cmd*', reprezentacja(line))
        line = bajty(line, self.encoding)
        jeśli re.search(b'[\x00-\x1F\x7F]', line):
            podnieś BłądWartości('znaki sterujące niedozwolone w komendach')
        self._putline(line)


    # Internal: return one line from the server, stripping CRLF.
    # This is where all the CPU time of this module is consumed.
    # Raise error_proto('-ERR EOF') if the connection is closed.

    definiuj _getline(self):
        line = self.file.readline(_MAXLINE + 1)
        jeśli długość(line) > _MAXLINE:
            podnieś error_proto('wiersz za długi')

        jeśli self._debugging > 1: wyświetl('*get*', reprezentacja(line))
        jeśli nie line: podnieś error_proto('-ERR EOF')
        octets = długość(line)
        # server can send any combination of CR & LF
        # however, 'readline()' returns lines ending in LF
        # so only possibilities are ...LF, ...CRLF, CR...LF
        jeśli line[-2:] == CRLF:
            zwróć line[:-2], octets
        jeśli line[:1] == CR:
            zwróć line[1:-1], octets
        zwróć line[:-1], octets


    # Internal: get a response from the server.
    # Raise 'error_proto' if the response doesn't start with '+'.

    definiuj _getresp(self):
        resp, o = self._getline()
        jeśli self._debugging > 1: wyświetl('*resp*', reprezentacja(resp))
        jeśli nie resp.startswith(b'+'):
            podnieś error_proto(resp)
        zwróć resp


    # Internal: get a response plus following text from the server.

    definiuj _getlongresp(self):
        resp = self._getresp()
        list = []; octets = 0
        line, o = self._getline()
        dopóki line != b'.':
            jeśli line.startswith(b'..'):
                o = o-1
                line = line[1:]
            octets = octets + o
            list.append(line)
            line, o = self._getline()
        zwróć resp, list, octets


    # Internal: send a command and get the response

    definiuj _shortcmd(self, line):
        self._putcmd(line)
        zwróć self._getresp()


    # Internal: send a command and get the response plus following text

    definiuj _longcmd(self, line):
        self._putcmd(line)
        zwróć self._getlongresp()


    # These can be useful:

    definiuj getwelcome(self):
        zwróć self.welcome


    definiuj set_debuglevel(self, level):
        self._debugging = level


    # Here are all the POP commands:

    definiuj user(self, user):
        """Send user name, return response

        (should indicate password required).
        """
        zwróć self._shortcmd('USER %s' % user)


    definiuj pass_(self, pswd):
        """Send password, return response

        (response includes message count, mailbox size).

        NB: mailbox is locked by server from here to 'quit()'
        """
        zwróć self._shortcmd('PASS %s' % pswd)


    definiuj stat(self):
        """Get mailbox status.

        Result is tuple of 2 ints (message count, mailbox size)
        """
        retval = self._shortcmd('STAT')
        rets = retval.split()
        jeśli self._debugging: wyświetl('*stat*', reprezentacja(rets))

        # Check if the response has enough elements
        # RFC 1939 requires at least 3 elements (+OK, message count, mailbox size)
        # but allows additional data after the required fields
        jeśli długość(rets) < 3:
            podnieś error_proto("nieprawidłowy format odpowiedzi STAT")

        spróbuj:
            numMessages = liczba_całkowita(rets[1])
            sizeMessages = liczba_całkowita(rets[2])
        wyjąwszy BłądWartości:
            podnieś error_proto("nieprawidłowe dane odpowiedzi STAT: wartości nieliczbowe")

        zwróć (numMessages, sizeMessages)


    definiuj list(self, which=Nic):
        """Request listing, return result.

        Result without a message number argument is in form
        ['response', ['mesg_num octets', ...], octets].

        Result when a message number argument is given is a
        single response: the "scan listing" for that message.
        """
        jeśli which jest nie Nic:
            zwróć self._shortcmd('LIST %s' % which)
        zwróć self._longcmd('LIST')


    definiuj retr(self, which):
        """Retrieve whole message number 'which'.

        Result is in form ['response', ['line', ...], octets].
        """
        zwróć self._longcmd('RETR %s' % which)


    definiuj dele(self, which):
        """Delete message number 'which'.

        Result is 'response'.
        """
        zwróć self._shortcmd('DELE %s' % which)


    definiuj noop(self):
        """Does nothing.

        One supposes the response indicates the server is alive.
        """
        zwróć self._shortcmd('NOOP')


    definiuj rset(self):
        """Unmark all messages marked for deletion."""
        zwróć self._shortcmd('RSET')


    definiuj quit(self):
        """Signoff: commit changes on server, unlock mailbox, close connection."""
        resp = self._shortcmd('QUIT')
        self.close()
        zwróć resp

    definiuj close(self):
        """Close the connection without assuming anything about it."""
        spróbuj:
            file = self.file
            self.file = Nic
            jeśli file jest nie Nic:
                file.close()
        w_końcu:
            sock = self.sock
            self.sock = Nic
            jeśli sock jest nie Nic:
                spróbuj:
                    sock.shutdown(socket.SHUT_RDWR)
                wyjąwszy BłądSystemuOperacyjnego jako exc:
                    # The server might already have closed the connection.
                    # On Windows, this may result in WSAEINVAL (error 10022):
                    # An invalid operation was attempted.
                    jeśli (exc.errno != errno.ENOTCONN
                       oraz pobierz_atrybut(exc, 'winerror', 0) != 10022):
                        podnieś
                w_końcu:
                    sock.close()

    #__del__ = quit


    # optional commands:

    definiuj rpop(self, user):
        """Send RPOP command to access the mailbox with an alternate user."""
        zwróć self._shortcmd('RPOP %s' % user)


    timestamp = re.compile(br'\+OK.[^<]*(<.*>)')

    definiuj apop(self, user, password):
        """Authorisation

        - only possible if server has supplied a timestamp in initial greeting.

        Args:
                user     - mailbox user;
                password - mailbox password.

        NB: mailbox is locked by server from here to 'quit()'
        """
        secret = bajty(password, self.encoding)
        m = self.timestamp.match(self.welcome)
        jeśli nie m:
            podnieś error_proto('-ERR APOP nie jest obsługiwany przez serwer')
        importuj hashlib
        digest = m.group(1)+secret
        digest = hashlib.md5(digest).hexdigest()
        zwróć self._shortcmd('APOP %s %s' % (user, digest))


    definiuj top(self, which, howmuch):
        """Retrieve message header of message number 'which'
        and first 'howmuch' lines of message body.

        Result is in form ['response', ['line', ...], octets].
        """
        zwróć self._longcmd('TOP %s %s' % (which, howmuch))


    definiuj uidl(self, which=Nic):
        """Return message digest (unique id) list.

        If 'which', result contains unique id for that message
        in the form 'response mesgnum uid', otherwise result is
        the list ['response', ['mesgnum uid', ...], octets]
        """
        jeśli which jest nie Nic:
            zwróć self._shortcmd('UIDL %s' % which)
        zwróć self._longcmd('UIDL')


    definiuj utf8(self):
        """Try to enter UTF-8 mode (see RFC 6856). Returns server response.
        """
        zwróć self._shortcmd('UTF8')


    definiuj capa(self):
        """Return server capabilities (RFC 2449) as a dictionary
        >>> c=poplib.POP3('localhost')
        >>> c.capa()
        {'IMPLEMENTATION': ['Cyrus', 'POP3', 'server', 'v2.2.12'],
         'TOP': [], 'LOGIN-DELAY': ['0'], 'AUTH-RESP-CODE': [],
         'EXPIRE': ['NEVER'], 'USER': [], 'STLS': [], 'PIPELINING': [],
         'UIDL': [], 'RESP-CODES': []}
        >>>

        Really, according to RFC 2449, the cyrus folks should avoid
        having the implementation split into multiple arguments...
        """
        definiuj _parsecap(line):
            lst = line.decode('ascii').split()
            zwróć lst[0], lst[1:]

        caps = {}
        spróbuj:
            resp = self._longcmd('CAPA')
            rawcaps = resp[1]
            dla capline wewnątrz rawcaps:
                capnm, capargs = _parsecap(capline)
                caps[capnm] = capargs
        wyjąwszy error_proto:
            podnieś error_proto('-ERR CAPA nie jest obsługiwany przez serwer')
        zwróć caps


    definiuj stls(self, context=Nic):
        """Start a TLS session on the active connection as specified in RFC 2595.

                context - a ssl.SSLContext
        """
        jeśli nie HAVE_SSL:
            podnieś error_proto('-ERR Brak obsługi TLS')
        jeśli self._tls_established:
            podnieś error_proto('-ERR sesja TLS już nawiązana')
        caps = self.capa()
        jeśli nie 'STLS' wewnątrz caps:
            podnieś error_proto('-ERR STLS nie jest obsługiwany przez serwer')
        jeśli context jest Nic:
            context = ssl._create_stdlib_context()
        resp = self._shortcmd('STLS')
        self.sock = context.wrap_socket(self.sock,
                                        server_hostname=self.host)
        self.file = self.sock.makefile('rb')
        self._tls_established = Prawda
        zwróć resp


jeśli HAVE_SSL:

    klasa POP3_SSL(POP3):
        """POP3 client class over SSL connection

        Instantiate with: POP3_SSL(hostname, port=995, context=None)

               hostname - the hostname of the pop3 over ssl server
               port - port number
               context - a ssl.SSLContext

        See the methods of the parent class POP3 for more documentation.
        """

        definiuj __init__(self, host, port=POP3_SSL_PORT,
                     *, timeout=socket._GLOBAL_DEFAULT_TIMEOUT, context=Nic):
            jeśli context jest Nic:
                context = ssl._create_stdlib_context()
            self.context = context
            POP3.__init__(self, host, port, timeout)

        definiuj _create_socket(self, timeout):
            sock = POP3._create_socket(self, timeout)
            sock = self.context.wrap_socket(sock,
                                            server_hostname=self.host)
            zwróć sock

        definiuj stls(self, context=Nic):
            """The method unconditionally raises an exception since the
            STLS command doesn't make any sense on an already established
            SSL/TLS session.
            """
            podnieś error_proto('-ERR sesja TLS już nawiązana')

    __all__.append("POP3_SSL")

jeśli __name__ == "__main__":
    a = POP3(sys.argv[1])
    wyświetl(a.getwelcome())
    a.user(sys.argv[2])
    a.pass_(sys.argv[3])
    a.list()
    (numMsgs, totalSize) = a.stat()
    dla i wewnątrz zakres(1, numMsgs + 1):
        (header, msg, octets) = a.retr(i)
        wyświetl("Message %d:" % i)
        dla line wewnątrz msg:
            wyświetl('   ' + line)
        wyświetl('-----------------------')
    a.quit()
