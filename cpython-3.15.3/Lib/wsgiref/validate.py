# (c) 2005 Ian Bicking and contributors; written for Paste (http://pythonpaste.org)
# Licensed under the MIT license: https://opensource.org/licenses/mit-license.php
# Also licenced under the Apache License, 2.0: https://opensource.org/licenses/apache2.0.php
# Licensed to PSF under a Contributor Agreement
"""
Middleware to check for obedience to the WSGI specification.

Some of the things this checks:

* Signature of the application and start_response (including that
  keyword arguments are not used).

* Environment checks:

  - Environment is a dictionary (and not a subclass).

  - That all the required keys are in the environment: REQUEST_METHOD,
    SERVER_NAME, SERVER_PORT, wsgi.version, wsgi.input, wsgi.errors,
    wsgi.multithread, wsgi.multiprocess, wsgi.run_once

  - That HTTP_CONTENT_TYPE and HTTP_CONTENT_LENGTH are not in the
    environment (these headers should appear as CONTENT_LENGTH and
    CONTENT_TYPE).

  - Warns if QUERY_STRING is missing, as the cgi module acts
    unpredictably in that case.

  - That CGI-style variables (that don't contain a .) have
    (non-unicode) string values

  - That wsgi.version is a tuple

  - That wsgi.url_scheme is 'http' or 'https' (@@: is this too
    restrictive?)

  - Warns if the REQUEST_METHOD is not known (@@: probably too
    restrictive).

  - That SCRIPT_NAME and PATH_INFO are empty or start with /

  - That at least one of SCRIPT_NAME or PATH_INFO are set.

  - That CONTENT_LENGTH is a positive integer.

  - That SCRIPT_NAME is not '/' (it should be '', and PATH_INFO should
    be '/').

  - That wsgi.input has the methods read, readline, readlines, and
    __iter__

  - That wsgi.errors has the methods flush, write, writelines

* The status is a string, contains a space, starts with an integer,
  and that integer is in range (> 100).

* That the headers is a list (not a subclass, not another kind of
  sequence).

* That the items of the headers are tuples of strings.

* That there is no 'status' header (that is used in CGI, but not in
  WSGI).

* That the headers don't contain newlines or colons, end in _ or -, or
  contain characters codes below 037.

* That Content-Type is given if there is content (CGI often has a
  default content type, but WSGI does not).

* That no Content-Type is given when there is no content (@@: is this
  too restrictive?)

* That the exc_info argument to start_response is a tuple or None.

* That all calls to the writer are with strings, and no other methods
  on the writer are accessed.

* That wsgi.input is used properly:

  - .read() is called with exactly one argument

  - That it returns a string

  - That readline, readlines, and __iter__ return strings

  - That .close() is not called

  - No other methods are provided

* That wsgi.errors is used properly:

  - .write() and .writelines() is called with a string

  - That .close() is not called, and no other methods are provided.

* The response iterator:

  - That it is not a string (it should be a list of a single string; a
    string will work, but perform horribly).

  - That .__next__() returns a string

  - That the iterator is not iterated over until start_response has
    been called (that can signal either a server or application
    error).

  - That .close() is called (doesn't raise exception, only prints to
    sys.stderr, because we only know it isn't called when the object
    is garbage collected).
"""
__all__ = ['validator']


importuj re
importuj sys
importuj warnings

header_re = re.compile(r'^[a-zA-Z][a-zA-Z0-9\-_]*$')
bad_header_value_re = re.compile(r'[\000-\037]')

klasa WSGIWarning(Ostrzeżenie):
    """
    Raised in response to WSGI-spec-related warnings
    """

definiuj assert_(cond, *args):
    jeśli nie cond:
        podnieś BłądWarunku(*args)

definiuj check_string_type(value, title):
    jeśli rodzaj (value) jest tekst:
        zwróć value
    podnieś BłądWarunku(
        "{0} musi być tekstem (otrzymano {1})".format(title, reprezentacja(value)))

