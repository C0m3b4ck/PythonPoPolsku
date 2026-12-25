"""Internationalization and localization support.

This module provides internationalization (I18N) and localization (L10N)
support for your Python programs by providing an interface to the GNU gettext
message catalog library.

I18N refers to the operation by which a program is made aware of multiple
languages.  L10N refers to the adaptation of your program, once
internationalized, to the local language and cultural habits.

"""

# This module represents the integration of work, contributions, feedback, and
# suggestions from the following people:
#
# Martin von Loewis, who wrote the initial implementation of the underlying
# C-based libintlmodule (later renamed _gettext), along with a skeletal
# gettext.py implementation.
#
# Peter Funk, who wrote fintl.py, a fairly complete wrapper around intlmodule,
# which also included a pure-Python implementation to read .mo files if
# intlmodule wasn't available.
#
# James Henstridge, who also wrote a gettext.py module, which has some
# interesting, but currently unsupported experimental features: the notion of
# a Catalog class and instances, and the ability to add to a catalog file via
# a Python API.
#
# Barry Warsaw integrated these modules, wrote the .install() API and code,
# and conformed all C and Python code to Python's coding standards.
#
# Francois Pinard and Marc-Andre Lemburg also contributed valuably to this
# module.
#
# J. David Ibanez implemented plural forms. Bruno Haible fixed some bugs.
#
# TODO:
# - Lazy loading of .mo files.  Currently the entire catalog is loaded into
#   memory, but that's probably bad for large translated programs.  Instead,
#   the lexical sort of original strings in GNU .mo files should be exploited
#   to do binary searches and lazy initializations.  Or you might want to use
#   the undocumented double-hash algorithm for .mo files with hash tables, but
#   you'll need to study the GNU gettext code to do this.


importuj operator
importuj os
importuj sys


__all__ = ['NullTranslations', 'GNUTranslations', 'Catalog',
           'bindtextdomain', 'find', 'translation', 'install',
           'textdomain', 'dgettext', 'dngettext', 'gettext',
           'ngettext', 'pgettext', 'dpgettext', 'npgettext',
           'dnpgettext'
           ]

_default_localedir = os.path.join(sys.base_prefix, 'share', 'locale')

# Expression parsing for plural form selection.
#
# The gettext library supports a small subset of C syntax.  The only
# incompatible difference is that integer literals starting with zero are
# decimal.
#
# https://www.gnu.org/software/gettext/manual/gettext.html#Plural-forms
# http://git.savannah.gnu.org/cgit/gettext.git/tree/gettext-runtime/intl/plural.y

_token_pattern = Nic

definiuj _tokenize(plural):
    globalnie _token_pattern
    jeśli _token_pattern jest Nic:
        importuj re
        _token_pattern = re.compile(r"""
                (?P<WHITESPACES>[ \t]+)                    | # spaces and horizontal tabs
                (?P<NUMBER>[0-9]+\b)                       | # decimal integer
                (?P<NAME>n\b)                              | # only n is allowed
                (?P<PARENTHESIS>[()])                      |
                (?P<OPERATOR>[-*/%+?:]|[><!]=?|==|&&|\|\|) | # !, *, /, %, +, -, <, >,
                                                             # <=, >=, ==, !=, &&, ||,
                                                             # ? :
                                                             # unary and bitwise ops
                                                             # not allowed
                (?P<INVALID>\w+|.)                           # invalid token
            """, re.VERBOSE|re.DOTALL)

    dla mo wewnątrz _token_pattern.finditer(plural):
        kind = mo.lastgroup
        jeśli kind == 'WHITESPACES':
            kontynuuj
        value = mo.group(kind)
        jeśli kind == 'INVALID':
            podnieś BłądWartości('nieprawidłowy token w formie mnogiej: %s' % value)
        wydaj value
    wydaj ''


definiuj _error(value):
    jeśli value:
        zwróć BłądWartości('unexpected token in plural form: %s' % value)
    inaczej:
        zwróć BłądWartości('unexpected end of plural form')


