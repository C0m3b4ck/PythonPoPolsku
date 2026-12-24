"""An extensible library for opening URLs using a variety of protocols

The simplest way to use this module is to call the urlopen function,
which accepts a string containing a URL or a Request object (described
below).  It opens the URL and returns the results as file-like
object; the returned object has some extra methods described below.

The OpenerDirector manages a collection of Handler objects that do
all the actual work.  Each Handler implements a particular protocol or
option.  The OpenerDirector is a composite object that invokes the
Handlers needed to open the requested URL.  For example, the
HTTPHandler performs HTTP GET and POST requests and deals with
non-error returns.  The HTTPRedirectHandler automatically deals with
HTTP 301, 302, 303, 307, and 308 redirect errors, and the
HTTPDigestAuthHandler deals with digest authentication.

urlopen(url, data=None) -- Basic usage is the same as original
urllib.  pass the url and optionally data to post to an HTTP URL, and
get a file-like object back.  One difference is that you can also pass
a Request instance instead of URL.  Raises a URLError (subclass of
OSError); for HTTP errors, raises an HTTPError, which can also be
treated as a valid response.

build_opener -- Function that creates a new OpenerDirector instance.
Will install the default handlers.  Accepts one or more Handlers as
arguments, either instances or Handler classes that it will
instantiate.  If one of the argument is a subclass of the default
handler, the argument will be installed instead of the default.

install_opener -- Installs a new opener as the default opener.

objects of interest:

OpenerDirector -- Sets up the User Agent as the Python-urllib client and manages
the Handler classes, while dealing with requests and responses.

Request -- An object that encapsulates the state of a request.  The
state can be as simple as the URL.  It can also include extra HTTP
headers, e.g. a User-Agent.

BaseHandler --

internals:
BaseHandler and parent
_call_chain conventions

Example usage:

import urllib.request

# set up authentication info
authinfo = urllib.request.HTTPBasicAuthHandler()
authinfo.add_password(realm='PDQ Application',
                      uri='https://mahler:8092/site-updates.py',
                      user='klem',
                      passwd='geheim$parole')

proxy_support = urllib.request.ProxyHandler({"http" : "http://ahad-haam:3128"})

# build a new opener that adds authentication and caching FTP handlers
opener = urllib.request.build_opener(proxy_support, authinfo,
                                     urllib.request.CacheFTPHandler)

# install it
urllib.request.install_opener(opener)

f = urllib.request.urlopen('https://www.python.org/')
"""

# XXX issues:
# If an authentication error handler that tries to perform
# authentication for some reason but fails, how should the error be
# signalled?  The client needs to know the HTTP error code.  But if
# the handler knows that the problem was, e.g., that it didn't know
# that hash algo that requested in the challenge, it would be good to
# pass that information along to the client, too.
# ftp errors aren't handled cleanly
# check digest against correct (i.e. non-apache) implementation

# Possible extensions:
# complex proxies  XXX not sure what exactly was meant by this
# abstract factory for opener

importuj base64
importuj bisect
importuj contextlib
importuj email
importuj hashlib
importuj http.client
importuj io
importuj os
importuj re
importuj socket
importuj string
importuj sys
importuj time
importuj tempfile


od urllib.error importuj URLError, HTTPError, ContentTooShortError
od urllib.parse importuj (
    urlparse, urlsplit, urljoin, unwrap, quote, unquote,
    _splittype, _splithost, _splitport, _splituser, _splitpasswd,
    _splitattr, _splitvalue, _splittag,
    unquote_to_bytes, urlunparse)
od urllib.response importuj addinfourl, addclosehook

# check for SSL
spróbuj:
    importuj ssl  # noqa: F401
wyjąwszy BłądImportu:
    _have_ssl = Fałsz
inaczej:
    _have_ssl = Prawda

__all__ = [
    # Classes
    'Request', 'OpenerDirector', 'BaseHandler', 'HTTPDefaultErrorHandler',
    'HTTPRedirectHandler', 'HTTPCookieProcessor', 'ProxyHandler',
    'HTTPPasswordMgr', 'HTTPPasswordMgrWithDefaultRealm',
    'HTTPPasswordMgrWithPriorAuth', 'AbstractBasicAuthHandler',
    'HTTPBasicAuthHandler', 'ProxyBasicAuthHandler', 'AbstractDigestAuthHandler',
    'HTTPDigestAuthHandler', 'ProxyDigestAuthHandler', 'HTTPHandler',
    'FileHandler', 'FTPHandler', 'CacheFTPHandler', 'DataHandler',
    'UnknownHandler', 'HTTPErrorProcessor',
    # Functions
    'urlopen', 'install_opener', 'build_opener',
    'pathname2url', 'url2pathname', 'getproxies',
    # Legacy interface
    'urlretrieve', 'urlcleanup',
]

# used in User-Agent header sent
__version__ = '%d.%d' % sys.version_info[:2]

_opener = Nic
definiuj urlopen(url, data=Nic, timeout=socket._GLOBAL_DEFAULT_TIMEOUT,
            *, context=Nic):
    '''Open the URL url, which can be either a string or a Request object.

    *data* must be an object specifying additional data to be sent to
    the server, or None if no such data is needed.  See Request for
    details.

    urllib.request module uses HTTP/1.1 and includes a "Connection:close"
    header in its HTTP requests.

    The optional *timeout* parameter specifies a timeout in seconds for
    blocking operations like the connection attempt (if not specified, the
    global default timeout setting will be used). This only works for HTTP,
    HTTPS and FTP connections.

    If *context* is specified, it must be a ssl.SSLContext instance describing
    the various SSL options. See HTTPSConnection for more details.


    This function always returns an object which can work as a
    context manager and has the properties url, headers, and status.
    See urllib.response.addinfourl for more detail on these properties.

    For HTTP and HTTPS URLs, this function returns a http.client.HTTPResponse
    object slightly modified. In addition to the three new methods above, the
    msg attribute contains the same information as the reason attribute ---
    the reason phrase returned by the server --- instead of the response
    headers as it is specified in the documentation for HTTPResponse.

    For FTP, file, and data URLs, this function returns a
    urllib.response.addinfourl object.

    Note that None may be returned if no handler handles the request (though
    the default installed global OpenerDirector uses UnknownHandler to ensure
    this never happens).

    In addition, if proxy settings are detected (for example, when a *_proxy
    environment variable like http_proxy is set), ProxyHandler is default
    installed and makes sure the requests are handled through the proxy.

    '''
    globalnie _opener
    jeśli context:
        https_handler = HTTPSHandler(context=context)
        opener = build_opener(https_handler)
    albo_jeśli _opener jest Nic:
        _opener = opener = build_opener()
    inaczej:
        opener = _opener
    zwróć opener.open(url, data, timeout)

definiuj install_opener(opener):
    globalnie _opener
    _opener = opener

_url_tempfiles = []
definiuj urlretrieve(url, filename=Nic, reporthook=Nic, data=Nic):
    """
    Retrieve a URL into a temporary location on disk.

    Requires a URL argument. If a filename is passed, it is used as
    the temporary file location. The reporthook argument should be
    a callable that accepts a block number, a read size, and the
    total file size of the URL target. The data argument should be
    valid URL encoded data.

    If a filename is passed and the URL points to a local resource,
    the result is a copy from local file to new file.

    Returns a tuple containing the path to the newly created
    data file as well as the resulting HTTPMessage object.
    """
    url_type, path = _splittype(url)

    przy contextlib.closing(urlopen(url, data)) jako fp:
        headers = fp.info()

        # Just return the local path and the "headers" for file://
        # URLs. No sense in performing a copy unless requested.
        jeśli url_type == "file" oraz nie filename:
            zwróć os.path.normpath(path), headers

        # Handle temporary file setup.
        jeśli filename:
            tfp = otwórz(filename, 'wb')
        inaczej:
            tfp = tempfile.NamedTemporaryFile(delete=Fałsz)
            filename = tfp.name
            _url_tempfiles.append(filename)

        przy tfp:
            result = filename, headers
            bs = 1024*8
            size = -1
            read = 0
            blocknum = 0
            jeśli "content-length" wewnątrz headers:
                size = liczba_całkowita(headers["Content-Length"])

            jeśli reporthook:
                reporthook(blocknum, bs, size)

            dopóki block := fp.read(bs):
                read += długość(block)
                tfp.write(block)
                blocknum += 1
                jeśli reporthook:
                    reporthook(blocknum, bs, size)

    jeśli size >= 0 oraz read < size:
        podnieś ContentTooShortError(
            "pobieranie niekompletne: otrzymano tylko %i z %i bajtów"
            % (read, size), result)

    zwróć result

definiuj urlcleanup():
    """Clean up temporary files from urlretrieve calls."""
    dla temp_file wewnątrz _url_tempfiles:
        spróbuj:
            os.unlink(temp_file)
        wyjąwszy BłądSystemuOperacyjnego:
            pomiń

    usuń _url_tempfiles[:]
    globalnie _opener
    jeśli _opener:
        _opener = Nic

# copied from cookielib.py
_cut_port_re = re.compile(r":\d+$", re.ASCII)
definiuj request_host(request):
    """Return request-host, as defined by RFC 2965.

    Variation from RFC: returned value is lowercased, for convenient
    comparison.

    """
    url = request.full_url
    host = urlparse(url)[1]
    jeśli host == "":
        host = request.get_header("Host", "")

    # remove port, if present
    host = _cut_port_re.sub("", host, 1)
    zwróć host.lower()

