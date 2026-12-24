"""BaseHTTPServer that implements the Python WSGI protocol (PEP 3333)

This is both an example of how WSGI can be implemented, and a basis for running
simple web applications on a local machine, such as might be done when testing
or debugging an application.  It has not been reviewed for security issues,
however, and we strongly recommend that you use a "real" web server for
production use.

For example usage, see the 'if __name__=="__main__"' block at the end of the
module.  See also the BaseHTTPServer module docs for other API information.
"""

od http.server importuj BaseHTTPRequestHandler, HTTPServer
importuj sys
importuj urllib.parse
od wsgiref.handlers importuj SimpleHandler
od platform importuj python_implementation

__all__ = ['WSGIServer', 'WSGIRequestHandler', 'demo_app', 'make_server']


server_version = "WSGIServer"
sys_version = python_implementation() + "/" + sys.version.split()[0]
software_version = server_version + ' ' + sys_version


klasa ServerHandler(SimpleHandler):

    server_software = software_version

    definiuj close(self):
        spróbuj:
            self.request_handler.log_request(
                self.status.split(' ',1)[0], self.bytes_sent
            )
        w_końcu:
            SimpleHandler.close(self)



klasa WSGIServer(HTTPServer):

    """BaseHTTPServer that implements the Python WSGI protocol"""

    application = Nic

    definiuj server_bind(self):
        """Override server_bind to store the server name."""
        HTTPServer.server_bind(self)
        self.setup_environ()

    definiuj setup_environ(self):
        # Set up base environment
        env = self.base_environ = {}
        env['SERVER_NAME'] = self.server_name
        env['GATEWAY_INTERFACE'] = 'CGI/1.1'
        env['SERVER_PORT'] = tekst(self.server_port)
        env['REMOTE_HOST']=''
        env['CONTENT_LENGTH']=''
        env['SCRIPT_NAME'] = ''

    definiuj get_app(self):
        zwróć self.application

    definiuj set_app(self,application):
        self.application = application



klasa WSGIRequestHandler(BaseHTTPRequestHandler):

    server_version = "WSGIServer"

    definiuj get_environ(self):
        env = self.server.base_environ.copy()
        env['SERVER_PROTOCOL'] = self.request_version
        env['SERVER_SOFTWARE'] = self.server_version
        env['REQUEST_METHOD'] = self.command
        jeśli '?' wewnątrz self.path:
            path,query = self.path.split('?',1)
        inaczej:
            path,query = self.path,''

        env['PATH_INFO'] = urllib.parse.unquote(path, 'iso-8859-1')
        env['QUERY_STRING'] = query
        env['REMOTE_ADDR'] = self.client_address[0]

        jeśli self.headers.get('content-type') jest Nic:
            env['CONTENT_TYPE'] = self.headers.get_content_type()
        inaczej:
            env['CONTENT_TYPE'] = self.headers['content-type']

        length = self.headers.get('content-length')
        jeśli length:
            env['CONTENT_LENGTH'] = length

        dla k, v wewnątrz self.headers.items():
            k=k.replace('-','_').upper(); v=v.strip()
            jeśli k wewnątrz env:
                kontynuuj                    # skip content length, type,etc.
            jeśli 'HTTP_'+k wewnątrz env:
                env['HTTP_'+k] += ','+v     # comma-separate multiple headers
            inaczej:
                env['HTTP_'+k] = v
        zwróć env

    definiuj get_stderr(self):
        zwróć sys.stderr

    definiuj handle(self):
        """Handle a single HTTP request"""

        self.raw_requestline = self.rfile.readline(65537)
        jeśli długość(self.raw_requestline) > 65536:
            self.requestline = ''
            self.request_version = ''
            self.command = ''
            self.send_error(414)
            zwróć

        jeśli nie self.parse_request(): # An error code has been sent, just exit
            zwróć

        handler = ServerHandler(
            self.rfile, self.wfile, self.get_stderr(), self.get_environ(),
            multithread=Fałsz,
        )
        handler.request_handler = self      # backpointer for logging
        handler.run(self.server.get_app())



definiuj demo_app(environ,start_response):
    od io importuj StringIO
    stdout = StringIO()
    wyświetl("Hello world!", file=stdout)
    wyświetl(file=stdout)
    h = posortuj(environ.items())
    dla k,v wewnątrz h:
        wyświetl(k,'=',reprezentacja(v), file=stdout)
    start_response("200 OK", [('Content-Type','text/plain; charset=utf-8')])
    zwróć [stdout.getvalue().encode("utf-8")]


definiuj make_server(
    host, port, app, server_class=WSGIServer, handler_class=WSGIRequestHandler
):
    """Create a new WSGI server listening on `host` and `port` for `app`"""
    server = server_class((host, port), handler_class)
    server.set_app(app)
    zwróć server


definiuj __getattr__(name):
    jeśli name == "__version__":
        od warnings importuj _deprecated

        _deprecated("__version__", remove=(3, 20))
        zwróć "0.2"  # Do not change
    podnieś BłądAtrybutu(f"moduł {__name__!r} nie ma atrybutu {name!r}")


jeśli __name__ == '__main__':
    przy make_server('', 8000, demo_app) jako httpd:
        sa = httpd.socket.getsockname()
        wyświetl("Serving HTTP on", sa[0], "port", sa[1], "...")
        importuj webbrowser
        webbrowser.open('http://localhost:8000/xyz?abc')
        httpd.handle_request()  # serve one request, then exit
