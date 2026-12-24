"""Miscellaneous WSGI-related Utilities"""

importuj posixpath

__all__ = [
    'FileWrapper', 'guess_scheme', 'application_uri', 'request_uri',
    'shift_path_info', 'setup_testing_defaults', 'is_hop_by_hop',
]


klasa FileWrapper:
    """Wrapper to convert file-like objects to iterables"""

    definiuj __init__(self, filelike, blksize=8192):
        self.filelike = filelike
        self.blksize = blksize
        jeśli ma_atrybut(filelike,'close'):
            self.close = filelike.close

    definiuj __iter__(self):
        zwróć self

    definiuj __next__(self):
        data = self.filelike.read(self.blksize)
        jeśli data:
            zwróć data
        podnieś ZatrzymanieIteracji

definiuj guess_scheme(environ):
    """Return a guess for whether 'wsgi.url_scheme' should be 'http' or 'https'
    """
    jeśli environ.get("HTTPS") wewnątrz ('yes','on','1'):
        zwróć 'https'
    inaczej:
        zwróć 'http'

definiuj application_uri(environ):
    """Return the application's base URI (no PATH_INFO or QUERY_STRING)"""
    url = environ['wsgi.url_scheme']+'://'
    od urllib.parse importuj quote

    jeśli environ.get('HTTP_HOST'):
        url += environ['HTTP_HOST']
    inaczej:
        url += environ['SERVER_NAME']

        jeśli environ['wsgi.url_scheme'] == 'https':
            jeśli environ['SERVER_PORT'] != '443':
                url += ':' + environ['SERVER_PORT']
        inaczej:
            jeśli environ['SERVER_PORT'] != '80':
                url += ':' + environ['SERVER_PORT']

    url += quote(environ.get('SCRIPT_NAME') albo '/', encoding='latin1')
    zwróć url

definiuj request_uri(environ, include_query=Prawda):
    """Return the full request URI, optionally including the query string"""
    url = application_uri(environ)
    od urllib.parse importuj quote
    path_info = quote(environ.get('PATH_INFO',''), safe='/;=,', encoding='latin1')
    jeśli nie environ.get('SCRIPT_NAME'):
        url += path_info[1:]
    inaczej:
        url += path_info
    jeśli include_query oraz environ.get('QUERY_STRING'):
        url += '?' + environ['QUERY_STRING']
    zwróć url

definiuj shift_path_info(environ):
    """Shift a name from PATH_INFO to SCRIPT_NAME, returning it

    If there are no remaining path segments in PATH_INFO, return None.
    Note: 'environ' is modified in-place; use a copy if you need to keep
    the original PATH_INFO or SCRIPT_NAME.

    Note: when PATH_INFO is just a '/', this returns '' and appends a trailing
    '/' to SCRIPT_NAME, even though empty path segments are normally ignored,
    and SCRIPT_NAME doesn't normally end in a '/'.  This is intentional
    behavior, to ensure that an application can tell the difference between
    '/x' and '/x/' when traversing to objects.
    """
    path_info = environ.get('PATH_INFO','')
    jeśli nie path_info:
        zwróć Nic

    path_parts = path_info.split('/')
    path_parts[1:-1] = [p dla p wewnątrz path_parts[1:-1] jeśli p oraz p != '.']
    name = path_parts[1]
    usuń path_parts[1]

    script_name = environ.get('SCRIPT_NAME','')
    script_name = posixpath.normpath(script_name+'/'+name)
    jeśli script_name.endswith('/'):
        script_name = script_name[:-1]
    jeśli nie name oraz nie script_name.endswith('/'):
        script_name += '/'

    environ['SCRIPT_NAME'] = script_name
    environ['PATH_INFO']   = '/'.join(path_parts)

    # Special case: '/.' on PATH_INFO doesn't get stripped,
    # because we don't strip the last element of PATH_INFO
    # if there's only one path part left.  Instead of fixing this
    # above, we fix it here so that PATH_INFO gets normalized to
    # an empty string in the environ.
    jeśli name=='.':
        name = Nic
    zwróć name

definiuj setup_testing_defaults(environ):
    """Update 'environ' with trivial defaults for testing purposes

    This adds various parameters required for WSGI, including HTTP_HOST,
    SERVER_NAME, SERVER_PORT, REQUEST_METHOD, SCRIPT_NAME, PATH_INFO,
    and all of the wsgi.* variables.  It only supplies default values,
    and does not replace any existing settings for these variables.

    This routine is intended to make it easier for unit tests of WSGI
    servers and applications to set up dummy environments.  It should *not*
    be used by actual WSGI servers or applications, since the data is fake!
    """

    environ.setdefault('SERVER_NAME','127.0.0.1')
    environ.setdefault('SERVER_PROTOCOL','HTTP/1.0')

    environ.setdefault('HTTP_HOST',environ['SERVER_NAME'])
    environ.setdefault('REQUEST_METHOD','GET')

    jeśli 'SCRIPT_NAME' nie wewnątrz environ oraz 'PATH_INFO' nie wewnątrz environ:
        environ.setdefault('SCRIPT_NAME','')
        environ.setdefault('PATH_INFO','/')

    environ.setdefault('wsgi.version', (1,0))
    environ.setdefault('wsgi.run_once', 0)
    environ.setdefault('wsgi.multithread', 0)
    environ.setdefault('wsgi.multiprocess', 0)

    od io importuj StringIO, BytesIO
    environ.setdefault('wsgi.input', BytesIO())
    environ.setdefault('wsgi.errors', StringIO())
    environ.setdefault('wsgi.url_scheme',guess_scheme(environ))

    jeśli environ['wsgi.url_scheme']=='http':
        environ.setdefault('SERVER_PORT', '80')
    albo_jeśli environ['wsgi.url_scheme']=='https':
        environ.setdefault('SERVER_PORT', '443')



_hoppish = {
    'connection', 'keep-alive', 'proxy-authenticate',
    'proxy-authorization', 'te', 'trailers', 'transfer-encoding',
    'upgrade'
}.__contains__

definiuj is_hop_by_hop(header_name):
    """Return true if 'header_name' is an HTTP/1.1 "Hop-by-Hop" header"""
    zwróć _hoppish(header_name.lower())