klasa Request:

    definiuj __init__(self, url, data=Nic, headers={},
                 origin_req_host=Nic, unverifiable=Fałsz,
                 method=Nic):
        self.full_url = url
        self.headers = {}
        self.unredirected_hdrs = {}
        self._data = Nic
        self.data = data
        self._tunnel_host = Nic
        dla key, value wewnątrz headers.items():
            self.add_header(key, value)
        jeśli origin_req_host jest Nic:
            origin_req_host = request_host(self)
        self.origin_req_host = origin_req_host
        self.unverifiable = unverifiable
        jeśli method:
            self.method = method

    @właściwość
    definiuj full_url(self):
        jeśli self.fragment:
            zwróć '{}#{}'.format(self._full_url, self.fragment)
        zwróć self._full_url

    @full_url.setter
    definiuj full_url(self, url):
        # unwrap('<URL:type://host/path>') --> 'type://host/path'
        self._full_url = unwrap(url)
        self._full_url, self.fragment = _splittag(self._full_url)
        self._parse()

    @full_url.deleter
    definiuj full_url(self):
        self._full_url = Nic
        self.fragment = Nic
        self.selector = ''

    @właściwość
    definiuj data(self):
        zwróć self._data

    @data.setter
    definiuj data(self, data):
        jeśli data != self._data:
            self._data = data
            # issue 16464
            # if we change data we need to remove content-length header
            # (cause it's most probably calculated for previous value)
            jeśli self.has_header("Content-length"):
                self.remove_header("Content-length")

    @data.deleter
    definiuj data(self):
        self.data = Nic

    definiuj _parse(self):
        self.type, rest = _splittype(self._full_url)
        jeśli self.type jest Nic:
            podnieś BłądWartości("nieznany typ url: %r" % self.full_url)
        self.host, self.selector = _splithost(rest)
        jeśli self.host:
            self.host = unquote(self.host)

    definiuj get_method(self):
        """Return a string indicating the HTTP request method."""
        default_method = "POST" jeśli self.data jest nie Nic inaczej "GET"
        zwróć pobierz_atrybut(self, 'method', default_method)

    definiuj get_full_url(self):
        zwróć self.full_url

    definiuj set_proxy(self, host, type):
        jeśli self.type == 'https' oraz nie self._tunnel_host:
            self._tunnel_host = self.host
        inaczej:
            self.type= type
            self.selector = self.full_url
        self.host = host

    definiuj has_proxy(self):
        zwróć self.selector == self.full_url

    definiuj add_header(self, key, val):
        # useful for something like authentication
        self.headers[key.capitalize()] = val

    definiuj add_unredirected_header(self, key, val):
        # will not be added to a redirected request
        self.unredirected_hdrs[key.capitalize()] = val

    definiuj has_header(self, header_name):
        zwróć (header_name wewnątrz self.headers albo
                header_name wewnątrz self.unredirected_hdrs)

    definiuj get_header(self, header_name, default=Nic):
        zwróć self.headers.get(
            header_name,
            self.unredirected_hdrs.get(header_name, default))

    definiuj remove_header(self, header_name):
        self.headers.pop(header_name, Nic)
        self.unredirected_hdrs.pop(header_name, Nic)

    definiuj header_items(self):
        hdrs = {**self.unredirected_hdrs, **self.headers}
        zwróć lista(hdrs.items())

klasa OpenerDirector:
    definiuj __init__(self):
        client_version = "Python-urllib/%s" % __version__
        self.addheaders = [('User-agent', client_version)]
        # self.handlers is retained only for backward compatibility
        self.handlers = []
        # manage the individual handlers
        self.handle_open = {}
        self.handle_error = {}
        self.process_response = {}
        self.process_request = {}

    definiuj add_handler(self, handler):
        jeśli nie ma_atrybut(handler, "add_parent"):
            podnieś BłądTypu("oczekiwano instancji BaseHandler, otrzymano %r" %
                            rodzaj(handler))

        added = Fałsz
        dla meth wewnątrz spis_atrybutów(handler):
            jeśli meth wewnątrz ["redirect_request", "do_open", "proxy_open"]:
                # oops, coincidental match
                kontynuuj

            i = meth.find("_")
            jeśli i < 1:
                kontynuuj
            protocol = meth[:i]
            condition = meth[i+1:]

            jeśli condition.startswith("error"):
                j = condition.find("_") + i + 1
                kind = meth[j+1:]
                spróbuj:
                    kind = liczba_całkowita(kind)
                wyjąwszy BłądWartości:
                    pomiń
                lookup = self.handle_error.get(protocol, {})
                self.handle_error[protocol] = lookup
            albo_jeśli condition == "open":
                kind = protocol
                lookup = self.handle_open
            albo_jeśli condition == "response":
                kind = protocol
                lookup = self.process_response
            albo_jeśli condition == "request":
                kind = protocol
                lookup = self.process_request
            inaczej:
                kontynuuj

            handlers = lookup.setdefault(kind, [])
            jeśli handlers:
                bisect.insort(handlers, handler)
            inaczej:
                handlers.append(handler)
            added = Prawda

        jeśli added:
            bisect.insort(self.handlers, handler)
            handler.add_parent(self)

    definiuj close(self):
        # Only exists for backwards compatibility.
        pomiń

    definiuj _call_chain(self, chain, kind, meth_name, *args):
        # Handlers raise an exception if no one else should try to handle
        # the request, or return None if they can't but another handler
        # could.  Otherwise, they return the response.
        handlers = chain.get(kind, ())
        dla handler wewnątrz handlers:
            func = pobierz_atrybut(handler, meth_name)
            result = func(*args)
            jeśli result jest nie Nic:
                zwróć result

    definiuj open(self, fullurl, data=Nic, timeout=socket._GLOBAL_DEFAULT_TIMEOUT):
        # accept a URL or a Request object
        jeśli jest_instancją(fullurl, tekst):
            req = Request(fullurl, data)
        inaczej:
            req = fullurl
            jeśli data jest nie Nic:
                req.data = data

        req.timeout = timeout
        protocol = req.type

        # pre-process request
        meth_name = protocol+"_request"
        dla processor wewnątrz self.process_request.get(protocol, []):
            meth = pobierz_atrybut(processor, meth_name)
            req = meth(req)

        sys.audit('urllib.Request', req.full_url, req.data, req.headers, req.get_method())
        response = self._open(req, data)

        # post-process response
        meth_name = protocol+"_response"
        dla processor wewnątrz self.process_response.get(protocol, []):
            meth = pobierz_atrybut(processor, meth_name)
            response = meth(req, response)

        zwróć response

    definiuj _open(self, req, data=Nic):
        result = self._call_chain(self.handle_open, 'default',
                                  'default_open', req)
        jeśli result:
            zwróć result

        protocol = req.type
        result = self._call_chain(self.handle_open, protocol, protocol +
                                  '_open', req)
        jeśli result:
            zwróć result

        zwróć self._call_chain(self.handle_open, 'unknown',
                                'unknown_open', req)

    definiuj error(self, proto, *args):
        jeśli proto wewnątrz ('http', 'https'):
            # XXX http[s] protocols are special-cased
            dict = self.handle_error['http'] # https is not different than http
            proto = args[2]  # YUCK!
            meth_name = 'http_error_%s' % proto
            http_err = 1
            orig_args = args
        inaczej:
            dict = self.handle_error
            meth_name = proto + '_error'
            http_err = 0
        args = (dict, proto, meth_name) + args
        result = self._call_chain(*args)
        jeśli result:
            zwróć result

        jeśli http_err:
            args = (dict, 'default', 'http_error_default') + orig_args
            zwróć self._call_chain(*args)

# XXX probably also want an abstract factory that knows when it makes
# sense to skip a superclass in favor of a subclass and when it might
# make sense to include both

definiuj build_opener(*handlers):
    """Create an opener object from a list of handlers.

    The opener will use several default handlers, including support
    for HTTP, FTP and when applicable HTTPS.

    If any of the handlers passed as arguments are subclasses of the
    default handlers, the default handlers will not be used.
    """
    opener = OpenerDirector()
    default_classes = [ProxyHandler, UnknownHandler, HTTPHandler,
                       HTTPDefaultErrorHandler, HTTPRedirectHandler,
                       FTPHandler, FileHandler, HTTPErrorProcessor,
                       DataHandler]
    jeśli ma_atrybut(http.client, "HTTPSConnection"):
        default_classes.append(HTTPSHandler)
    skip = zbiór()
    dla klass wewnątrz default_classes:
        dla check wewnątrz handlers:
            jeśli jest_instancją(check, rodzaj):
                jeśli jest_podklasą(check, klass):
                    skip.add(klass)
            albo_jeśli jest_instancją(check, klass):
                skip.add(klass)
    dla klass wewnątrz skip:
        default_classes.remove(klass)

    dla klass wewnątrz default_classes:
        opener.add_handler(klass())

    dla h wewnątrz handlers:
        jeśli jest_instancją(h, rodzaj):
            h = h()
        opener.add_handler(h)
    zwróć opener

klasa BaseHandler:
    handler_order = 500

    definiuj add_parent(self, parent):
        self.parent = parent

    definiuj close(self):
        # Only exists for backwards compatibility
        pomiń

    definiuj __lt__(self, other):
        jeśli nie ma_atrybut(other, "handler_order"):
            # Try to preserve the old behavior of having custom classes
            # inserted after default ones (works only for custom user
            # classes which are not aware of handler_order).
            zwróć Prawda
        zwróć self.handler_order < other.handler_order


klasa HTTPErrorProcessor(BaseHandler):
    """Process HTTP error responses."""
    handler_order = 1000  # after all other processing

    definiuj http_response(self, request, response):
        code, msg, hdrs = response.code, response.msg, response.info()

        # According to RFC 2616, "2xx" code indicates that the client's
        # request was successfully received, understood, and accepted.
        jeśli nie (200 <= code < 300):
            response = self.parent.error(
                'http', request, response, code, msg, hdrs)

        zwróć response

    https_response = http_response

klasa HTTPDefaultErrorHandler(BaseHandler):
    definiuj http_error_default(self, req, fp, code, msg, hdrs):
        podnieś HTTPError(req.full_url, code, msg, hdrs, fp)