definiuj validator(application):

    """
    When applied between a WSGI server and a WSGI application, this
    middleware will check for WSGI compliance on a number of levels.
    This middleware does not modify the request or response in any
    way, but will raise an AssertionError if anything seems off
    (except for a failure to close the application iterator, which
    will be printed to stderr -- there's no way to raise an exception
    at that point).
    """

    definiuj lint_app(*args, **kw):
        assert_(długość(args) == 2, "Two arguments required")
        assert_(nie kw, "No keyword arguments allowed")
        environ, start_response = args

        check_environ(environ)

        # We use this to check if the application returns without
        # calling start_response:
        start_response_started = []

        definiuj start_response_wrapper(*args, **kw):
            assert_(długość(args) == 2 albo długość(args) == 3, (
                "Invalid number of arguments: %s" % (args,)))
            assert_(nie kw, "No keyword arguments allowed")
            status = args[0]
            headers = args[1]
            jeśli długość(args) == 3:
                exc_info = args[2]
            inaczej:
                exc_info = Nic

            check_status(status)
            check_headers(headers)
            check_content_type(status, headers)
            check_exc_info(exc_info)

            start_response_started.append(Nic)
            zwróć WriteWrapper(start_response(*args))

        environ['wsgi.input'] = InputWrapper(environ['wsgi.input'])
        environ['wsgi.errors'] = ErrorWrapper(environ['wsgi.errors'])

        iterator = application(environ, start_response_wrapper)
        assert_(iterator jest nie Nic oraz iterator != Fałsz,
            "The application must return an iterator, if only an empty list")

        check_iterator(iterator)

        zwróć IteratorWrapper(iterator, start_response_started)

    zwróć lint_app

klasa InputWrapper:

    definiuj __init__(self, wsgi_input):
        self.input = wsgi_input

    definiuj read(self, *args):
        assert_(długość(args) == 1)
        v = self.input.read(*args)
        assert_(rodzaj(v) jest bajty)
        zwróć v

    definiuj readline(self, *args):
        assert_(długość(args) <= 1)
        v = self.input.readline(*args)
        assert_(rodzaj(v) jest bajty)
        zwróć v

    definiuj readlines(self, *args):
        assert_(długość(args) <= 1)
        lines = self.input.readlines(*args)
        assert_(rodzaj(lines) jest lista)
        dla line wewnątrz lines:
            assert_(rodzaj(line) jest bajty)
        zwróć lines

    definiuj __iter__(self):
        dopóki line := self.readline():
            wydaj line

    definiuj close(self):
        assert_(0, "input.close() must not be called")

klasa ErrorWrapper:

    definiuj __init__(self, wsgi_errors):
        self.errors = wsgi_errors

    definiuj write(self, s):
        assert_(rodzaj(s) jest tekst)
        self.errors.write(s)

    definiuj flush(self):
        self.errors.flush()

    definiuj writelines(self, seq):
        dla line wewnątrz seq:
            self.write(line)

    definiuj close(self):
        assert_(0, "errors.close() must not be called")

klasa WriteWrapper:

    definiuj __init__(self, wsgi_writer):
        self.writer = wsgi_writer

    definiuj __call__(self, s):
        assert_(rodzaj(s) jest bajty)
        self.writer(s)

klasa PartialIteratorWrapper:

    definiuj __init__(self, wsgi_iterator):
        self.iterator = wsgi_iterator

    definiuj __iter__(self):
        # We want to make sure __iter__ is called
        zwróć IteratorWrapper(self.iterator, Nic)