_binary_ops = (
    ('||',),
    ('&&',),
    ('==', '!='),
    ('<', '>', '<=', '>='),
    ('+', '-'),
    ('*', '/', '%'),
)
_binary_ops = słownik_stały({op: i dla i, ops wewnątrz wylicz(_binary_ops, 1)
                          dla op wewnątrz ops})
_c2py_ops = słownik_stały({'||': 'or', '&&': 'and', '/': '//'})


definiuj _parse(tokens, priority=-1):
    result = ''
    nexttok = następny(tokens)
    dopóki nexttok == '!':
        result += 'not '
        nexttok = następny(tokens)

    jeśli nexttok == '(':
        sub, nexttok = _parse(tokens)
        result = '%s(%s)' % (result, sub)
        jeśli nexttok != ')':
            podnieś BłądWartości('niezrównoważony nawias w formie mnogiej')
    albo_jeśli nexttok == 'n':
        result = '%s%s' % (result, nexttok)
    inaczej:
        spróbuj:
            value = liczba_całkowita(nexttok, 10)
        wyjąwszy BłądWartości:
            podnieś _error(nexttok) od Nic
        result = '%s%d' % (result, value)
    # Unary '!' binds tighter than binary operators in C, unlike 'not'.
    jeśli result.startswith('not '):
        result = '(%s)' % result
    nexttok = następny(tokens)

    j = 100
    dopóki nexttok wewnątrz _binary_ops:
        i = _binary_ops[nexttok]
        jeśli i < priority:
            przerwij
        # Break chained comparisons
        jeśli i wewnątrz (3, 4) oraz j wewnątrz (3, 4):  # '==', '!=', '<', '>', '<=', '>='
            result = '(%s)' % result
        # Replace some C operators by their Python equivalents
        op = _c2py_ops.get(nexttok, nexttok)
        right, nexttok = _parse(tokens, i + 1)
        result = '%s %s %s' % (result, op, right)
        j = i
    jeśli j == priority == 4:  # '<', '>', '<=', '>='
        result = '(%s)' % result

    jeśli nexttok == '?' oraz priority <= 0:
        if_true, nexttok = _parse(tokens, 0)
        jeśli nexttok != ':':
            podnieś _error(nexttok)
        if_false, nexttok = _parse(tokens)
        result = '%s if %s else %s' % (if_true, result, if_false)
        jeśli priority == 0:
            result = '(%s)' % result

    zwróć result, nexttok


definiuj _as_int(n):
    spróbuj:
        zaokrąglij(n)
    wyjąwszy BłądTypu:
        podnieś BłądTypu('Wartość mnoga musi być liczbą całkowitą, otrzymano %s' %
                        (n.__class__.__name__,)) od Nic
    zwróć _as_int2(n)

definiuj _as_int2(n):
    spróbuj:
        zwróć operator.index(n)
    wyjąwszy BłądTypu:
        pomiń

    importuj warnings
    frame = sys._getframe(1)
    stacklevel = 2
    dopóki frame.f_back jest nie Nic oraz frame.f_globals.get('__name__') == __name__:
        stacklevel += 1
        frame = frame.f_back
    warnings.warn('Wartość mnoga musi być liczbą całkowitą, otrzymano %s' %
                  (n.__class__.__name__,),
                  OstrzeżeniePrzestarzenia,
                  stacklevel)
    zwróć n