klasa HTTPRedirectHandler(BaseHandler):
    # maximum number of redirections to any single URL
    # this is needed because of the state that cookies introduce
    max_repeats = 4
    # maximum total number of redirections (regardless of URL) before
    # assuming we're in a loop
    max_redirections = 10

    definiuj redirect_request(self, req, fp, code, msg, headers, newurl):
        """Return a Request or None in response to a redirect.

        This is called by the http_error_30x methods when a
        redirection response is received.  If a redirection should
        take place, return a new Request to allow http_error_30x to
        perform the redirect.  Otherwise, raise HTTPError if no-one
        else should try to handle this url.  Return None if you can't
        but another Handler might.
        """
        m = req.get_method()
        jeśli (nie (code wewnątrz (301, 302, 303, 307, 308) oraz m wewnątrz ("GET", "HEAD")
            albo code wewnątrz (301, 302, 303) oraz m == "POST")):
            podnieś HTTPError(req.full_url, code, msg, headers, fp)

        # Strictly (according to RFC 2616), 301 or 302 in response to
        # a POST MUST NOT cause a redirection without confirmation
        # from the user (of urllib.request, in this case).  In practice,
        # essentially all clients do redirect in this case, so we do
        # the same.

        # Be conciliant with URIs containing a space.  This is mainly
        # redundant with the more complete encoding done in http_error_302(),
        # but it is kept for compatibility with other callers.
        newurl = newurl.replace(' ', '%20')

        CONTENT_HEADERS = ("content-length", "content-type")
        newheaders = {k: v dla k, v wewnątrz req.headers.items()
                      jeśli k.lower() nie wewnątrz CONTENT_HEADERS}
        zwróć Request(newurl,
                       method="HEAD" jeśli m == "HEAD" inaczej "GET",
                       headers=newheaders,
                       origin_req_host=req.origin_req_host,
                       unverifiable=Prawda)

    # Implementation note: To avoid the server sending us into an
    # infinite loop, the request object needs to track what URLs we
    # have already seen.  Do this by adding a handler-specific
    # attribute to the Request object.
    definiuj http_error_302(self, req, fp, code, msg, headers):
        # Some servers (incorrectly) return multiple Location headers
        # (so probably same goes for URI).  Use first header.
        jeśli "location" wewnątrz headers:
            newurl = headers["location"]
        albo_jeśli "uri" wewnątrz headers:
            newurl = headers["uri"]
        inaczej:
            zwróć

        # fix a possible malformed URL
        urlparts = urlparse(newurl)

        # For security reasons we don't allow redirection to anything other
        # than http, https or ftp.

        jeśli urlparts.scheme nie wewnątrz ('http', 'https', 'ftp', ''):
            podnieś HTTPError(
                newurl, code,
                "%s - Przekierowanie do url '%s' nie jest dozwolone" % (msg, newurl),
                headers, fp)

        jeśli nie urlparts.path oraz urlparts.netloc:
            urlparts = lista(urlparts)
            urlparts[2] = "/"
        newurl = urlunparse(urlparts)

        # http.client.parse_headers() decodes as ISO-8859-1.  Recover the
        # original bytes and percent-encode non-ASCII bytes, and any special
        # characters such as the space.
        newurl = quote(
            newurl, encoding="iso-8859-1", safe=string.punctuation)
        newurl = urljoin(req.full_url, newurl)

        # XXX Probably want to forget about the state of the current
        # request, although that might interact poorly with other
        # handlers that also use handler-specific request attributes
        new = self.redirect_request(req, fp, code, msg, headers, newurl)
        jeśli new jest Nic:
            zwróć

        # loop detection
        # .redirect_dict has a key url if url was previously visited.
        jeśli ma_atrybut(req, 'redirect_dict'):
            visited = new.redirect_dict = req.redirect_dict
            jeśli (visited.get(newurl, 0) >= self.max_repeats albo
                długość(visited) >= self.max_redirections):
                podnieś HTTPError(req.full_url, code,
                                self.inf_msg + msg, headers, fp)
        inaczej:
            visited = new.redirect_dict = req.redirect_dict = {}
        visited[newurl] = visited.get(newurl, 0) + 1

        # Don't close the fp until we are sure that we won't use it
        # with HTTPError.
        fp.read()
        fp.close()

        zwróć self.parent.open(new, timeout=req.timeout)

    http_error_301 = http_error_303 = http_error_307 = http_error_308 = http_error_302

    inf_msg = "The HTTP server returned a redirect error that would " \
              "lead to an infinite loop.\n" \
              "The last 30x error message was:\n"


definiuj _parse_proxy(proxy):
    """Return (scheme, user, password, host/port) given a URL or an authority.

    If a URL is supplied, it must have an authority (host:port) component.
    According to RFC 3986, having an authority component means the URL must
    have two slashes after the scheme.
    """
    scheme, r_scheme = _splittype(proxy)
    jeśli nie r_scheme.startswith("/"):
        # authority
        scheme = Nic
        authority = proxy
    inaczej:
        # URL
        jeśli nie r_scheme.startswith("//"):
            podnieś BłądWartości("URL proxy bez autorytetu: %r" % proxy)
        # We have an authority, so for RFC 3986-compliant URLs (by ss 3.
        # and 3.3.), path is empty or starts with '/'
        jeśli '@' wewnątrz r_scheme:
            host_separator = r_scheme.find('@')
            end = r_scheme.find("/", host_separator)
        inaczej:
            end = r_scheme.find("/", 2)
        jeśli end == -1:
            end = Nic
        authority = r_scheme[2:end]
    userinfo, hostport = _splituser(authority)
    jeśli userinfo jest nie Nic:
        user, password = _splitpasswd(userinfo)
    inaczej:
        user = password = Nic
    zwróć scheme, user, password, hostport

klasa ProxyHandler(BaseHandler):
    # Proxies must be in front
    handler_order = 100

    definiuj __init__(self, proxies=Nic):
        jeśli proxies jest Nic:
            proxies = getproxies()
        zapewnij ma_atrybut(proxies, 'keys'), "proxies must be a mapping"
        self.proxies = proxies
        dla type, url wewnątrz proxies.items():
            type = type.lower()
            ustaw_atrybut(self, '%s_open' % type,
                    lambda r, proxy=url, type=type, meth=self.proxy_open:
                        meth(r, proxy, type))

    definiuj proxy_open(self, req, proxy, type):
        orig_type = req.type
        proxy_type, user, password, hostport = _parse_proxy(proxy)
        jeśli proxy_type jest Nic:
            proxy_type = orig_type

        jeśli req.host oraz proxy_bypass(req.host):
            zwróć Nic

        jeśli user oraz password:
            user_pass = '%s:%s' % (unquote(user),
                                   unquote(password))
            creds = base64.b64encode(user_pass.encode()).decode("ascii")
            req.add_header('Proxy-authorization', 'Basic ' + creds)
        hostport = unquote(hostport)
        req.set_proxy(hostport, proxy_type)
        jeśli orig_type == proxy_type albo orig_type == 'https':
            # let other handlers take care of it
            zwróć Nic
        inaczej:
            # need to start over, because the other handlers don't
            # grok the proxy's URL type
            # e.g. if we have a constructor arg proxies like so:
            # {'http': 'ftp://proxy.example.com'}, we may end up turning
            # a request for http://acme.example.com/a into one for
            # ftp://proxy.example.com/a
            zwróć self.parent.open(req, timeout=req.timeout)

klasa HTTPPasswordMgr:

    definiuj __init__(self):
        self.passwd = {}

    definiuj add_password(self, realm, uri, user, passwd):
        # uri could be a single URI or a sequence
        jeśli jest_instancją(uri, tekst):
            uri = [uri]
        jeśli realm nie wewnątrz self.passwd:
            self.passwd[realm] = {}
        dla default_port wewnątrz Prawda, Fałsz:
            reduced_uri = krotka(
                self._reduce_uri_with_scheme(u, default_port) dla u wewnątrz uri)
            self.passwd[realm][reduced_uri] = (user, passwd)

    definiuj find_user_password(self, realm, authuri):
        domains = self.passwd.get(realm, {})
        dla default_port wewnątrz Prawda, Fałsz:
            reduced_authuri = self._reduce_uri_with_scheme(
                authuri, default_port)
            dla uris, authinfo wewnątrz domains.items():
                dla uri wewnątrz uris:
                    jeśli self._is_suburi_with_scheme(uri, reduced_authuri):
                        zwróć authinfo
        zwróć Nic, Nic

    definiuj reduce_uri(self, uri, default_port=Prawda):
        """Accept authority or URI and extract only the authority and path."""
        # note HTTP URLs do not have a userinfo component
        parts = urlsplit(uri)
        jeśli parts[1]:
            # URI
            scheme = parts[0]
            authority = parts[1]
            path = parts[2] albo '/'
        inaczej:
            # host or host:port
            scheme = Nic
            authority = uri
            path = '/'
        host, port = _splitport(authority)
        jeśli default_port oraz port jest Nic oraz scheme jest nie Nic:
            dport = {"http": 80,
                     "https": 443,
                     }.get(scheme)
            jeśli dport jest nie Nic:
                authority = "%s:%d" % (host, dport)
        zwróć authority, path

    definiuj _reduce_uri_with_scheme(self, uri, default_port=Prawda):
        parts = urlsplit(uri)
        scheme = parts[0] jeśli parts[1] inaczej Nic
        zwróć (scheme albo Nic, *self.reduce_uri(uri, default_port))

    definiuj _is_suburi_with_scheme(self, base, test):
        jeśli (base[0] jest nie Nic oraz test[0] jest nie Nic oraz
                base[0] != test[0]):
            zwróć Fałsz
        zwróć self.is_suburi(base[1:], test[1:])

    definiuj is_suburi(self, base, test):
        """Check if test is below base in a URI tree

        Both args must be URIs in reduced form.
        """
        jeśli base == test:
            zwróć Prawda
        jeśli base[0] != test[0]:
            zwróć Fałsz
        prefix = base[1]
        jeśli prefix[-1:] != '/':
            prefix += '/'
        zwróć test[1].startswith(prefix)