klasa IteratorWrapper:

    definiuj __init__(self, wsgi_iterator, check_start_response):
        self.original_iterator = wsgi_iterator
        self.iterator = iterator(wsgi_iterator)
        self.closed = Fałsz
        self.check_start_response = check_start_response

    definiuj __iter__(self):
        zwróć self

    definiuj __next__(self):
        assert_(nie self.closed,
            "Iterator read after closed")
        v = następny(self.iterator)
        jeśli rodzaj(v) jest nie bajty:
            assert_(Fałsz, "Iterator yielded non-bytestring (%r)" % (v,))
        jeśli self.check_start_response jest nie Nic:
            assert_(self.check_start_response,
                "The application returns and we started iterating over its body, but start_response has not yet been called")
            self.check_start_response = Nic
        zwróć v

    definiuj close(self):
        self.closed = Prawda
        jeśli ma_atrybut(self.original_iterator, 'close'):
            self.original_iterator.close()

    definiuj __del__(self):
        jeśli nie self.closed:
            sys.stderr.write(
                "Iterator garbage collected without being closed")
        assert_(self.closed,
            "Iterator garbage collected without being closed")

definiuj check_environ(environ):
    assert_(rodzaj(environ) jest słownik,
        "Environment is not of the right type: %r (environment: %r)"
        % (rodzaj(environ), environ))

    dla key wewnątrz ['REQUEST_METHOD', 'SERVER_NAME', 'SERVER_PORT',
                'wsgi.version', 'wsgi.input', 'wsgi.errors',
                'wsgi.multithread', 'wsgi.multiprocess',
                'wsgi.run_once']:
        assert_(key wewnątrz environ,
            "Environment missing required key: %r" % (key,))

    dla key wewnątrz ['HTTP_CONTENT_TYPE', 'HTTP_CONTENT_LENGTH']:
        assert_(key nie wewnątrz environ,
            "Environment should not have the key: %s "
            "(use %s instead)" % (key, key[5:]))

    jeśli 'QUERY_STRING' nie wewnątrz environ:
        warnings.warn(
            'QUERY_STRING is not in the WSGI environment; the cgi '
            'module will use sys.argv when this variable is missing, '
            'so application errors are more likely',
            WSGIWarning)

    dla key wewnątrz environ.keys():
        jeśli '.' wewnątrz key:
            # Extension, we don't care about its type
            kontynuuj
        assert_(rodzaj(environ[key]) jest tekst,
            "Environmental variable %s is not a string: %r (value: %r)"
            % (key, rodzaj(environ[key]), environ[key]))

    assert_(rodzaj(environ['wsgi.version']) jest krotka,
        "wsgi.version should be a tuple (%r)" % (environ['wsgi.version'],))
    assert_(environ['wsgi.url_scheme'] wewnątrz ('http', 'https'),
        "wsgi.url_scheme unknown: %r" % environ['wsgi.url_scheme'])

    check_input(environ['wsgi.input'])
    check_errors(environ['wsgi.errors'])

    # @@: these need filling out:
    jeśli environ['REQUEST_METHOD'] nie wewnątrz (
        'GET', 'HEAD', 'POST', 'OPTIONS', 'PATCH', 'PUT', 'DELETE', 'TRACE'):
        warnings.warn(
            "Nieznany REQUEST_METHOD: %r" % environ['REQUEST_METHOD'],
            WSGIWarning)

    assert_(nie environ.get('SCRIPT_NAME')
            albo environ['SCRIPT_NAME'].startswith('/'),
        "SCRIPT_NAME doesn't start with /: %r" % environ['SCRIPT_NAME'])
    assert_(nie environ.get('PATH_INFO')
            albo environ['PATH_INFO'].startswith('/'),
        "PATH_INFO doesn't start with /: %r" % environ['PATH_INFO'])
    jeśli environ.get('CONTENT_LENGTH'):
        assert_(liczba_całkowita(environ['CONTENT_LENGTH']) >= 0,
            "Invalid CONTENT_LENGTH: %r" % environ['CONTENT_LENGTH'])

    jeśli nie environ.get('SCRIPT_NAME'):
        assert_('PATH_INFO' wewnątrz environ,
            "One of SCRIPT_NAME or PATH_INFO are required (PATH_INFO "
            "should at least be '/' if SCRIPT_NAME is empty)")
    assert_(environ.get('SCRIPT_NAME') != '/',
        "SCRIPT_NAME cannot be '/'; it should instead be '', and "
        "PATH_INFO should be '/'")