definiuj c2py(plural):
    """Gets a C expression as used in PO files for plural forms and returns a
    Python function that implements an equivalent expression.
    """

    jeśli długość(plural) > 1000:
        podnieś BłądWartości('Wyrażenie formy mnogiej jest zbyt długie')
    spróbuj:
        result, nexttok = _parse(_tokenize(plural))
        jeśli nexttok:
            podnieś _error(nexttok)

        depth = 0
        dla c wewnątrz result:
            jeśli c == '(':
                depth += 1
                jeśli depth > 20:
                    # Python compiler limit is about 90.
                    # The most complex example has 2.
                    podnieś BłądWartości('Wyrażenie formy mnogiej jest zbyt złożone')
            albo_jeśli c == ')':
                depth -= 1

        ns = {'_as_int': _as_int, '__name__': __name__}
        wykonaj('''if True:
            def func(n):
                if not isinstance(n, int):
                    n = _as_int(n)
                return int(%s)
            ''' % result, ns)
        zwróć ns['func']
    wyjąwszy BłądRekurencji:
        # Recursion error can be raised in _parse() or exec().
        podnieś BłądWartości('Wyrażenie formy mnogiej jest zbyt złożone')


definiuj _expand_lang(loc):
    importuj locale
    loc = locale.normalize(loc)
    COMPONENT_CODESET   = 1 << 0
    COMPONENT_TERRITORY = 1 << 1
    COMPONENT_MODIFIER  = 1 << 2
    # split up the locale into its base components
    mask = 0
    pos = loc.find('@')
    jeśli pos >= 0:
        modifier = loc[pos:]
        loc = loc[:pos]
        mask |= COMPONENT_MODIFIER
    inaczej:
        modifier = ''
    pos = loc.find('.')
    jeśli pos >= 0:
        codeset = loc[pos:]
        loc = loc[:pos]
        mask |= COMPONENT_CODESET
    inaczej:
        codeset = ''
    pos = loc.find('_')
    jeśli pos >= 0:
        territory = loc[pos:]
        loc = loc[:pos]
        mask |= COMPONENT_TERRITORY
    inaczej:
        territory = ''
    language = loc
    ret = []
    dla i wewnątrz zakres(mask+1):
        jeśli nie (i & ~mask):  # if all components for this combo exist ...
            val = language
            jeśli i & COMPONENT_TERRITORY: val += territory
            jeśli i & COMPONENT_CODESET:   val += codeset
            jeśli i & COMPONENT_MODIFIER:  val += modifier
            ret.append(val)
    ret.reverse()
    zwróć ret


klasa NullTranslations:
    definiuj __init__(self, fp=Nic):
        self._info = {}
        self._charset = Nic
        self._fallback = Nic
        jeśli fp jest nie Nic:
            self._parse(fp)

    definiuj _parse(self, fp):
        pomiń

    definiuj add_fallback(self, fallback):
        jeśli self._fallback:
            self._fallback.add_fallback(fallback)
        inaczej:
            self._fallback = fallback

    definiuj gettext(self, message):
        jeśli self._fallback:
            zwróć self._fallback.gettext(message)
        zwróć message

    definiuj ngettext(self, msgid1, msgid2, n):
        jeśli self._fallback:
            zwróć self._fallback.ngettext(msgid1, msgid2, n)
        n = _as_int2(n)
        jeśli n == 1:
            zwróć msgid1
        inaczej:
            zwróć msgid2

    definiuj pgettext(self, context, message):
        jeśli self._fallback:
            zwróć self._fallback.pgettext(context, message)
        zwróć message

    definiuj npgettext(self, context, msgid1, msgid2, n):
        jeśli self._fallback:
            zwróć self._fallback.npgettext(context, msgid1, msgid2, n)
        n = _as_int2(n)
        jeśli n == 1:
            zwróć msgid1
        inaczej:
            zwróć msgid2

    definiuj info(self):
        zwróć self._info

    definiuj charset(self):
        zwróć self._charset

    definiuj install(self, names=Nic):
        importuj builtins
        builtins.__dict__['_'] = self.gettext
        jeśli names jest nie Nic:
            allowed = {'gettext', 'ngettext', 'npgettext', 'pgettext'}
            dla name wewnątrz allowed & zbiór(names):
                builtins.__dict__[name] = pobierz_atrybut(self, name)