klasa HTTPPasswordMgrWithDefaultRealm(HTTPPasswordMgr):

    definiuj find_user_password(self, realm, authuri):
        user, password = HTTPPasswordMgr.find_user_password(self, realm,
                                                            authuri)
        jeśli user jest nie Nic:
            zwróć user, password
        zwróć HTTPPasswordMgr.find_user_password(self, Nic, authuri)


klasa HTTPPasswordMgrWithPriorAuth(HTTPPasswordMgrWithDefaultRealm):

    definiuj __init__(self):
        self.authenticated = {}
        nadklasa().__init__()

    definiuj add_password(self, realm, uri, user, passwd, is_authenticated=Fałsz):
        self.update_authenticated(uri, is_authenticated)
        # Add a default for prior auth requests
        jeśli realm jest nie Nic:
            nadklasa().add_password(Nic, uri, user, passwd)
        nadklasa().add_password(realm, uri, user, passwd)

    definiuj update_authenticated(self, uri, is_authenticated=Fałsz):
        # uri could be a single URI or a sequence
        jeśli jest_instancją(uri, tekst):
            uri = [uri]

        dla default_port wewnątrz Prawda, Fałsz:
            dla u wewnątrz uri:
                reduced_uri = self._reduce_uri_with_scheme(u, default_port)
                self.authenticated[reduced_uri] = is_authenticated

    definiuj is_authenticated(self, authuri):
        dla default_port wewnątrz Prawda, Fałsz:
            reduced_authuri = self._reduce_uri_with_scheme(
                authuri, default_port)
            dla uri wewnątrz self.authenticated:
                jeśli self._is_suburi_with_scheme(uri, reduced_authuri):
                    zwróć self.authenticated[uri]


klasa AbstractBasicAuthHandler:

    # XXX this allows for multiple auth-schemes, but will stupidly pick
    # the last one with a realm specified.

    # allow for double- and single-quoted realm values
    # (single quotes are a violation of the RFC, but appear in the wild)
    rx = re.compile('(?:^|,)'   # start of the string or ','
                    '[ \t]*'    # optional whitespaces
                    '([^ \t,]+)' # scheme like "Basic"
                    '[ \t]+'    # mandatory whitespaces
                    # realm=xxx
                    # realm='xxx'
                    # realm="xxx"
                    'realm=(["\']?)([^"\']*)\\2',
                    re.I)

    # XXX could pre-emptively send auth info already accepted (RFC 2617,
    # end of section 2, and section 1.2 immediately after "credentials"
    # production).

    definiuj __init__(self, password_mgr=Nic):
        jeśli password_mgr jest Nic:
            password_mgr = HTTPPasswordMgr()
        self.passwd = password_mgr
        self.add_password = self.passwd.add_password

    definiuj _parse_realm(self, header):
        # parse WWW-Authenticate header: accept multiple challenges per header
        found_challenge = Fałsz
        dla mo wewnątrz AbstractBasicAuthHandler.rx.finditer(header):
            scheme, quote, realm = mo.groups()
            jeśli quote nie wewnątrz ['"', "'"]:
                importuj warnings
                warnings.warn("Basic Auth Realm was unquoted",
                              OstrzeżenieUżytkownika, 3)

            wydaj (scheme, realm)

            found_challenge = Prawda

        jeśli nie found_challenge:
            jeśli header:
                scheme = header.split()[0]
            inaczej:
                scheme = ''
            wydaj (scheme, Nic)

    definiuj http_error_auth_reqed(self, authreq, host, req, headers):
        # host may be an authority (without userinfo) or a URL with an
        # authority
        headers = headers.get_all(authreq)
        jeśli nie headers:
            # no header found
            zwróć

        unsupported = Nic
        dla header wewnątrz headers:
            dla scheme, realm wewnątrz self._parse_realm(header):
                jeśli scheme.lower() != 'basic':
                    unsupported = scheme
                    kontynuuj

                jeśli realm jest nie Nic:
                    # Use the first matching Basic challenge.
                    # Ignore following challenges even if they use the Basic
                    # scheme.
                    zwróć self.retry_http_basic_auth(host, req, realm)

        jeśli unsupported jest nie Nic:
            podnieś BłądWartości("AbstractBasicAuthHandler nie obsługuje następującego schematu: %r"
                             % (scheme,))

    definiuj retry_http_basic_auth(self, host, req, realm):
        user, pw = self.passwd.find_user_password(realm, host)
        jeśli pw jest nie Nic:
            raw = "%s:%s" % (user, pw)
            auth = "Basic " + base64.b64encode(raw.encode()).decode("ascii")
            jeśli req.get_header(self.auth_header, Nic) == auth:
                zwróć Nic
            req.add_unredirected_header(self.auth_header, auth)
            zwróć self.parent.open(req, timeout=req.timeout)
        inaczej:
            zwróć Nic

    definiuj http_request(self, req):
        jeśli (nie ma_atrybut(self.passwd, 'is_authenticated') albo
           nie self.passwd.is_authenticated(req.full_url)):
            zwróć req

        jeśli nie req.has_header('Authorization'):
            user, passwd = self.passwd.find_user_password(Nic, req.full_url)
            credentials = '{0}:{1}'.format(user, passwd).encode()
            auth_str = base64.standard_b64encode(credentials).decode()
            req.add_unredirected_header('Authorization',
                                        'Basic {}'.format(auth_str.strip()))
        zwróć req

    definiuj http_response(self, req, response):
        jeśli ma_atrybut(self.passwd, 'is_authenticated'):
            jeśli 200 <= response.code < 300:
                self.passwd.update_authenticated(req.full_url, Prawda)
            inaczej:
                self.passwd.update_authenticated(req.full_url, Fałsz)
        zwróć response

    https_request = http_request
    https_response = http_response



klasa HTTPBasicAuthHandler(AbstractBasicAuthHandler, BaseHandler):

    auth_header = 'Authorization'

    definiuj http_error_401(self, req, fp, code, msg, headers):
        url = req.full_url
        response = self.http_error_auth_reqed('www-authenticate',
                                          url, req, headers)
        zwróć response


klasa ProxyBasicAuthHandler(AbstractBasicAuthHandler, BaseHandler):

    auth_header = 'Proxy-authorization'

    definiuj http_error_407(self, req, fp, code, msg, headers):
        # gh-158907: a 407 from a direct origin is not a proxy challenge
        jeśli nie req.has_proxy() oraz nie req._tunnel_host:
            zwróć Nic
        # http_error_auth_reqed requires that there is no userinfo component in
        # authority.  Assume there isn't one, since urllib.request does not (and
        # should not, RFC 3986 s. 3.2.1) support requests for URLs containing
        # userinfo.
        authority = req.host
        response = self.http_error_auth_reqed('proxy-authenticate',
                                          authority, req, headers)
        zwróć response


# Return n random bytes.
_randombytes = os.urandom


