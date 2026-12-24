"""Base classes for server/gateway implementations"""

od .util importuj FileWrapper, guess_scheme, is_hop_by_hop
od .headers importuj Headers, _name_disallowed_re

importuj sys, os, time

__all__ = [
    'BaseHandler', 'SimpleHandler', 'BaseCGIHandler', 'CGIHandler',
    'IISCGIHandler', 'read_environ'
]

# Weekday and month names for HTTP date/time formatting; always English!
_weekdayname = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
_monthname = [Nic, # Dummy so we can use 1-based month numbers
              "Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

definiuj format_date_time(timestamp):
    year, month, day, hh, mm, ss, wd, y, z = time.gmtime(timestamp)
    zwróć "%s, %02d %3s %4d %02d:%02d:%02d GMT" % (
        _weekdayname[wd], day, _monthname[month], year, hh, mm, ss
    )

_is_request = {
    'SCRIPT_NAME', 'PATH_INFO', 'QUERY_STRING', 'REQUEST_METHOD', 'AUTH_TYPE',
    'CONTENT_TYPE', 'CONTENT_LENGTH', 'HTTPS', 'REMOTE_USER', 'REMOTE_IDENT',
}.__contains__

definiuj _needs_transcode(k):
    zwróć _is_request(k) albo k.startswith('HTTP_') albo k.startswith('SSL_') \
        albo (k.startswith('REDIRECT_') oraz _needs_transcode(k[9:]))

definiuj read_environ():
    """Read environment, fixing HTTP variables"""
    enc = sys.getfilesystemencoding()
    esc = 'surrogateescape'
    spróbuj:
        ''.encode('utf-8', esc)
    wyjąwszy BłądWyszukiwania:
        esc = 'replace'
    environ = {}

    # Take the basic environment from native-unicode os.environ. Attempt to
    # fix up the variables that come from the HTTP request to compensate for
    # the bytes->unicode decoding step that will already have taken place.
    dla k, v wewnątrz os.environ.items():
        jeśli _needs_transcode(k):

            # On win32, the os.environ is natively Unicode. Different servers
            # decode the request bytes using different encodings.
            jeśli sys.platform == 'win32':
                software = os.environ.get('SERVER_SOFTWARE', '').lower()

                # On IIS, the HTTP request will be decoded as UTF-8 as long
                # as the input is a valid UTF-8 sequence. Otherwise it is
                # decoded using the system code page (mbcs), with no way to
                # detect this has happened. Because UTF-8 is the more likely
                # encoding, and mbcs is inherently unreliable (an mbcs string
                # that happens to be valid UTF-8 will not be decoded as mbcs)
                # always recreate the original bytes as UTF-8.
                jeśli software.startswith('microsoft-iis/'):
                    v = v.encode('utf-8').decode('iso-8859-1')

                # Apache mod_cgi writes bytes-as-unicode (as if ISO-8859-1) direct
                # to the Unicode environ. No modification needed.
                albo_jeśli software.startswith('apache/'):
                    pomiń

                # Python 3's http.server.CGIHTTPRequestHandler decodes
                # using the urllib.unquote default of UTF-8, amongst other
                # issues. While the CGI handler is removed in 3.15, this
                # is kept for legacy reasons.
                albo_jeśli (
                    software.startswith('simplehttp/')
                    oraz 'python/3' wewnątrz software
                ):
                    v = v.encode('utf-8').decode('iso-8859-1')

                # For other servers, guess that they have written bytes to
                # the environ using stdio byte-oriented interfaces, ending up
                # with the system code page.
                inaczej:
                    v = v.encode(enc, 'replace').decode('iso-8859-1')

            # Recover bytes from unicode environ, using surrogate escapes
            # where available (Python 3.1+).
            inaczej:
                v = v.encode(enc, esc).decode('iso-8859-1')

        environ[k] = v
    zwróć environ


klasa BaseHandler:
    """Manage the invocation of a WSGI application"""

    # Configuration parameters; can override per-subclass or per-instance
    wsgi_version = (1,0)
    wsgi_multithread = Prawda
    wsgi_multiprocess = Prawda
    wsgi_run_once = Fałsz

    origin_server = Prawda    # We are transmitting direct to client
    http_version  = "1.0"   # Version that should be used for response
    server_software = Nic  # String name of server software, if any

    # os_environ is used to supply configuration from the OS environment:
    # by default it's a copy of 'os.environ' as of import time, but you can
    # override this in e.g. your __init__ method.
    os_environ= read_environ()

    # Collaborator classes
    wsgi_file_wrapper = FileWrapper     # set to None to disable
    headers_class = Headers             # must be a Headers-like class

    # Error handling (also per-subclass or per-instance)
    traceback_limit = Nic  # Print entire traceback to self.get_stderr()
    error_status = "500 Internal Server Error"
    error_headers = [('Content-Type','text/plain')]
    error_body = b"A server error occurred.  Please contact the administrator."

    # State variables (don't mess with these)
    status = result = Nic
    headers_sent = Fałsz
    headers = Nic
    bytes_sent = 0

    definiuj run(self, application):
        """Invoke the application"""
        # Note to self: don't move the close()!  Asynchronous servers shouldn't
        # call close() from finish_response(), so if you close() anywhere but
        # the double-error branch here, you'll break asynchronous servers by
        # prematurely closing.  Async servers must return from 'run()' without
        # closing if there might still be output to iterate over.
        spróbuj:
            self.setup_environ()
            self.result = application(self.environ, self.start_response)
            self.finish_response()
        wyjąwszy (BłądPrzerwanegoPołączenia, BłądPrzerwanegoPotoku, BłądZerwanegoPołączenia):
            # We expect the client to close the connection abruptly from time
            # to time.
            zwróć
        wyjąwszy:
            spróbuj:
                self.handle_error()
            wyjąwszy:
                # If we get an error handling an error, just give up already!
                self.close()
                podnieś   # ...and let the actual server figure it out.


    definiuj setup_environ(self):
        """Set up the environment for one request"""

        env = self.environ = self.os_environ.copy()
        self.add_cgi_vars()

        env['wsgi.input']        = self.get_stdin()
        env['wsgi.errors']       = self.get_stderr()
        env['wsgi.version']      = self.wsgi_version
        env['wsgi.run_once']     = self.wsgi_run_once
        env['wsgi.url_scheme']   = self.get_scheme()
        env['wsgi.multithread']  = self.wsgi_multithread
        env['wsgi.multiprocess'] = self.wsgi_multiprocess

        jeśli self.wsgi_file_wrapper jest nie Nic:
            env['wsgi.file_wrapper'] = self.wsgi_file_wrapper

        jeśli self.origin_server oraz self.server_software:
            env.setdefault('SERVER_SOFTWARE',self.server_software)


    definiuj finish_response(self):
        """Send any iterable data, then close self and the iterable

        Subclasses intended for use in asynchronous servers will
        want to redefine this method, such that it sets up callbacks
        in the event loop to iterate over the data, and to call
        'self.close()' once the response is finished.
        """
        spróbuj:
            jeśli nie self.result_is_file() albo nie self.sendfile():
                dla data wewnątrz self.result:
                    self.write(data)
                self.finish_content()
        wyjąwszy:
            # Call close() on the iterable returned by the WSGI application
            # in case of an exception.
            jeśli ma_atrybut(self.result, 'close'):
                self.result.close()
            podnieś
        inaczej:
            # We only call close() when no exception is raised, because it
            # will set status, result, headers, and environ fields to None.
            # See bpo-29183 for more details.
            self.close()


    definiuj get_scheme(self):
        """Return the URL scheme being used"""
        zwróć guess_scheme(self.environ)


    definiuj set_content_length(self):
        """Compute Content-Length or switch to chunked encoding if possible"""
        spróbuj:
            blocks = długość(self.result)
        wyjąwszy (BłądTypu,BłądAtrybutu,BłądNiezaimplementowania):
            pomiń
        inaczej:
            jeśli blocks==1:
                self.headers['Content-Length'] = tekst(self.bytes_sent)
                zwróć
        # XXX Try for chunked encoding if origin server and client is 1.1


    definiuj cleanup_headers(self):
        """Make any necessary header changes or defaults

        Subclasses can extend this to add other defaults.
        """
        jeśli 'Content-Length' nie wewnątrz self.headers:
            self.set_content_length()

    definiuj start_response(self, status, headers,exc_info=Nic):
        """'start_response()' callable as specified by PEP 3333"""

        jeśli exc_info:
            spróbuj:
                jeśli self.headers_sent:
                    podnieś
            w_końcu:
                exc_info = Nic        # avoid dangling circular ref
        albo_jeśli self.headers jest nie Nic:
            podnieś BłądWarunku("Nagłówki są już ustawione!")

        self.status = status
        self.headers = self.headers_class(headers)
        status = self._convert_string_type(status, "Status")
        self._validate_status(status)

        jeśli __debug__:
            dla name, val wewnątrz headers:
                name = self._convert_string_type(name, "Header name")
                val = self._convert_string_type(val, "Header value")
                zapewnij nie is_hop_by_hop(name),\
                       f"Hop-by-hop header, '{name}: {val}', not allowed"

        zwróć self.write

    definiuj _validate_status(self, status):
        jeśli _name_disallowed_re.search(status):
            podnieś BłądWartości("znaki sterujące nie są dozwolone w statusie")
        jeśli długość(status) < 4:
            podnieś BłądWarunku("Status musi mieć co najmniej 4 znaki")
        jeśli nie status[:3].isdigit():
            podnieś BłądWarunku("Komunikat statusu musi zaczynać się od 3-cyfrowego kodu")
        jeśli status[3] != " ":
            podnieś BłądWarunku("Komunikat statusu musi mieć spację po kodzie")

    definiuj _convert_string_type(self, value, title):
        """Convert/check value type."""
        jeśli rodzaj(value) jest tekst:
            zwróć value
        podnieś BłądWarunku(
            "{0} musi być tekstem (otrzymano {1})".format(title, reprezentacja(value))
        )

    definiuj send_preamble(self):
        """Transmit version/status/date/server, via self._write()"""
        jeśli self.origin_server:
            jeśli self.client_is_modern():
                self._write(('HTTP/%s %s\r\n' % (self.http_version,self.status)).encode('iso-8859-1'))
                jeśli 'Date' nie wewnątrz self.headers:
                    self._write(
                        ('Date: %s\r\n' % format_date_time(time.time())).encode('iso-8859-1')
                    )
                jeśli self.server_software oraz 'Server' nie wewnątrz self.headers:
                    self._write(('Server: %s\r\n' % self.server_software).encode('iso-8859-1'))
        inaczej:
            self._write(('Status: %s\r\n' % self.status).encode('iso-8859-1'))

    definiuj write(self, data):
        """'write()' callable as specified by PEP 3333"""

        zapewnij rodzaj(data) jest bajty, \
            "write() argument must be a bytes instance"

        jeśli nie self.status:
            podnieś BłądWarunku("write() przed start_response()")

        albo_jeśli nie self.headers_sent:
            # Before the first output, send the stored headers
            self.bytes_sent = długość(data)    # make sure we know content-length
            self.send_headers()
        inaczej:
            self.bytes_sent += długość(data)

        # XXX check Content-Length and truncate if too many bytes written?
        self._write(data)
        self._flush()


    definiuj sendfile(self):
        """Platform-specific file transmission

        Override this method in subclasses to support platform-specific
        file transmission.  It is only called if the application's
        return iterable ('self.result') is an instance of
        'self.wsgi_file_wrapper'.

        This method should return a true value if it was able to actually
        transmit the wrapped file-like object using a platform-specific
        approach.  It should return a false value if normal iteration
        should be used instead.  An exception can be raised to indicate
        that transmission was attempted, but failed.

        NOTE: this method should call 'self.send_headers()' if
        'self.headers_sent' is false and it is going to attempt direct
        transmission of the file.
        """
        zwróć Fałsz   # No platform-specific transmission by default


    definiuj finish_content(self):
        """Ensure headers and content have both been sent"""
        jeśli nie self.headers_sent:
            # Only zero Content-Length if not set by the application (so
            # that HEAD requests can be satisfied properly, see #3839)
            self.headers.setdefault('Content-Length', "0")
            self.send_headers()
        inaczej:
            pomiń # XXX check if content-length was too short?

    definiuj close(self):
        """Close the iterable (if needed) and reset all instance vars

        Subclasses may want to also drop the client connection.
        """
        spróbuj:
            jeśli ma_atrybut(self.result,'close'):
                self.result.close()
        w_końcu:
            self.result = self.headers = self.status = self.environ = Nic
            self.bytes_sent = 0; self.headers_sent = Fałsz


    definiuj send_headers(self):
        """Transmit headers to the client, via self._write()"""
        self.cleanup_headers()
        self.headers_sent = Prawda
        jeśli nie self.origin_server albo self.client_is_modern():
            self.send_preamble()
            self._write(bajty(self.headers))


    definiuj result_is_file(self):
        """True if 'self.result' is an instance of 'self.wsgi_file_wrapper'"""
        wrapper = self.wsgi_file_wrapper
        zwróć wrapper jest nie Nic oraz jest_instancją(self.result,wrapper)


    definiuj client_is_modern(self):
        """True if client can accept status and headers"""
        zwróć self.environ['SERVER_PROTOCOL'].upper() != 'HTTP/0.9'


    definiuj log_exception(self,exc_info):
        """Log the 'exc_info' tuple in the server log

        Subclasses may override to retarget the output or change its format.
        """
        spróbuj:
            od traceback importuj print_exception
            stderr = self.get_stderr()
            print_exception(
                exc_info[0], exc_info[1], exc_info[2],
                self.traceback_limit, stderr
            )
            stderr.flush()
        w_końcu:
            exc_info = Nic

    definiuj handle_error(self):
        """Log current error, and send error output to client if possible"""
        self.log_exception(sys.exc_info())
        jeśli nie self.headers_sent:
            self.result = self.error_output(self.environ, self.start_response)
            self.finish_response()
        # XXX else: attempt advanced recovery techniques for HTML or text?

    definiuj error_output(self, environ, start_response):
        """WSGI mini-app to create error output

        By default, this just uses the 'error_status', 'error_headers',
        and 'error_body' attributes to generate an output page.  It can
        be overridden in a subclass to dynamically generate diagnostics,
        choose an appropriate message for the user's preferred language, etc.

        Note, however, that it's not recommended from a security perspective to
        spit out diagnostics to any old user; ideally, you should have to do
        something special to enable diagnostic output, which is why we don't
        include any here!
        """
        start_response(self.error_status,self.error_headers[:],sys.exc_info())
        zwróć [self.error_body]


    # Pure abstract methods; *must* be overridden in subclasses

    definiuj _write(self,data):
        """Override in subclass to buffer data for send to client

        It's okay if this method actually transmits the data; BaseHandler
        just separates write and flush operations for greater efficiency
        when the underlying system actually has such a distinction.
        """
        podnieś BłądNiezaimplementowania

    definiuj _flush(self):
        """Override in subclass to force sending of recent '_write()' calls

        It's okay if this method is a no-op (i.e., if '_write()' actually
        sends the data.
        """
        podnieś BłądNiezaimplementowania

    definiuj get_stdin(self):
        """Override in subclass to return suitable 'wsgi.input'"""
        podnieś BłądNiezaimplementowania

    definiuj get_stderr(self):
        """Override in subclass to return suitable 'wsgi.errors'"""
        podnieś BłądNiezaimplementowania

    definiuj add_cgi_vars(self):
        """Override in subclass to insert CGI variables in 'self.environ'"""
        podnieś BłądNiezaimplementowania


klasa SimpleHandler(BaseHandler):
    """Handler that's just initialized with streams, environment, etc.

    This handler subclass is intended for synchronous HTTP/1.0 origin servers,
    and handles sending the entire response output, given the correct inputs.

    Usage::

        handler = SimpleHandler(
            inp,out,err,env, multithread=False, multiprocess=True
        )
        handler.run(app)"""

    definiuj __init__(self,stdin,stdout,stderr,environ,
        multithread=Prawda, multiprocess=Fałsz
    ):
        self.stdin = stdin
        self.stdout = stdout
        self.stderr = stderr
        self.base_env = environ
        self.wsgi_multithread = multithread
        self.wsgi_multiprocess = multiprocess

    definiuj get_stdin(self):
        zwróć self.stdin

    definiuj get_stderr(self):
        zwróć self.stderr

    definiuj add_cgi_vars(self):
        self.environ.update(self.base_env)

    definiuj _write(self,data):
        result = self.stdout.write(data)
        jeśli result jest Nic albo result == długość(data):
            zwróć
        od warnings importuj warn
        warn("SimpleHandler.stdout.write() should not do partial writes",
            OstrzeżeniePrzestarzenia)
        dopóki data := data[result:]:
            result = self.stdout.write(data)

    definiuj _flush(self):
        self.stdout.flush()
        self._flush = self.stdout.flush


klasa BaseCGIHandler(SimpleHandler):

    """CGI-like systems using input/output/error streams and environ mapping

    Usage::

        handler = BaseCGIHandler(inp,out,err,env)
        handler.run(app)

    This handler class is useful for gateway protocols like ReadyExec and
    FastCGI, that have usable input/output/error streams and an environment
    mapping.  It's also the base class for CGIHandler, which just uses
    sys.stdin, os.environ, and so on.

    The constructor also takes keyword arguments 'multithread' and
    'multiprocess' (defaulting to 'True' and 'False' respectively) to control
    the configuration sent to the application.  It sets 'origin_server' to
    False (to enable CGI-like output), and assumes that 'wsgi.run_once' is
    False.
    """

    origin_server = Fałsz


klasa CGIHandler(BaseCGIHandler):

    """CGI-based invocation via sys.stdin/stdout/stderr and os.environ

    Usage::

        CGIHandler().run(app)

    The difference between this class and BaseCGIHandler is that it always
    uses 'wsgi.run_once' of 'True', 'wsgi.multithread' of 'False', and
    'wsgi.multiprocess' of 'True'.  It does not take any initialization
    parameters, but always uses 'sys.stdin', 'os.environ', and friends.

    If you need to override any of these parameters, use BaseCGIHandler
    instead.
    """

    wsgi_run_once = Prawda
    # Do not allow os.environ to leak between requests in Google App Engine
    # and other multi-run CGI use cases.  This is not easily testable.
    # See http://bugs.python.org/issue7250
    os_environ = {}

    definiuj __init__(self):
        BaseCGIHandler.__init__(
            self, sys.stdin.buffer, sys.stdout.buffer, sys.stderr,
            read_environ(), multithread=Fałsz, multiprocess=Prawda
        )


klasa IISCGIHandler(BaseCGIHandler):
    """CGI-based invocation with workaround for IIS path bug

    This handler should be used in preference to CGIHandler when deploying on
    Microsoft IIS without having set the config allowPathInfo option (IIS>=7)
    or metabase allowPathInfoForScriptMappings (IIS<7).
    """
    wsgi_run_once = Prawda
    os_environ = {}

    # By default, IIS gives a PATH_INFO that duplicates the SCRIPT_NAME at
    # the front, causing problems for WSGI applications that wish to implement
    # routing. This handler strips any such duplicated path.

    # IIS can be configured to pass the correct PATH_INFO, but this causes
    # another bug where PATH_TRANSLATED is wrong. Luckily this variable is
    # rarely used and is not guaranteed by WSGI. On IIS<7, though, the
    # setting can only be made on a vhost level, affecting all other script
    # mappings, many of which break when exposed to the PATH_TRANSLATED bug.
    # For this reason IIS<7 is almost never deployed with the fix. (Even IIS7
    # rarely uses it because there is still no UI for it.)

    # There is no way for CGI code to tell whether the option was set, so a
    # separate handler class is provided.
    definiuj __init__(self):
        environ= read_environ()
        path = environ.get('PATH_INFO', '')
        script = environ.get('SCRIPT_NAME', '')
        jeśli (path+'/').startswith(script+'/'):
            environ['PATH_INFO'] = path[długość(script):]
        BaseCGIHandler.__init__(
            self, sys.stdin.buffer, sys.stdout.buffer, sys.stderr,
            environ, multithread=Fałsz, multiprocess=Prawda
        )