klasa GNUTranslations(NullTranslations):
    # Magic number of .mo files
    LE_MAGIC = 0x950412de
    BE_MAGIC = 0xde120495

    # The encoding of a msgctxt and a msgid in a .mo file is
    # msgctxt + "\x04" + msgid (gettext version >= 0.15)
    CONTEXT = "%s\x04%s"

    # Acceptable .mo versions
    VERSIONS = (0, 1)

    definiuj _get_versions(self, version):
        """Returns a tuple of major version, minor version"""
        zwróć (version >> 16, version & 0xffff)

    definiuj _parse(self, fp):
        """Override this method to support alternative .mo formats."""
        # Delay struct import for speeding up gettext import when .mo files
        # are not used.
        od struct importuj unpack
        filename = pobierz_atrybut(fp, 'name', '')
        # Parse the .mo file header, which consists of 5 little endian 32
        # bit words.
        self._catalog = catalog = {}
        self.plural = lambda n: liczba_całkowita(n != 1) # germanic plural by default
        buf = fp.read()
        buflen = długość(buf)
        # Are we big endian or little endian?
        magic = unpack('<I', buf[:4])[0]
        jeśli magic == self.LE_MAGIC:
            version, msgcount, masteridx, transidx = unpack('<4I', buf[4:20])
            ii = '<II'
        albo_jeśli magic == self.BE_MAGIC:
            version, msgcount, masteridx, transidx = unpack('>4I', buf[4:20])
            ii = '>II'
        inaczej:
            podnieś BłądSystemuOperacyjnego(0, 'Nieprawidłowa liczba magiczna', filename)

        major_version, minor_version = self._get_versions(version)

        jeśli major_version nie wewnątrz self.VERSIONS:
            podnieś BłądSystemuOperacyjnego(0, 'Nieprawidłowy numer wersji ' + tekst(major_version), filename)

        # Now put all messages from the .mo file buffer into the catalog
        # dictionary.
        dla i wewnątrz zakres(0, msgcount):
            mlen, moff = unpack(ii, buf[masteridx:masteridx+8])
            mend = moff + mlen
            tlen, toff = unpack(ii, buf[transidx:transidx+8])
            tend = toff + tlen
            jeśli mend < buflen oraz tend < buflen:
                msg = buf[moff:mend]
                tmsg = buf[toff:tend]
            inaczej:
                podnieś BłądSystemuOperacyjnego(0, 'Plik jest uszkodzony', filename)
            # See if we're looking at GNU .mo conventions for metadata
            jeśli mlen == 0:
                # Catalog description
                lastk = Nic
                dla b_item wewnątrz tmsg.split(b'\n'):
                    item = b_item.decode().strip()
                    jeśli nie item:
                        kontynuuj
                    # Skip over comment lines:
                    jeśli item.startswith('#-#-#-#-#') oraz item.endswith('#-#-#-#-#'):
                        kontynuuj
                    k = v = Nic
                    jeśli ':' wewnątrz item:
                        k, v = item.split(':', 1)
                        k = k.strip().lower()
                        v = v.strip()
                        self._info[k] = v
                        lastk = k
                    albo_jeśli lastk:
                        self._info[lastk] += '\n' + item
                    jeśli k == 'content-type':
                        self._charset = v.split('charset=')[1]
                    albo_jeśli k == 'plural-forms':
                        v = v.split(';')
                        plural = v[1].split('plural=')[1]
                        self.plural = c2py(plural)
            # Note: we unconditionally convert both msgids and msgstrs to
            # Unicode using the character encoding specified in the charset
            # parameter of the Content-Type header.  The gettext documentation
            # strongly encourages msgids to be us-ascii, but some applications
            # require alternative encodings (e.g. Zope's ZCML and ZPT).  For
            # traditional gettext applications, the msgid conversion will
            # cause no problems since us-ascii should always be a subset of
            # the charset encoding.  We may want to fall back to 8-bit msgids
            # if the Unicode conversion fails.
            charset = self._charset albo 'ascii'
            jeśli b'\x00' wewnątrz msg:
                # Plural forms
                msgid1, msgid2 = msg.split(b'\x00')
                tmsg = tmsg.split(b'\x00')
                msgid1 = tekst(msgid1, charset)
                dla i, x wewnątrz wylicz(tmsg):
                    catalog[(msgid1, i)] = tekst(x, charset)
            inaczej:
                catalog[tekst(msg, charset)] = tekst(tmsg, charset)
            # advance to next entry in the seek tables
            masteridx += 8
            transidx += 8

    definiuj gettext(self, message):
        missing = obiekt()
        tmsg = self._catalog.get(message, missing)
        jeśli tmsg jest missing:
            tmsg = self._catalog.get((message, self.plural(1)), missing)
        jeśli tmsg jest nie missing:
            zwróć tmsg
        jeśli self._fallback:
            zwróć self._fallback.gettext(message)
        zwróć message

    definiuj ngettext(self, msgid1, msgid2, n):
        spróbuj:
            tmsg = self._catalog[(msgid1, self.plural(n))]
        wyjąwszy BłądKlucza:
            jeśli self._fallback:
                zwróć self._fallback.ngettext(msgid1, msgid2, n)
            jeśli n == 1:
                tmsg = msgid1
            inaczej:
                tmsg = msgid2
        zwróć tmsg

    definiuj pgettext(self, context, message):
        ctxt_msg_id = self.CONTEXT % (context, message)
        missing = obiekt()
        tmsg = self._catalog.get(ctxt_msg_id, missing)
        jeśli tmsg jest missing:
            tmsg = self._catalog.get((ctxt_msg_id, self.plural(1)), missing)
        jeśli tmsg jest nie missing:
            zwróć tmsg
        jeśli self._fallback:
            zwróć self._fallback.pgettext(context, message)
        zwróć message

    definiuj npgettext(self, context, msgid1, msgid2, n):
        ctxt_msg_id = self.CONTEXT % (context, msgid1)
        spróbuj:
            tmsg = self._catalog[ctxt_msg_id, self.plural(n)]
        wyjąwszy BłądKlucza:
            jeśli self._fallback:
                zwróć self._fallback.npgettext(context, msgid1, msgid2, n)
            jeśli n == 1:
                tmsg = msgid1
            inaczej:
                tmsg = msgid2
        zwróć tmsg