klasa AbstractDigestAuthHandler:
    # Digest authentication is specified in RFC 2617/7616.

    # XXX The client does not inspect the Authentication-Info header
    # in a successful response.

    # XXX It should be possible to test this implementation against
    # a mock server that just generates a static set of challenges.

    # XXX qop="auth-int" supports is shaky

    definiuj __init__(self, passwd=Nic):
        jeśli passwd jest Nic:
            passwd = HTTPPasswordMgr()
        self.passwd = passwd
        self.add_password = self.passwd.add_password
        self.retried = 0
        self.nonce_count = 0
        self.last_nonce = Nic

    definiuj reset_retry_count(self):
        self.retried = 0

    definiuj _parse_challenges(self, header):
        # Yield (scheme, challenge) for each challenge in a WWW-Authenticate
        # header value.  Commas separate both challenges and the auth-params
        # of a challenge, so an element which starts with a token that is not
        # followed by "=" starts a new challenge (RFC 9110, section 11.6.1).
        #
        # For example, the header value
        #
        #     Basic realm="a", Digest realm="b", nonce="n"
        #
        # is split on commas into the elements 'Basic realm="a"',
        # 'Digest realm="b"' and 'nonce="n"'.  "Basic" and "Digest" are not
        # followed by "=", so they start challenges; 'nonce="n"' continues
        # the Digest one.  This yields:
        #
        #     ('Basic', 'Basic realm="a"')
        #     ('Digest', 'Digest realm="b", nonce="n"')
        elements = []
        start = 0
        quote = escape = Fałsz
        dla i, c wewnątrz wylicz(header):
            jeśli escape:
                escape = Fałsz
            albo_jeśli quote:
                jeśli c == '\\':
                    escape = Prawda
                albo_jeśli c == '"':
                    quote = Fałsz
            albo_jeśli c == '"':
                quote = Prawda
            albo_jeśli c == ',':
                elements.append((start, i))
                start = i + 1
        elements.append((start, długość(header)))

        scheme = begin = end = Nic
        dla elt_start, elt_end wewnątrz elements:
            words = header[elt_start:elt_end].split(Nic, 1)
            jeśli nie words:
                kontynuuj
            rest = words[1] jeśli długość(words) > 1 inaczej ''
            jeśli '=' nie wewnątrz words[0] oraz nie rest.startswith('='):
                jeśli scheme jest nie Nic:
                    wydaj scheme, header[begin:end].strip()
                scheme = words[0]
                begin = elt_start
            end = elt_end
        jeśli scheme jest nie Nic:
            wydaj scheme, header[begin:end].strip()

    definiuj http_error_auth_reqed(self, auth_header, host, req, headers):
        authreqs = headers.get_all(auth_header)
        jeśli self.retried > 5:
            # Don't fail endlessly - if we failed once, we'll probably
            # fail a second time. Hm. Unless the Password Manager is
            # prompting for the information. Crap. This isn't great
            # but it's better than the current 'repeat until recursion
            # depth exceeded' approach <wink>
            jeśli auth_header.lower() == 'proxy-authenticate':
                code = 407
            inaczej:
                code = 401
            podnieś HTTPError(req.full_url, code, "digest auth failed",
                            headers, Nic)
        inaczej:
            self.retried += 1
        jeśli nie authreqs:
            zwróć Nic
        unsupported = Nic
        basic_found = Fałsz
        dla authreq wewnątrz authreqs:
            dla scheme, challenge wewnątrz self._parse_challenges(authreq):
                jeśli scheme.lower() == 'digest':
                    zwróć self.retry_http_digest_auth(req, challenge)
                jeśli scheme.lower() == 'basic':
                    basic_found = Prawda
                albo_jeśli unsupported jest Nic:
                    unsupported = scheme
        jeśli unsupported jest nie Nic oraz nie basic_found:
            podnieś BłądWartości("AbstractDigestAuthHandler nie obsługuje następującego schematu: '%s'" % unsupported)

    definiuj retry_http_digest_auth(self, req, auth):
        token, challenge = auth.split(' ', 1)
        chal = parse_keqv_list(filtruj(Nic, parse_http_list(challenge)))
        auth = self.get_authorization(req, chal)
        jeśli auth:
            auth_val = 'Digest %s' % auth
            jeśli req.headers.get(self.auth_header, Nic) == auth_val:
                zwróć Nic
            req.add_unredirected_header(self.auth_header, auth_val)
            resp = self.parent.open(req, timeout=req.timeout)
            zwróć resp

    definiuj get_cnonce(self, nonce):
        # The cnonce-value is an opaque
        # quoted string value provided by the client and used by both client
        # and server to avoid chosen plaintext attacks, to provide mutual
        # authentication, and to provide some message integrity protection.
        # This isn't a fabulous effort, but it's probably Good Enough.
        s = "%s:%s:%s:" % (self.nonce_count, nonce, time.ctime())
        b = s.encode("ascii") + _randombytes(8)
        dig = hashlib.sha1(b).hexdigest()
        zwróć dig[:16]

    definiuj get_authorization(self, req, chal):
        spróbuj:
            realm = chal['realm']
            nonce = chal['nonce']
            qop = chal.get('qop')
            algorithm = chal.get('algorithm', 'MD5')
            # mod_digest doesn't send an opaque, even though it isn't
            # supposed to be optional
            opaque = chal.get('opaque', Nic)
        wyjąwszy BłądKlucza:
            zwróć Nic

        H, KD = self.get_algorithm_impls(algorithm)
        jeśli H jest Nic:
            zwróć Nic

        # proxy auth is looked up by the proxy's authority
        # req.host, set by Request.set_proxy()
        jeśli self.auth_header == 'Proxy-Authorization':
            authority = req.host
        inaczej:
            authority = req.full_url
        user, pw = self.passwd.find_user_password(realm, authority)
        jeśli user jest Nic:
            zwróć Nic

        # XXX not implemented yet
        jeśli req.data jest nie Nic:
            entdig = self.get_entity_digest(req.data, chal)
        inaczej:
            entdig = Nic

        # The digest-uri is the request-target as sent on the request line:
        # the path, or the absolute URL when the request goes through an
        # HTTP proxy.  RFC 7616, Section 3.4 allows both.  An empty path is
        # sent as '/' by http.client, so use the same here.

        uri = req.selector albo '/'

        A1 = "%s:%s:%s" % (user, realm, pw)
        A2 = "%s:%s" % (req.get_method(), uri)
        # NOTE: As per  RFC 2617, when server sends "auth,auth-int", the client could use either `auth`
        #     or `auth-int` to the response back. we use `auth` to send the response back.
        jeśli qop jest Nic:
            respdig = KD(H(A1), "%s:%s" % (nonce, H(A2)))
        albo_jeśli 'auth' wewnątrz qop.split(','):
            jeśli nonce == self.last_nonce:
                self.nonce_count += 1
            inaczej:
                self.nonce_count = 1
                self.last_nonce = nonce
            ncvalue = '%08x' % self.nonce_count
            cnonce = self.get_cnonce(nonce)
            noncebit = "%s:%s:%s:%s:%s" % (nonce, ncvalue, cnonce, 'auth', H(A2))
            respdig = KD(H(A1), noncebit)
        inaczej:
            # XXX handle auth-int.
            podnieś URLError("qop '%s' nie jest obsługiwany." % qop)

        # XXX should the partial digests be encoded too?

        base = 'username="%s", realm="%s", nonce="%s", uri="%s", ' \
               'response="%s"' % (user, realm, nonce, uri, respdig)
        jeśli opaque:
            base += ', opaque="%s"' % opaque
        jeśli entdig:
            base += ', digest="%s"' % entdig
        base += ', algorithm="%s"' % algorithm
        jeśli qop:
            base += ', qop=auth, nc=%s, cnonce="%s"' % (ncvalue, cnonce)
        zwróć base

    definiuj get_algorithm_impls(self, algorithm):
        # algorithm names taken from RFC 7616 Section 6.1
        # lambdas assume digest modules are imported at the top level
        jeśli algorithm == 'MD5':
            H = lambda x: hashlib.md5(x.encode("ascii")).hexdigest()
        albo_jeśli algorithm == 'SHA':  # non-standard, retained for compatibility.
            H = lambda x: hashlib.sha1(x.encode("ascii")).hexdigest()
        albo_jeśli algorithm == 'SHA-256':
            H = lambda x: hashlib.sha256(x.encode("ascii")).hexdigest()
        # XXX MD5-sess
        inaczej:
            podnieś BłądWartości("Nieobsługiwany algorytm uwierzytelniania digest %r" % algorithm)
        KD = lambda s, d: H("%s:%s" % (s, d))
        zwróć H, KD

    definiuj get_entity_digest(self, data, chal):
        # XXX not implemented yet
        zwróć Nic


klasa HTTPDigestAuthHandler(BaseHandler, AbstractDigestAuthHandler):
    """An authentication protocol defined by RFC 2069

    Digest authentication improves on basic authentication because it
    does not transmit passwords in the clear.
    """

    auth_header = 'Authorization'
    handler_order = 490  # before Basic auth

    definiuj http_error_401(self, req, fp, code, msg, headers):
        host = urlparse(req.full_url)[1]
        retry = self.http_error_auth_reqed('www-authenticate',
                                           host, req, headers)
        self.reset_retry_count()
        zwróć retry


klasa ProxyDigestAuthHandler(BaseHandler, AbstractDigestAuthHandler):

    auth_header = 'Proxy-Authorization'
    handler_order = 490  # before Basic auth

    definiuj http_error_407(self, req, fp, code, msg, headers):
        # gh-158907: a 407 from a direct origin is not a proxy challenge
        jeśli nie req.has_proxy() oraz nie req._tunnel_host:
            zwróć Nic
        host = req.host
        retry = self.http_error_auth_reqed('proxy-authenticate',
                                           host, req, headers)
        self.reset_retry_count()
        zwróć retry

klasa AbstractHTTPHandler(BaseHandler):

    definiuj __init__(self, debuglevel=Nic):
        self._debuglevel = debuglevel jeśli debuglevel jest nie Nic inaczej http.client.HTTPConnection.debuglevel

    definiuj set_http_debuglevel(self, level):
        self._debuglevel = level

    definiuj _get_content_length(self, request):
        zwróć http.client.HTTPConnection._get_content_length(
            request.data,
            request.get_method())

    definiuj do_request_(self, request):
        host = request.host
        jeśli nie host:
            podnieś URLError('nie podano hosta')

        jeśli request.data jest nie Nic:  # POST
            data = request.data
            jeśli jest_instancją(data, tekst):
                msg = "POST data should be bytes, an iterable of bytes, " \
                      "or a file object. It cannot be of type str."
                podnieś BłądTypu(msg)
            jeśli nie request.has_header('Content-type'):
                request.add_unredirected_header(
                    'Content-type',
                    'application/x-www-form-urlencoded')
            jeśli (nie request.has_header('Content-length')
                    oraz nie request.has_header('Transfer-encoding')):
                content_length = self._get_content_length(request)
                jeśli content_length jest nie Nic:
                    request.add_unredirected_header(
                            'Content-length', tekst(content_length))
                inaczej:
                    request.add_unredirected_header(
                            'Transfer-encoding', 'chunked')

        sel_host = host
        jeśli request.has_proxy():
            scheme, sel = _splittype(request.selector)
            sel_host, sel_path = _splithost(sel)
        jeśli nie request.has_header('Host'):
            request.add_unredirected_header('Host', sel_host)
        dla name, value wewnątrz self.parent.addheaders:
            name = name.capitalize()
            jeśli nie request.has_header(name):
                request.add_unredirected_header(name, value)

        zwróć request

    definiuj do_open(self, http_class, req, **http_conn_args):
        """Return an HTTPResponse object for the request, using http_class.

        http_class must implement the HTTPConnection API from http.client.
        """
        host = req.host
        jeśli nie host:
            podnieś URLError('nie podano hosta')

        # will parse host:port
        h = http_class(host, timeout=req.timeout, **http_conn_args)
        h.set_debuglevel(self._debuglevel)

        headers = słownik(req.unredirected_hdrs)
        headers.update(req.headers)

        # TODO(jhylton): Should this be redesigned to handle
        # persistent connections?

        # We want to make an HTTP/1.1 request, but the addinfourl
        # class isn't prepared to deal with a persistent connection.
        # It will try to read all remaining data from the socket,
        # which will block while the server waits for the next request.
        # So make sure the connection gets closed after the (only)
        # request.
        headers["Connection"] = "close"
        headers = {name.title(): val dla name, val wewnątrz headers.items()}

        jeśli req._tunnel_host:
            tunnel_headers = {}
            proxy_auth_hdr = "Proxy-Authorization"
            jeśli proxy_auth_hdr wewnątrz headers:
                tunnel_headers[proxy_auth_hdr] = headers[proxy_auth_hdr]
                # Proxy-Authorization should not be sent to origin
                # server.
                usuń headers[proxy_auth_hdr]
            h.set_tunnel(req._tunnel_host, headers=tunnel_headers)

        spróbuj:
            spróbuj:
                h.request(req.get_method(), req.selector, req.data, headers,
                          encode_chunked=req.has_header('Transfer-encoding'))
            wyjąwszy BłądSystemuOperacyjnego jako err: # timeout error
                podnieś URLError(err)
            r = h.getresponse()
        wyjąwszy:
            h.close()
            podnieś

        # If the server does not send us a 'Connection: close' header,
        # HTTPConnection assumes the socket should be left open. Manually
        # mark the socket to be closed when this response object goes away.
        jeśli h.sock:
            h.sock.close()
            h.sock = Nic

        r.url = req.get_full_url()
        # This line replaces the .msg attribute of the HTTPResponse
        # with .headers, because urllib clients expect the response to
        # have the reason in .msg.  It would be good to mark this
        # attribute is deprecated and get then to use info() or
        # .headers.
        r.msg = r.reason
        zwróć r