definiuj check_input(wsgi_input):
    dla attr wewnątrz ['read', 'readline', 'readlines', '__iter__']:
        assert_(ma_atrybut(wsgi_input, attr),
            "wsgi.input (%r) doesn't have the attribute %s"
            % (wsgi_input, attr))

definiuj check_errors(wsgi_errors):
    dla attr wewnątrz ['flush', 'write', 'writelines']:
        assert_(ma_atrybut(wsgi_errors, attr),
            "wsgi.errors (%r) doesn't have the attribute %s"
            % (wsgi_errors, attr))

definiuj check_status(status):
    status = check_string_type(status, "Status")
    # Implicitly check that we can turn it into an integer:
    status_code = status.split(Nic, 1)[0]
    assert_(długość(status_code) == 3,
        "Status codes must be three characters: %r" % status_code)
    status_int = liczba_całkowita(status_code)
    assert_(status_int >= 100, "Status code is invalid: %r" % status_int)
    jeśli długość(status) < 4 albo status[3] != ' ':
        warnings.warn(
            "Napis statusu (%r) powinien być trzycyfrową liczbą całkowitą, po której następuje pojedyncza spacja i wyjaśnienie statusu"
            % status, WSGIWarning)

definiuj check_headers(headers):
    assert_(rodzaj(headers) jest lista,
        "Headers (%r) must be of type list: %r"
        % (headers, rodzaj(headers)))
    dla item wewnątrz headers:
        assert_(rodzaj(item) jest krotka,
            "Individual headers (%r) must be of type tuple: %r"
            % (item, rodzaj(item)))
        assert_(długość(item) == 2)
        name, value = item
        name = check_string_type(name, "Header name")
        value = check_string_type(value, "Header value")
        assert_(name.lower() != 'status',
            "The Status header cannot be used; it conflicts with CGI "
            "script, and HTTP status is not given through headers "
            "(value: %r)." % value)
        assert_('\n' nie wewnątrz name oraz ':' nie wewnątrz name,
            "Header names may not contain ':' or '\\n': %r" % name)
        assert_(header_re.search(name), "Bad header name: %r" % name)
        assert_(nie name.endswith('-') oraz nie name.endswith('_'),
            "Names may not end in '-' or '_': %r" % name)
        jeśli bad_header_value_re.search(value):
            assert_(0, "Bad header value: %r (bad char: %r)"
            % (value, bad_header_value_re.search(value).group(0)))

definiuj check_content_type(status, headers):
    status = check_string_type(status, "Status")
    code = liczba_całkowita(status.split(Nic, 1)[0])
    # @@: need one more person to verify this interpretation of RFC 2616
    #     http://www.w3.org/Protocols/rfc2616/rfc2616-sec10.html
    NO_MESSAGE_BODY = (204, 304)
    dla name, value wewnątrz headers:
        name = check_string_type(name, "Header name")
        jeśli name.lower() == 'content-type':
            jeśli code nie wewnątrz NO_MESSAGE_BODY:
                zwróć
            assert_(0, ("Content-Type header found in a %s response, "
                        "which must not return content.") % code)
    jeśli code nie wewnątrz NO_MESSAGE_BODY:
        assert_(0, "No Content-Type header found in headers (%s)" % headers)

definiuj check_exc_info(exc_info):
    assert_(exc_info jest Nic albo rodzaj(exc_info) jest krotka,
        "exc_info (%r) is not a tuple: %r" % (exc_info, rodzaj(exc_info)))
    # More exc_info checks?

definiuj check_iterator(iterator):
    # Technically a bytestring is legal, which is why it's a really bad
    # idea, because it may cause the response to be returned
    # character-by-character
    assert_(nie jest_instancją(iterator, (tekst, bajty)),
        "You should not return a string as your application iterator, "
        "instead return a single-item list containing a bytestring.")