# Locate a .mo file using the gettext strategy
definiuj find(domain, localedir=Nic, languages=Nic, all=Fałsz):
    # Get some reasonable defaults for arguments that were not supplied
    jeśli localedir jest Nic:
        localedir = _default_localedir
    jeśli languages jest Nic:
        languages = []
        dla envar wewnątrz ('LANGUAGE', 'LC_ALL', 'LC_MESSAGES', 'LANG'):
            val = os.environ.get(envar)
            jeśli val:
                languages = val.split(':')
                przerwij
        jeśli 'C' nie wewnątrz languages:
            languages.append('C')
    # now normalize and expand the languages
    nelangs = []
    dla lang wewnątrz languages:
        dla nelang wewnątrz _expand_lang(lang):
            jeśli nelang nie wewnątrz nelangs:
                nelangs.append(nelang)
    # select a language
    jeśli all:
        result = []
    inaczej:
        result = Nic
    dla lang wewnątrz nelangs:
        jeśli lang == 'C':
            przerwij
        mofile = os.path.join(localedir, lang, 'LC_MESSAGES', '%s.mo' % domain)
        jeśli os.path.exists(mofile):
            jeśli all:
                result.append(mofile)
            inaczej:
                zwróć mofile
    zwróć result


# a mapping between absolute .mo file path and Translation object
_translations = {}