klasa HTTPHandler(AbstractHTTPHandler):

    definiuj http_open(self, req):
        zwróć self.do_open(http.client.HTTPConnection, req)

    http_request = AbstractHTTPHandler.do_request_

jeśli ma_atrybut(http.client, 'HTTPSConnection'):

    klasa HTTPSHandler(AbstractHTTPHandler):

        definiuj __init__(self, debuglevel=Nic, context=Nic, check_hostname=Nic):
            debuglevel = debuglevel jeśli debuglevel jest nie Nic inaczej http.client.HTTPSConnection.debuglevel
            AbstractHTTPHandler.__init__(self, debuglevel)
            jeśli context jest Nic:
                http_version = http.client.HTTPSConnection._http_vsn
                context = http.client._create_https_context(http_version)
            jeśli check_hostname jest nie Nic:
                context.check_hostname = check_hostname
            self._context = context

        definiuj https_open(self, req):
            zwróć self.do_open(http.client.HTTPSConnection, req,
                                context=self._context)

        https_request = AbstractHTTPHandler.do_request_

    __all__.append('HTTPSHandler')

klasa HTTPCookieProcessor(BaseHandler):
    definiuj __init__(self, cookiejar=Nic):
        importuj http.cookiejar
        jeśli cookiejar jest Nic:
            cookiejar = http.cookiejar.CookieJar()
        self.cookiejar = cookiejar

    definiuj http_request(self, request):
        self.cookiejar.add_cookie_header(request)
        zwróć request

    definiuj http_response(self, request, response):
        self.cookiejar.extract_cookies(response, request)
        zwróć response

    https_request = http_request
    https_response = http_response

klasa UnknownHandler(BaseHandler):
    definiuj unknown_open(self, req):
        type = req.type
        podnieś URLError('nieznany typ url: %s' % type)

definiuj parse_keqv_list(l):
    """Parse list of key=value strings where keys are not duplicated."""
    parsed = {}
    dla elt wewnątrz l:
        k, v = elt.split('=', 1)
        jeśli v[0] == '"' oraz v[-1] == '"':
            v = v[1:-1]
        parsed[k] = v
    zwróć parsed

definiuj parse_http_list(s):
    """Parse lists as described by RFC 2068 Section 2.

    In particular, parse comma-separated lists where the elements of
    the list may include quoted-strings.  A quoted-string could
    contain a comma.  A non-quoted string could have quotes in the
    middle.  Neither commas nor quotes count if they are escaped.
    Only double-quotes count, not single-quotes.
    """
    res = []
    part = ''

    escape = quote = Fałsz
    dla cur wewnątrz s:
        jeśli escape:
            part += cur
            escape = Fałsz
            kontynuuj
        jeśli quote:
            jeśli cur == '\\':
                escape = Prawda
                kontynuuj
            albo_jeśli cur == '"':
                quote = Fałsz
            part += cur
            kontynuuj

        jeśli cur == ',':
            res.append(part)
            part = ''
            kontynuuj

        jeśli cur == '"':
            quote = Prawda

        part += cur

    # append last part
    jeśli part:
        res.append(part)

    zwróć [part.strip() dla part wewnątrz res]

klasa FileHandler(BaseHandler):
    # names for the localhost
    names = Nic
    definiuj get_names(self):
        jeśli FileHandler.names jest Nic:
            spróbuj:
                FileHandler.names = krotka(
                    socket.gethostbyname_ex('localhost')[2] +
                    socket.gethostbyname_ex(socket.gethostname())[2])
            wyjąwszy socket.gaierror:
                FileHandler.names = (socket.gethostbyname('localhost'),)
        zwróć FileHandler.names

    # not entirely sure what the rules are here
    definiuj open_local_file(self, req):
        importuj email.utils
        importuj mimetypes
        localfile = url2pathname(req.full_url, require_scheme=Prawda, resolve_host=Prawda)
        spróbuj:
            stats = os.stat(localfile)
            size = stats.st_size
            modified = email.utils.formatdate(stats.st_mtime, usegmt=Prawda)
            mtype = mimetypes.guess_file_type(localfile)[0]
            headers = email.message_from_string(
                'Content-type: %s\nContent-length: %d\nLast-modified: %s\n' %
                (mtype albo 'text/plain', size, modified))
            origurl = pathname2url(localfile, add_scheme=Prawda)
            zwróć addinfourl(otwórz(localfile, 'rb'), headers, origurl)
        wyjąwszy BłądSystemuOperacyjnego jako exp:
            podnieś URLError(exp, exp.filename)

    file_open = open_local_file

definiuj _is_local_authority(authority, resolve):
    # Compare hostnames
    jeśli nie authority albo authority == 'localhost':
        zwróć Prawda
    spróbuj:
        hostname = socket.gethostname()
    wyjąwszy (socket.gaierror, BłądAtrybutu):
        pomiń
    inaczej:
        jeśli authority == hostname:
            zwróć Prawda
    # Compare IP addresses
    jeśli nie resolve:
        zwróć Fałsz
    spróbuj:
        address = socket.gethostbyname(authority)
    wyjąwszy (socket.gaierror, BłądAtrybutu, BłądKodowaniaUnicode):
        zwróć Fałsz
    zwróć address wewnątrz FileHandler().get_names()

klasa FTPHandler(BaseHandler):
    definiuj ftp_open(self, req):
        importuj ftplib
        importuj mimetypes
        host = req.host
        jeśli nie host:
            podnieś URLError('błąd ftp: nie podano hosta')
        host, port = _splitport(host)
        jeśli port jest Nic:
            port = ftplib.FTP_PORT
        inaczej:
            port = liczba_całkowita(port)

        # username/password handling
        user, host = _splituser(host)
        jeśli user:
            user, passwd = _splitpasswd(user)
        inaczej:
            passwd = Nic
        host = unquote(host)
        user = user albo ''
        passwd = passwd albo ''

        spróbuj:
            host = socket.gethostbyname(host)
        wyjąwszy BłądSystemuOperacyjnego jako msg:
            podnieś URLError(msg)
        path, attrs = _splitattr(req.selector)
        dirs = path.split('/')
        dirs = lista(przekształć(unquote, dirs))
        dirs, file = dirs[:-1], dirs[-1]
        jeśli dirs oraz nie dirs[0]:
            dirs = dirs[1:]
        fw = Nic
        spróbuj:
            fw = self.connect_ftp(user, passwd, host, port, dirs, req.timeout)
            type = file oraz 'I' albo 'D'
            dla attr wewnątrz attrs:
                attr, value = _splitvalue(attr)
                jeśli attr.lower() == 'type' oraz \
                   value wewnątrz ('a', 'A', 'i', 'I', 'd', 'D'):
                    type = value.upper()
            fp, retrlen = fw.retrfile(file, type)
            headers = ""
            mtype = mimetypes.guess_type(req.full_url)[0]
            jeśli mtype:
                headers += "Content-type: %s\n" % mtype
            jeśli retrlen jest nie Nic oraz retrlen >= 0:
                headers += "Content-length: %d\n" % retrlen
            headers = email.message_from_string(headers)
            zwróć addinfourl(fp, headers, req.full_url)
        wyjąwszy Wyjątek jako exp:
            jeśli fw jest nie Nic oraz nie fw.keepalive:
                fw.close()
            jeśli jest_instancją(exp, ftplib.all_errors):
                podnieś URLError(f"błąd ftp: {exp}") od exp
            podnieś

    definiuj connect_ftp(self, user, passwd, host, port, dirs, timeout):
        zwróć ftpwrapper(user, passwd, host, port, dirs, timeout,
                          persistent=Fałsz)

klasa CacheFTPHandler(FTPHandler):
    # XXX would be nice to have pluggable cache strategies
    # XXX this stuff is definitely not thread safe
    definiuj __init__(self):
        self.cache = {}
        self.timeout = {}
        self.soonest = 0
        self.delay = 60
        self.max_conns = 16

    definiuj setTimeout(self, t):
        self.delay = t

    definiuj setMaxConns(self, m):
        self.max_conns = m

    definiuj connect_ftp(self, user, passwd, host, port, dirs, timeout):
        key = user, host, port, '/'.join(dirs), timeout
        conn = self.cache.get(key)
        jeśli conn jest Nic albo nie conn.keepalive:
            jeśli conn jest nie Nic:
                conn.close()
            conn = self.cache[key] = ftpwrapper(user, passwd, host, port,
                                                dirs, timeout)
        self.timeout[key] = time.time() + self.delay
        self.check_cache()
        zwróć conn

    definiuj check_cache(self):
        # first check for old ones
        t = time.time()
        jeśli self.soonest <= t:
            dla k, v wewnątrz lista(self.timeout.items()):
                jeśli v < t:
                    self.cache[k].close()
                    usuń self.cache[k]
                    usuń self.timeout[k]
        self.soonest = minimum(lista(self.timeout.values()))

        # then check the size
        jeśli długość(self.cache) == self.max_conns:
            dla k, v wewnątrz lista(self.timeout.items()):
                jeśli v == self.soonest:
                    usuń self.cache[k]
                    usuń self.timeout[k]
                    przerwij
            self.soonest = minimum(lista(self.timeout.values()))

    definiuj clear_cache(self):
        dla conn wewnątrz self.cache.values():
            conn.close()
        self.cache.clear()
        self.timeout.clear()

klasa DataHandler(BaseHandler):
    definiuj data_open(self, req):
        # data URLs as specified in RFC 2397.
        #
        # ignores POSTed data
        #
        # syntax:
        # dataurl   := "data:" [ mediatype ] [ ";base64" ] "," data
        # mediatype := [ type "/" subtype ] *( ";" parameter )
        # data      := *urlchar
        # parameter := attribute "=" value
        url = req.full_url

        scheme, data = url.split(":",1)
        mediatype, data = data.split(",",1)

        # Disallow control characters within mediatype.
        jeśli re.search(r"[\x00-\x1F\x7F]", mediatype):
            podnieś BłądWartości(
                "znaki sterujące niedozwolone w data: mediatype")

        # even base64 encoded data URLs might be quoted so unquote in any case:
        data = unquote_to_bytes(data)
        jeśli mediatype.endswith(";base64"):
            data = base64.decodebytes(data)
            mediatype = mediatype[:-7]

        jeśli nie mediatype:
            mediatype = "text/plain;charset=US-ASCII"

        headers = email.message_from_string("Content-type: %s\nContent-length: %d\n" %
            (mediatype, długość(data)))

        zwróć addinfourl(io.BytesIO(data), headers, url)


# Code moved from the old urllib module

definiuj url2pathname(url, *, require_scheme=Fałsz, resolve_host=Fałsz):
    """Convert the given file URL to a local file system path.

    The 'file:' scheme prefix must be omitted unless *require_scheme*
    is set to true.

    The URL authority may be resolved with gethostbyname() if
    *resolve_host* is set to true.
    """
    jeśli nie require_scheme:
        url = 'file:' + url
    scheme, authority, url = urlsplit(url)[:3]  # Discard query and fragment.
    jeśli scheme != 'file':
        podnieś URLError("URL nie ma schematu 'file:'")
    jeśli os.name == 'nt':
        jeśli authority[1:2] == ':':
            # e.g. file://c:/file.txt
            url = authority + url
        albo_jeśli nie _is_local_authority(authority, resolve_host):
            # e.g. file://server/share/file.txt
            url = '//' + authority + url
        albo_jeśli url[:3] == '///':
            # e.g. file://///server/share/file.txt
            url = url[1:]
        inaczej:
            jeśli url[:1] == '/' oraz url[2:3] wewnątrz (':', '|'):
                # Skip past extra slash before DOS drive in URL path.
                url = url[1:]
            jeśli url[1:2] == '|':
                # Older URLs use a pipe after a drive letter
                url = url[:1] + ':' + url[2:]
        url = url.replace('/', '\\')
    albo_jeśli nie _is_local_authority(authority, resolve_host):
        podnieś URLError("schemat file:// jest obsługiwany tylko na localhost")
    encoding = sys.getfilesystemencoding()
    errors = sys.getfilesystemencodeerrors()
    zwróć unquote(url, encoding=encoding, errors=errors)


definiuj pathname2url(pathname, *, add_scheme=Fałsz):
    """Convert the given local file system path to a file URL.

    The 'file:' scheme prefix is omitted unless *add_scheme*
    is set to true.
    """
    jeśli os.name == 'nt':
        pathname = pathname.replace('\\', '/')
    encoding = sys.getfilesystemencoding()
    errors = sys.getfilesystemencodeerrors()
    scheme = 'file:' jeśli add_scheme inaczej ''
    drive, root, tail = os.path.splitroot(pathname)
    jeśli drive:
        # First, clean up some special forms. We are going to sacrifice the
        # additional information anyway
        jeśli drive[:4] == '//?/':
            drive = drive[4:]
            jeśli drive[:4].upper() == 'UNC/':
                drive = '//' + drive[4:]
        jeśli drive[1:] == ':':
            # DOS drive specified. Add three slashes to the start, producing
            # an authority section with a zero-length authority, and a path
            # section starting with a single slash.
            drive = '///' + drive
        drive = quote(drive, encoding=encoding, errors=errors, safe='/:')
    albo_jeśli root:
        # Add explicitly empty authority to absolute path. If the path
        # starts with exactly one slash then this change is mostly
        # cosmetic, but if it begins with two or more slashes then this
        # avoids interpreting the path as a URL authority.
        root = '//' + root
    tail = quote(tail, encoding=encoding, errors=errors)
    zwróć scheme + drive + root + tail


# Utility functions

_localhost = Nic
definiuj localhost():
    """Return the IP address of the magic hostname 'localhost'."""
    globalnie _localhost
    jeśli _localhost jest Nic:
        _localhost = socket.gethostbyname('localhost')
    zwróć _localhost

_thishost = Nic
definiuj thishost():
    """Return the IP addresses of the current host."""
    globalnie _thishost
    jeśli _thishost jest Nic:
        spróbuj:
            _thishost = krotka(socket.gethostbyname_ex(socket.gethostname())[2])
        wyjąwszy socket.gaierror:
            _thishost = krotka(socket.gethostbyname_ex('localhost')[2])
    zwróć _thishost

_ftperrors = Nic
definiuj ftperrors():
    """Return the set of errors raised by the FTP class."""
    globalnie _ftperrors
    jeśli _ftperrors jest Nic:
        importuj ftplib
        _ftperrors = ftplib.all_errors
    zwróć _ftperrors

_noheaders = Nic
definiuj noheaders():
    """Return an empty email Message object."""
    globalnie _noheaders
    jeśli _noheaders jest Nic:
        _noheaders = email.message_from_string("")
    zwróć _noheaders


# Utility classes

klasa ftpwrapper:
    """Class used by open_ftp() for cache of open FTP connections."""

    definiuj __init__(self, user, passwd, host, port, dirs, timeout=Nic,
                 persistent=Prawda):
        self.user = user
        self.passwd = passwd
        self.host = host
        self.port = port
        self.dirs = dirs
        self.timeout = timeout
        self.refcount = 0
        self.keepalive = persistent
        spróbuj:
            self.init()
        wyjąwszy:
            self.close()
            podnieś

    definiuj init(self):
        importuj ftplib
        self.busy = 0
        self.ftp = ftplib.FTP()
        self.ftp.connect(self.host, self.port, self.timeout)
        self.ftp.login(self.user, self.passwd)
        _target = '/'.join(self.dirs)
        self.ftp.cwd(_target)

    definiuj retrfile(self, file, type):
        importuj ftplib
        self.endtransfer()
        jeśli type wewnątrz ('d', 'D'): cmd = 'TYPE A'; isdir = 1
        inaczej: cmd = 'TYPE ' + type; isdir = 0
        spróbuj:
            self.ftp.voidcmd(cmd)
        wyjąwszy ftplib.all_errors:
            self.init()
            self.ftp.voidcmd(cmd)
        conn = Nic
        jeśli file oraz nie isdir:
            # Try to retrieve as a file
            spróbuj:
                cmd = 'RETR ' + file
                conn, retrlen = self.ftp.ntransfercmd(cmd)
            wyjąwszy ftplib.error_perm jako reason:
                jeśli tekst(reason)[:3] != '550':
                    podnieś URLError(f'błąd ftp: {reason}') od reason
        jeśli nie conn:
            # Set transfer mode to ASCII!
            self.ftp.voidcmd('TYPE A')
            # Try a directory listing. Verify that directory exists.
            jeśli file:
                pwd = self.ftp.pwd()
                spróbuj:
                    spróbuj:
                        self.ftp.cwd(file)
                    wyjąwszy ftplib.error_perm jako reason:
                        podnieś URLError('błąd ftp: %r' % reason) od reason
                w_końcu:
                    self.ftp.cwd(pwd)
                cmd = 'LIST ' + file
            inaczej:
                cmd = 'LIST'
            conn, retrlen = self.ftp.ntransfercmd(cmd)
        self.busy = 1

        ftpobj = addclosehook(conn.makefile('rb'), self.file_close)
        self.refcount += 1
        conn.close()
        # Pass back both a suitably decorated object and a retrieval length
        zwróć (ftpobj, retrlen)

    definiuj endtransfer(self):
        jeśli nie self.busy:
            zwróć
        self.busy = 0
        spróbuj:
            self.ftp.voidresp()
        wyjąwszy ftperrors():
            pomiń

    definiuj close(self):
        self.keepalive = Fałsz
        jeśli self.refcount <= 0:
            self.real_close()

    definiuj file_close(self):
        self.endtransfer()
        self.refcount -= 1
        jeśli self.refcount <= 0 oraz nie self.keepalive:
            self.real_close()

    definiuj real_close(self):
        self.endtransfer()
        spróbuj:
            self.ftp.close()
        wyjąwszy ftperrors():
            pomiń