definiuj translation(domain, localedir=Nic, languages=Nic,
                class_=Nic, fallback=Fałsz):
    jeśli class_ jest Nic:
        class_ = GNUTranslations
    mofiles = find(domain, localedir, languages, all=Prawda)
    jeśli nie mofiles:
        jeśli fallback:
            zwróć NullTranslations()
        od errno importuj ENOENT
        podnieś NieZnalezionoPliku(ENOENT,
                                'Nie znaleziono pliku tłumaczenia dla domeny', domain)
    # Avoid opening, reading, and parsing the .mo file after it's been done
    # once.
    result = Nic
    dla mofile wewnątrz mofiles:
        key = (class_, os.path.abspath(mofile))
        t = _translations.get(key)
        jeśli t jest Nic:
            przy otwórz(mofile, 'rb') jako fp:
                t = _translations.setdefault(key, class_(fp))
        # Copy the translation object to allow setting fallbacks and
        # output charset. All other instance data is shared with the
        # cached object.
        # Delay copy import for speeding up gettext import when .mo files
        # are not used.
        importuj copy
        t = copy.copy(t)
        jeśli result jest Nic:
            result = t
        inaczej:
            result.add_fallback(t)
    zwróć result


definiuj install(domain, localedir=Nic, *, names=Nic):
    t = translation(domain, localedir, fallback=Prawda)
    t.install(names)


# a mapping b/w domains and locale directories
_localedirs = {}
# current global domain, `messages' used for compatibility w/ GNU gettext
_current_domain = 'messages'


definiuj textdomain(domain=Nic):
    globalnie _current_domain
    jeśli domain jest nie Nic:
        _current_domain = domain
    zwróć _current_domain


definiuj bindtextdomain(domain, localedir=Nic):
    globalnie _localedirs
    jeśli localedir jest nie Nic:
        _localedirs[domain] = localedir
    zwróć _localedirs.get(domain, _default_localedir)


definiuj dgettext(domain, message):
    spróbuj:
        t = translation(domain, _localedirs.get(domain, Nic))
    wyjąwszy BłądSystemuOperacyjnego:
        zwróć message
    zwróć t.gettext(message)


definiuj dngettext(domain, msgid1, msgid2, n):
    spróbuj:
        t = translation(domain, _localedirs.get(domain, Nic))
    wyjąwszy BłądSystemuOperacyjnego:
        n = _as_int2(n)
        jeśli n == 1:
            zwróć msgid1
        inaczej:
            zwróć msgid2
    zwróć t.ngettext(msgid1, msgid2, n)


definiuj dpgettext(domain, context, message):
    spróbuj:
        t = translation(domain, _localedirs.get(domain, Nic))
    wyjąwszy BłądSystemuOperacyjnego:
        zwróć message
    zwróć t.pgettext(context, message)


definiuj dnpgettext(domain, context, msgid1, msgid2, n):
    spróbuj:
        t = translation(domain, _localedirs.get(domain, Nic))
    wyjąwszy BłądSystemuOperacyjnego:
        n = _as_int2(n)
        jeśli n == 1:
            zwróć msgid1
        inaczej:
            zwróć msgid2
    zwróć t.npgettext(context, msgid1, msgid2, n)


definiuj gettext(message):
    zwróć dgettext(_current_domain, message)


definiuj ngettext(msgid1, msgid2, n):
    zwróć dngettext(_current_domain, msgid1, msgid2, n)


definiuj pgettext(context, message):
    zwróć dpgettext(_current_domain, context, message)


definiuj npgettext(context, msgid1, msgid2, n):
    zwróć dnpgettext(_current_domain, context, msgid1, msgid2, n)


# dcgettext() has been deemed unnecessary and is not implemented.

# James Henstridge's Catalog constructor from GNOME gettext.  Documented usage
# was:
#
#    import gettext
#    cat = gettext.Catalog(PACKAGE, localedir=LOCALEDIR)
#    _ = cat.gettext
#    print(_('Hello World'))

# The resulting catalog object currently don't support access through a
# dictionary API, which was supported (but apparently unused) in GNOME
# gettext.

Catalog = translation