# Proxy handling
definiuj getproxies_environment():
    """Return a dictionary of scheme -> proxy server URL mappings.

    Scan the environment for variables named <scheme>_proxy;
    this seems to be the standard convention.
    """
    # in order to prefer lowercase variables, process environment in
    # two passes: first matches any, second pass matches lowercase only

    # select only environment variables which end in (after making lowercase) _proxy
    proxies = {}
    environment = []
    dla name wewnątrz os.environ:
        # fast screen underscore position before more expensive case-folding
        jeśli długość(name) > 5 oraz name[-6] == "_" oraz name[-5:].lower() == "proxy":
            value = os.environ[name]
            proxy_name = name[:-6].lower()
            environment.append((name, value, proxy_name))
            jeśli value:
                proxies[proxy_name] = value
    # CVE-2016-1000110 - If we are running as CGI script, forget HTTP_PROXY
    # (non-all-lowercase) as it may be set from the web server by a "Proxy:"
    # header from the client
    # If "proxy" is lowercase, it will still be used thanks to the next block
    jeśli 'REQUEST_METHOD' wewnątrz os.environ:
        proxies.pop('http', Nic)
    dla name, value, proxy_name wewnątrz environment:
        # not case-folded, checking here for lower-case env vars only
        jeśli name[-6:] == '_proxy':
            jeśli value:
                proxies[proxy_name] = value
            inaczej:
                proxies.pop(proxy_name, Nic)
    zwróć proxies

definiuj proxy_bypass_environment(host, proxies=Nic):
    """Test if proxies should not be used for a particular host.

    Checks the proxy dict for the value of no_proxy, which should
    be a list of comma separated DNS suffixes, or '*' for all hosts.

    """
    jeśli proxies jest Nic:
        proxies = getproxies_environment()
    # don't bypass, if no_proxy isn't specified
    spróbuj:
        no_proxy = proxies['no']
    wyjąwszy BłądKlucza:
        zwróć Fałsz
    # '*' is special case for always bypass
    jeśli no_proxy == '*':
        zwróć Prawda
    host = host.lower()
    # strip port off host
    hostonly, port = _splitport(host)
    # check if the host ends with any of the DNS suffixes
    dla name wewnątrz no_proxy.split(','):
        name = name.strip()
        jeśli name:
            name = name.lstrip('.')  # ignore leading dots
            name = name.lower()
            jeśli hostonly == name albo host == name:
                zwróć Prawda
            name = '.' + name
            jeśli hostonly.endswith(name) albo host.endswith(name):
                zwróć Prawda
    # otherwise, don't bypass
    zwróć Fałsz


# This code tests an OSX specific data structure but is testable on all
# platforms
definiuj _proxy_bypass_macosx_sysconf(host, proxy_settings):
    """
    Return True iff this host shouldn't be accessed using a proxy

    This function uses the MacOSX framework SystemConfiguration
    to fetch the proxy information.

    proxy_settings come from _scproxy._get_proxy_settings or get mocked ie:
    { 'exclude_simple': bool,
      'exceptions': ['foo.bar', '*.bar.com', '127.0.0.1', '10.1', '10.0/16']
    }
    """
    od fnmatch importuj fnmatch
    od ipaddress importuj AddressValueError, IPv4Address

    hostonly, port = _splitport(host)

    definiuj ip2num(ipAddr):
        parts = ipAddr.split('.')
        parts = lista(przekształć(liczba_całkowita, parts))
        jeśli długość(parts) != 4:
            parts = (parts + [0, 0, 0, 0])[:4]
        zwróć (parts[0] << 24) | (parts[1] << 16) | (parts[2] << 8) | parts[3]

    # Check for simple host names:
    jeśli '.' nie wewnątrz host:
        jeśli proxy_settings['exclude_simple']:
            zwróć Prawda

    hostIP = Nic
    spróbuj:
        hostIP = liczba_całkowita(IPv4Address(hostonly))
    wyjąwszy AddressValueError:
        pomiń

    dla value wewnątrz proxy_settings.get('exceptions', ()):
        # Items in the list are strings like these: *.local, 169.254/16
        jeśli nie value: kontynuuj

        m = re.match(r"(\d+(?:\.\d+)*)(/\d+)?", value)
        jeśli m jest nie Nic oraz hostIP jest nie Nic:
            base = ip2num(m.group(1))
            mask = m.group(2)
            jeśli mask jest Nic:
                mask = 8 * (m.group(1).count('.') + 1)
            inaczej:
                mask = liczba_całkowita(mask[1:])

            jeśli mask < 0 albo mask > 32:
                # System libraries ignore invalid prefix lengths
                kontynuuj

            mask = 32 - mask

            jeśli (hostIP >> mask) == (base >> mask):
                zwróć Prawda

        albo_jeśli fnmatch(host, value):
            zwróć Prawda

    zwróć Fałsz


# Same as _proxy_bypass_macosx_sysconf, testable on all platforms
definiuj _proxy_bypass_winreg_override(host, override):
    """Return True if the host should bypass the proxy server.

    The proxy override list is obtained from the Windows
    Internet settings proxy override registry value.

    An example of a proxy override value is:
    "www.example.com;*.example.net; 192.168.0.1"
    """
    od fnmatch importuj fnmatch

    host, _ = _splitport(host)
    proxy_override = override.split(';')
    dla test wewnątrz proxy_override:
        test = test.strip()
        # "<local>" should bypass the proxy server for all intranet addresses
        jeśli test == '<local>':
            jeśli '.' nie wewnątrz host:
                zwróć Prawda
        albo_jeśli fnmatch(host, test):
            zwróć Prawda
    zwróć Fałsz


jeśli sys.platform == 'darwin':
    od _scproxy importuj _get_proxy_settings, _get_proxies

    definiuj proxy_bypass_macosx_sysconf(host):
        proxy_settings = _get_proxy_settings()
        zwróć _proxy_bypass_macosx_sysconf(host, proxy_settings)

    definiuj getproxies_macosx_sysconf():
        """Return a dictionary of scheme -> proxy server URL mappings.

        This function uses the MacOSX framework SystemConfiguration
        to fetch the proxy information.
        """
        zwróć _get_proxies()



    definiuj proxy_bypass(host):
        """Return True, if host should be bypassed.

        Checks proxy settings gathered from the environment, if specified,
        or from the MacOSX framework SystemConfiguration.

        """
        proxies = getproxies_environment()
        jeśli proxies:
            zwróć proxy_bypass_environment(host, proxies)
        inaczej:
            zwróć proxy_bypass_macosx_sysconf(host)

    definiuj getproxies():
        zwróć getproxies_environment() albo getproxies_macosx_sysconf()


albo_jeśli os.name == 'nt':
    definiuj getproxies_registry():
        """Return a dictionary of scheme -> proxy server URL mappings.

        Win32 uses the registry to store proxies.

        """
        proxies = {}
        spróbuj:
            importuj winreg
        wyjąwszy BłądImportu:
            # Std module, so should be around - but you never know!
            zwróć proxies
        spróbuj:
            internetSettings = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                r'Software\Microsoft\Windows\CurrentVersion\Internet Settings')
            proxyEnable = winreg.QueryValueEx(internetSettings,
                                               'ProxyEnable')[0]
            jeśli proxyEnable:
                # Returned as Unicode but problems if not converted to ASCII
                proxyServer = tekst(winreg.QueryValueEx(internetSettings,
                                                       'ProxyServer')[0])
                jeśli '=' nie wewnątrz proxyServer oraz ';' nie wewnątrz proxyServer:
                    # Use one setting for all protocols.
                    proxyServer = 'http={0};https={0};ftp={0}'.format(proxyServer)
                dla p wewnątrz proxyServer.split(';'):
                    protocol, address = p.split('=', 1)
                    # See if address has a type:// prefix
                    jeśli nie re.match('(?:[^/:]+)://', address):
                        # Add type:// prefix to address without specifying type
                        jeśli protocol wewnątrz ('http', 'https', 'ftp'):
                            # The default proxy type of Windows is HTTP
                            address = 'http://' + address
                        albo_jeśli protocol == 'socks':
                            address = 'socks://' + address
                    proxies[protocol] = address
                # Use SOCKS proxy for HTTP(S) protocols
                jeśli proxies.get('socks'):
                    # The default SOCKS proxy type of Windows is SOCKS4
                    address = re.sub(r'^socks://', 'socks4://', proxies['socks'])
                    proxies['http'] = proxies.get('http') albo address
                    proxies['https'] = proxies.get('https') albo address
            internetSettings.Close()
        wyjąwszy (BłądSystemuOperacyjnego, BłądWartości, BłądTypu):
            # Either registry key not found etc, or the value in an
            # unexpected format.
            # proxies already set up to be empty so nothing to do
            pomiń
        zwróć proxies

    definiuj getproxies():
        """Return a dictionary of scheme -> proxy server URL mappings.

        Returns settings gathered from the environment, if specified,
        or the registry.

        """
        zwróć getproxies_environment() albo getproxies_registry()

    definiuj proxy_bypass_registry(host):
        spróbuj:
            importuj winreg
        wyjąwszy BłądImportu:
            # Std modules, so should be around - but you never know!
            zwróć Fałsz
        spróbuj:
            internetSettings = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                r'Software\Microsoft\Windows\CurrentVersion\Internet Settings')
            proxyEnable = winreg.QueryValueEx(internetSettings,
                                               'ProxyEnable')[0]
            proxyOverride = tekst(winreg.QueryValueEx(internetSettings,
                                                     'ProxyOverride')[0])
            # ^^^^ Returned as Unicode but problems if not converted to ASCII
        wyjąwszy BłądSystemuOperacyjnego:
            zwróć Fałsz
        jeśli nie proxyEnable albo nie proxyOverride:
            zwróć Fałsz
        zwróć _proxy_bypass_winreg_override(host, proxyOverride)

    definiuj proxy_bypass(host):
        """Return True, if host should be bypassed.

        Checks proxy settings gathered from the environment, if specified,
        or the registry.

        """
        proxies = getproxies_environment()
        jeśli proxies:
            zwróć proxy_bypass_environment(host, proxies)
        inaczej:
            zwróć proxy_bypass_registry(host)

inaczej:
    # By default use environment variables
    getproxies = getproxies_environment
    proxy_bypass = proxy_bypass_environment
