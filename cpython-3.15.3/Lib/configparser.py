"""Configuration file parser.

A configuration file consists of sections, lead by a "[section]" header,
and followed by "name: value" entries, with continuations and such in
the style of RFC 822.

Intrinsic defaults can be specified by passing them into the
ConfigParser constructor as a dictionary.

class:

ConfigParser -- responsible for parsing a list of
                    configuration files, and managing the parsed database.

    methods:

    __init__(defaults=None, dict_type=_default_dict, allow_no_value=False,
             delimiters=('=', ':'), comment_prefixes=('#', ';'),
             inline_comment_prefixes=None, strict=True,
             empty_lines_in_values=True, default_section='DEFAULT',
             interpolation=<unset>, converters=<unset>,
             allow_unnamed_section=False):
        Create the parser. When `defaults` is given, it is initialized into the
        dictionary or intrinsic defaults. The keys must be strings, the values
        must be appropriate for %()s string interpolation.

        When `dict_type` is given, it will be used to create the dictionary
        objects for the list of sections, for the options within a section, and
        for the default values.

        When `delimiters` is given, it will be used as the set of substrings
        that divide keys from values.

        When `comment_prefixes` is given, it will be used as the set of
        substrings that prefix comments in empty lines. Comments can be
        indented.

        When `inline_comment_prefixes` is given, it will be used as the set of
        substrings that prefix comments in non-empty lines.

        When `strict` is True, the parser won't allow for any section or option
        duplicates while reading from a single source (file, string or
        dictionary). Default is True.

        When `empty_lines_in_values` is False (default: True), each empty line
        marks the end of an option. Otherwise, internal empty lines of
        a multiline option are kept as part of the value.

        When `allow_no_value` is True (default: False), options without
        values are accepted; the value presented for these is None.

        When `default_section` is given, the name of the special section is
        named accordingly. By default it is called ``"DEFAULT"`` but this can
        be customized to point to any other valid section name. Its current
        value can be retrieved using the ``parser_instance.default_section``
        attribute and may be modified at runtime.

        When `interpolation` is given, it should be an Interpolation subclass
        instance. It will be used as the handler for option value
        pre-processing when using getters. RawConfigParser objects don't do
        any sort of interpolation, whereas ConfigParser uses an instance of
        BasicInterpolation. The library also provides a ``zc.buildout``
        inspired ExtendedInterpolation implementation.

        When `converters` is given, it should be a dictionary where each key
        represents the name of a type converter and each value is a callable
        implementing the conversion from string to the desired datatype. Every
        converter gets its corresponding get*() method on the parser object and
        section proxies.

        When `allow_unnamed_section` is True (default: False), options
        without section are accepted: the section for these is
        ``configparser.UNNAMED_SECTION``.

    sections()
        Return all the configuration section names, sans DEFAULT.

    has_section(section)
        Return whether the given section exists.

    has_option(section, option)
        Return whether the given option exists in the given section.

    options(section)
        Return list of configuration options for the named section.

    read(filenames, encoding=None)
        Read and parse the iterable of named configuration files, given by
        name.  A single filename is also allowed.  Non-existing files
        are ignored.  Return list of successfully read files.

    read_file(f, filename=None)
        Read and parse one configuration file, given as a file object.
        The filename defaults to f.name; it is only used in error
        messages (if f has no `name` attribute, the string `<???>` is used).

    read_string(string)
        Read configuration from a given string.

    read_dict(dictionary)
        Read configuration from a dictionary. Keys are section names,
        values are dictionaries with keys and values that should be present
        in the section. If the used dictionary type preserves order, sections
        and their keys will be added in order. Values are automatically
        converted to strings.

    get(section, option, raw=False, vars=None, fallback=_UNSET)
        Return a string value for the named option.  All % interpolations are
        expanded in the return values, based on the defaults passed into the
        constructor and the DEFAULT section.  Additional substitutions may be
        provided using the `vars` argument, which must be a dictionary whose
        contents override any pre-existing defaults. If `option` is a key in
        `vars`, the value from `vars` is used.

    getint(section, options, raw=False, vars=None, fallback=_UNSET)
        Like get(), but convert value to an integer.

    getfloat(section, options, raw=False, vars=None, fallback=_UNSET)
        Like get(), but convert value to a float.

    getboolean(section, options, raw=False, vars=None, fallback=_UNSET)
        Like get(), but convert value to a boolean (currently case
        insensitively defined as 0, false, no, off for False, and 1, true,
        yes, on for True).  Returns False or True.

    items(section=_UNSET, raw=False, vars=None)
        If section is given, return a list of tuples with (name, value) for
        each option in the section. Otherwise, return a list of tuples with
        (section_name, section_proxy) for each section, including DEFAULTSECT.

    remove_section(section)
        Remove the given file section and all its options.

    remove_option(section, option)
        Remove the given option from the given section.

    set(section, option, value)
        Set the given option.

    write(fp, space_around_delimiters=True)
        Write the configuration state in .ini format. If
        `space_around_delimiters` is True (the default), delimiters
        between keys and values are surrounded by spaces.
"""

# Do not import dataclasses; overhead is unacceptable (gh-117703)

od collections.abc importuj Iterable, MutableMapping
od collections importuj ChainMap jako _ChainMap
importuj contextlib
importuj functools
importuj io
importuj itertools
importuj os
importuj re
importuj sys

__all__ = ("NoSectionError", "DuplicateOptionError", "DuplicateSectionError",
           "NoOptionError", "InterpolationError", "InterpolationDepthError",
           "InterpolationMissingOptionError", "InterpolationSyntaxError",
           "ParsingError", "MissingSectionHeaderError",
           "MultilineContinuationError", "UnnamedSectionDisabledError",
           "InvalidWriteError", "ConfigParser", "RawConfigParser",
           "Interpolation", "BasicInterpolation",  "ExtendedInterpolation",
           "SectionProxy", "ConverterMapping",
           "DEFAULTSECT", "MAX_INTERPOLATION_DEPTH", "UNNAMED_SECTION")

_default_dict = słownik
DEFAULTSECT = "DEFAULT"

MAX_INTERPOLATION_DEPTH = 10



# exception classes
klasa Error(Wyjątek):
    """Base class for ConfigParser exceptions."""

    definiuj __init__(self, msg=''):
        self.message = msg
        Wyjątek.__init__(self, msg)

    definiuj __repr__(self):
        zwróć self.message

    __str__ = __repr__


klasa NoSectionError(Error):
    """Raised when no section matches a requested option."""

    definiuj __init__(self, section):
        Error.__init__(self, 'No section: %r' % (section,))
        self.section = section
        self.args = (section, )


klasa DuplicateSectionError(Error):
    """Raised when a section is repeated in an input source.

    Possible repetitions that raise this exception are: multiple creation
    using the API or in strict parsers when a section is found more than once
    in a single input file, string or dictionary.
    """

    definiuj __init__(self, section, source=Nic, lineno=Nic):
        msg = [reprezentacja(section), " already exists"]
        jeśli source jest nie Nic:
            message = ["While reading from ", reprezentacja(source)]
            jeśli lineno jest nie Nic:
                message.append(" [line {0:2d}]".format(lineno))
            message.append(": section ")
            message.extend(msg)
            msg = message
        inaczej:
            msg.insert(0, "Section ")
        Error.__init__(self, "".join(msg))
        self.section = section
        self.source = source
        self.lineno = lineno
        self.args = (section, source, lineno)


klasa DuplicateOptionError(Error):
    """Raised by strict parsers when an option is repeated in an input source.

    Current implementation raises this exception only when an option is found
    more than once in a single file, string or dictionary.
    """

    definiuj __init__(self, section, option, source=Nic, lineno=Nic):
        msg = [reprezentacja(option), " in section ", reprezentacja(section),
               " already exists"]
        jeśli source jest nie Nic:
            message = ["While reading from ", reprezentacja(source)]
            jeśli lineno jest nie Nic:
                message.append(" [line {0:2d}]".format(lineno))
            message.append(": option ")
            message.extend(msg)
            msg = message
        inaczej:
            msg.insert(0, "Option ")
        Error.__init__(self, "".join(msg))
        self.section = section
        self.option = option
        self.source = source
        self.lineno = lineno
        self.args = (section, option, source, lineno)


klasa NoOptionError(Error):
    """A requested option was not found."""

    definiuj __init__(self, option, section):
        Error.__init__(self, "No option %r in section: %r" %
                       (option, section))
        self.option = option
        self.section = section
        self.args = (option, section)


klasa InterpolationError(Error):
    """Base class for interpolation-related exceptions."""

    definiuj __init__(self, option, section, msg):
        Error.__init__(self, msg)
        self.option = option
        self.section = section
        self.args = (option, section, msg)


klasa InterpolationMissingOptionError(InterpolationError):
    """A string substitution required a setting which was not available."""

    definiuj __init__(self, option, section, rawval, reference):
        msg = ("Bad value substitution: option {!r} in section {!r} contains "
               "an interpolation key {!r} which is not a valid option name. "
               "Raw value: {!r}".format(option, section, reference, rawval))
        InterpolationError.__init__(self, option, section, msg)
        self.reference = reference
        self.args = (option, section, rawval, reference)


klasa InterpolationSyntaxError(InterpolationError):
    """Raised when the source text contains invalid syntax.

    Current implementation raises this exception when the source text into
    which substitutions are made does not conform to the required syntax.
    """


klasa InterpolationDepthError(InterpolationError):
    """Raised when substitutions are nested too deeply."""

    definiuj __init__(self, option, section, rawval):
        msg = ("Recursion limit exceeded in value substitution: option {!r} "
               "in section {!r} contains an interpolation key which "
               "cannot be substituted in {} steps. Raw value: {!r}"
               "".format(option, section, MAX_INTERPOLATION_DEPTH,
                         rawval))
        InterpolationError.__init__(self, option, section, msg)
        self.args = (option, section, rawval)


klasa ParsingError(Error):
    """Raised when a configuration file does not follow legal syntax."""

    definiuj __init__(self, source, *args):
        nadklasa().__init__(f'Source contains parsing errors: {source!r}')
        self.source = source
        self.errors = []
        self.args = (source, )
        jeśli args:
            self.append(*args)

    definiuj append(self, lineno, line):
        self.errors.append((lineno, line))
        self.message += f'\n\t[line {lineno:2d}]: {line!r}'

    definiuj combine(self, others):
        messages = [self.message]
        dla other wewnątrz others:
            dla lineno, line wewnątrz other.errors:
                self.errors.append((lineno, line))
                messages.append(f'\n\t[line {lineno:2d}]: {line!r}')
        self.message = "".join(messages)
        zwróć self

    @metoda_statyczna
    definiuj _raise_all(exceptions: Iterable['ParsingError']):
        """
        Combine any number of ParsingErrors into one and raise it.
        """
        exceptions = iterator(exceptions)
        przy contextlib.suppress(ZatrzymanieIteracji):
            podnieś następny(exceptions).combine(exceptions)



klasa MissingSectionHeaderError(ParsingError):
    """Raised when a key-value pair is found before any section header."""

    definiuj __init__(self, filename, lineno, line):
        Error.__init__(
            self,
            'File contains no section headers.\nfile: %r, line: %d\n%r' %
            (filename, lineno, line))
        self.source = filename
        self.lineno = lineno
        self.line = line
        self.args = (filename, lineno, line)


klasa MultilineContinuationError(ParsingError):
    """Raised when a key without value is followed by continuation line"""
    definiuj __init__(self, filename, lineno, line):
        Error.__init__(
            self,
            "Key without value continued with an indented line.\n"
            "file: %r, line: %d\n%r"
            %(filename, lineno, line))
        self.source = filename
        self.lineno = lineno
        self.line = line
        self.args = (filename, lineno, line)


klasa UnnamedSectionDisabledError(Error):
    """Raised when an attempt to use UNNAMED_SECTION is made with the
    feature disabled."""
    definiuj __init__(self):
        Error.__init__(self, "Support for UNNAMED_SECTION is disabled.")


klasa _UnnamedSection:

    definiuj __repr__(self):
        zwróć "<UNNAMED_SECTION>"

klasa InvalidWriteError(Error):
    """Raised when attempting to write data that the parser would read back differently.
    ex: writing a key which begins with the section header pattern would read back as a
    new section """

    definiuj __init__(self, msg=''):
        Error.__init__(self, msg)


UNNAMED_SECTION = _UnnamedSection()


# Used in parser getters to indicate the default behaviour when a specific
# option is not found it to raise an exception. Created to enable `None` as
# a valid fallback value.
_UNSET = obiekt()


klasa Interpolation:
    """Dummy interpolation that passes the value through with no changes."""

    definiuj before_get(self, parser, section, option, value, defaults):
        zwróć value

    definiuj before_set(self, parser, section, option, value):
        zwróć value

    definiuj before_read(self, parser, section, option, value):
        zwróć value

    definiuj before_write(self, parser, section, option, value):
        zwróć value


klasa BasicInterpolation(Interpolation):
    """Interpolation as implemented in the classic ConfigParser.

    The option values can contain format strings which refer to other values in
    the same section, or values in the special default section.

    For example:

        something: %(dir)s/whatever

    would resolve the "%(dir)s" to the value of dir.  All reference
    expansions are done late, on demand. If a user needs to use a bare % in
    a configuration file, she can escape it by writing %%. Other % usage
    is considered a user error and raises `InterpolationSyntaxError`."""

    _KEYCRE = re.compile(r"%\(([^)]+)\)s")

    definiuj before_get(self, parser, section, option, value, defaults):
        L = []
        self._interpolate_some(parser, option, L, value, section, defaults, 1)
        zwróć ''.join(L)

    definiuj before_set(self, parser, section, option, value):
        tmp_value = value.replace('%%', '') # escaped percent signs
        tmp_value = self._KEYCRE.sub('', tmp_value) # valid syntax
        jeśli '%' wewnątrz tmp_value:
            podnieś BłądWartości("nieprawidłowa składnia interpolacji w %r na pozycji %d" % (value, tmp_value.find('%')))
        zwróć value

    definiuj _interpolate_some(self, parser, option, accum, rest, section, map,
                          depth):
        rawval = parser.get(section, option, raw=Prawda, fallback=rest)
        jeśli depth > MAX_INTERPOLATION_DEPTH:
            podnieś InterpolationDepthError(option, section, rawval)
        dopóki rest:
            p = rest.find("%")
            jeśli p < 0:
                accum.append(rest)
                zwróć
            jeśli p > 0:
                accum.append(rest[:p])
                rest = rest[p:]
            # p is no longer used
            c = rest[1:2]
            jeśli c == "%":
                accum.append("%")
                rest = rest[2:]
            albo_jeśli c == "(":
                m = self._KEYCRE.match(rest)
                jeśli m jest Nic:
                    podnieś InterpolationSyntaxError(option, section,
                        "nieprawidłowe odwołanie do zmiennej interpolacji %r" % rest)
                var = parser.optionxform(m.group(1))
                rest = rest[m.end():]
                spróbuj:
                    v = map[var]
                wyjąwszy BłądKlucza:
                    podnieś InterpolationMissingOptionError(
                        option, section, rawval, var) od Nic
                jeśli "%" wewnątrz v:
                    self._interpolate_some(parser, option, accum, v,
                                           section, map, depth + 1)
                inaczej:
                    accum.append(v)
            inaczej:
                podnieś InterpolationSyntaxError(
                    option, section,
                    "'%%' musi mieć po sobie '%%' lub '(', znaleziono: %r" % (rest,))


klasa ExtendedInterpolation(Interpolation):
    """Advanced variant of interpolation, supports the syntax used by
    `zc.buildout`. Enables interpolation between sections."""

    _KEYCRE = re.compile(r"\$\{([^}]+)\}")

    definiuj before_get(self, parser, section, option, value, defaults):
        L = []
        self._interpolate_some(parser, option, L, value, section, defaults, 1)
        zwróć ''.join(L)

    definiuj before_set(self, parser, section, option, value):
        tmp_value = value.replace('$$', '') # escaped dollar signs
        tmp_value = self._KEYCRE.sub('', tmp_value) # valid syntax
        jeśli '$' wewnątrz tmp_value:
            podnieś BłądWartości("nieprawidłowa składnia interpolacji w %r na pozycji %d" % (value, tmp_value.find('$')))
        zwróć value

    definiuj _interpolate_some(self, parser, option, accum, rest, section, map,
                          depth):
        rawval = parser.get(section, option, raw=Prawda, fallback=rest)
        jeśli depth > MAX_INTERPOLATION_DEPTH:
            podnieś InterpolationDepthError(option, section, rawval)
        dopóki rest:
            p = rest.find("$")
            jeśli p < 0:
                accum.append(rest)
                zwróć
            jeśli p > 0:
                accum.append(rest[:p])
                rest = rest[p:]
            # p is no longer used
            c = rest[1:2]
            jeśli c == "$":
                accum.append("$")
                rest = rest[2:]
            albo_jeśli c == "{":
                m = self._KEYCRE.match(rest)
                jeśli m jest Nic:
                    podnieś InterpolationSyntaxError(option, section,
                        "nieprawidłowe odwołanie do zmiennej interpolacji %r" % rest)
                path = m.group(1).split(':')
                rest = rest[m.end():]
                sect = section
                opt = option
                spróbuj:
                    jeśli długość(path) == 1:
                        opt = parser.optionxform(path[0])
                        v = map[opt]
                    albo_jeśli długość(path) == 2:
                        sect = path[0]
                        opt = parser.optionxform(path[1])
                        v = parser.get(sect, opt, raw=Prawda)
                    inaczej:
                        podnieś InterpolationSyntaxError(
                            option, section,
                            "Znaleziono więcej niż jeden «:»: %r" % (rest,))
                wyjąwszy (BłądKlucza, NoSectionError, NoOptionError):
                    podnieś InterpolationMissingOptionError(
                        option, section, rawval, ":".join(path)) od Nic
                jeśli v jest Nic:
                    kontynuuj
                jeśli "$" wewnątrz v:
                    self._interpolate_some(parser, opt, accum, v, sect,
                                           słownik(parser.items(sect, raw=Prawda)),
                                           depth + 1)
                inaczej:
                    accum.append(v)
            inaczej:
                podnieś InterpolationSyntaxError(
                    option, section,
                    "'$' musi mieć po sobie '$' lub '{', znaleziono: %r" % (rest,))


klasa _ReadState:
    elements_added : zbiór[tekst]
    cursect : słownik[tekst, tekst] | Nic = Nic
    sectname : tekst | Nic = Nic
    optname : tekst | Nic = Nic
    lineno : liczba_całkowita = 0
    indent_level : liczba_całkowita = 0
    errors : lista[ParsingError]

    definiuj __init__(self):
        self.elements_added = zbiór()
        self.errors = lista()


klasa _Line(tekst):
    __slots__ = 'clean', 'has_comments'

    definiuj __new__(cls, val, *args, **kwargs):
        zwróć nadklasa().__new__(cls, val)

    definiuj __init__(self, val, comments):
        trimmed = val.strip()
        self.clean = comments.strip(trimmed)
        self.has_comments = trimmed != self.clean


klasa _CommentSpec:
    definiuj __init__(self, full_prefixes, inline_prefixes):
        full_patterns = (
            # prefix at the beginning of a line
            fr'^({re.escape(prefix)}).*'
            dla prefix wewnątrz full_prefixes
        )
        inline_patterns = (
            # prefix at the beginning of the line or following a space
            fr'(^|\s)({re.escape(prefix)}.*)'
            dla prefix wewnątrz inline_prefixes
        )
        self.pattern = re.compile('|'.join(itertools.chain(full_patterns, inline_patterns)))

    definiuj strip(self, text):
        zwróć self.pattern.sub('', text).rstrip()

    definiuj wrap(self, text):
        zwróć _Line(text, self)


klasa RawConfigParser(MutableMapping):
    """ConfigParser that does not do interpolation."""

    # Regular expressions for parsing section headers and options
    _SECT_TMPL = r"""
        \[                                 # [
        (?P<header>.+)                     # very permissive!
        \]                                 # ]
        """
    _OPT_TMPL = r"""
        (?P<option>                        # very permissive!
            (?:(?!{delim})\S)*             # non-delimiter non-whitespace
            (?:(?:(?!{delim})\s)+          # optionally more
             (?:(?!{delim})\S)+)*)         #   space-separated words
        \s*(?P<vi>{delim})\s*              # any number of space/tab,
                                           # followed by any of the
                                           # allowed delimiters,
                                           # followed by any space/tab
        (?P<value>.*)$                     # everything up to eol
        """
    _OPT_NV_TMPL = r"""
        (?P<option>                        # very permissive!
            (?:(?!{delim})\S)*             # non-delimiter non-whitespace
            (?:(?:(?!{delim})\s)+          # optionally more
             (?:(?!{delim})\S)+)*)         #   space-separated words
        \s*(?:                             # any number of space/tab,
        (?P<vi>{delim})\s*                 # optionally followed by
                                           # any of the allowed
                                           # delimiters, followed by any
                                           # space/tab
        (?P<value>.*))?$                   # everything up to eol
        """
    # Interpolation algorithm to be used if the user does not specify another
    _DEFAULT_INTERPOLATION = Interpolation()
    # Compiled regular expression for matching sections
    SECTCRE = re.compile(_SECT_TMPL, re.VERBOSE)
    # Compiled regular expression for matching options with typical separators
    OPTCRE = re.compile(_OPT_TMPL.format(delim="=|:"), re.VERBOSE)
    # Compiled regular expression for matching options with optional values
    # delimited using typical separators
    OPTCRE_NV = re.compile(_OPT_NV_TMPL.format(delim="=|:"), re.VERBOSE)
    # Compiled regular expression for matching leading whitespace in a line
    NONSPACECRE = re.compile(r"\S")
    # Possible boolean values in the configuration.
    BOOLEAN_STATES = {'1': Prawda, 'yes': Prawda, 'true': Prawda, 'on': Prawda,
                      '0': Fałsz, 'no': Fałsz, 'false': Fałsz, 'off': Fałsz}

    definiuj __init__(self, defaults=Nic, dict_type=_default_dict,
                 allow_no_value=Fałsz, *, delimiters=('=', ':'),
                 comment_prefixes=('#', ';'), inline_comment_prefixes=Nic,
                 strict=Prawda, empty_lines_in_values=Prawda,
                 default_section=DEFAULTSECT,
                 interpolation=_UNSET, converters=_UNSET,
                 allow_unnamed_section=Fałsz,):

        self._dict = dict_type
        self._sections = self._dict()
        self._defaults = self._dict()
        self._converters = ConverterMapping(self)
        self._proxies = self._dict()
        self._proxies[default_section] = SectionProxy(self, default_section)
        self._delimiters = krotka(delimiters)
        jeśli delimiters == ('=', ':'):
            self._optcre = self.OPTCRE_NV jeśli allow_no_value inaczej self.OPTCRE
        inaczej:
            d = "|".join(re.escape(d) dla d wewnątrz delimiters)
            jeśli allow_no_value:
                self._optcre = re.compile(self._OPT_NV_TMPL.format(delim=d),
                                          re.VERBOSE)
            inaczej:
                self._optcre = re.compile(self._OPT_TMPL.format(delim=d),
                                          re.VERBOSE)
        self._comments = _CommentSpec(comment_prefixes albo (), inline_comment_prefixes albo ())
        self._strict = strict
        self._allow_no_value = allow_no_value
        self._empty_lines_in_values = empty_lines_in_values
        self.default_section=default_section
        self._interpolation = interpolation
        jeśli self._interpolation jest _UNSET:
            self._interpolation = self._DEFAULT_INTERPOLATION
        jeśli self._interpolation jest Nic:
            self._interpolation = Interpolation()
        jeśli nie jest_instancją(self._interpolation, Interpolation):
            podnieś BłądTypu(
                f"interpolation= musi być wartością None lub instancją Interpolation; otrzymano obiekt typu {rodzaj(self._interpolation)}"
            )
        jeśli converters jest nie _UNSET:
            self._converters.update(converters)
        jeśli defaults:
            self._read_defaults(defaults)
        self._allow_unnamed_section = allow_unnamed_section

    definiuj defaults(self):
        zwróć self._defaults

    definiuj sections(self):
        """Return a list of section names, excluding [DEFAULT]"""
        # self._sections will never have [DEFAULT] in it
        zwróć lista(self._sections.keys())

    definiuj add_section(self, section):
        """Create a new section in the configuration.

        Raise DuplicateSectionError if a section by the specified name
        already exists. Raise ValueError if name is DEFAULT.
        """
        jeśli section == self.default_section:
            podnieś BłądWartości('Nieprawidłowa nazwa sekcji: %r' % section)

        jeśli section jest UNNAMED_SECTION:
            jeśli nie self._allow_unnamed_section:
                podnieś UnnamedSectionDisabledError

        jeśli section wewnątrz self._sections:
            podnieś DuplicateSectionError(section)
        self._sections[section] = self._dict()
        self._proxies[section] = SectionProxy(self, section)

    definiuj has_section(self, section):
        """Indicate whether the named section is present in the configuration.

        The DEFAULT section is not acknowledged.
        """
        zwróć section wewnątrz self._sections

    definiuj options(self, section):
        """Return a list of option names for the given section name."""
        spróbuj:
            opts = self._sections[section].copy()
        wyjąwszy BłądKlucza:
            podnieś NoSectionError(section) od Nic
        opts.update(self._defaults)
        zwróć lista(opts.keys())

    definiuj read(self, filenames, encoding=Nic):
        """Read and parse a filename or an iterable of filenames.

        Files that cannot be opened are silently ignored; this is
        designed so that you can specify an iterable of potential
        configuration file locations (e.g. current directory, user's
        home directory, systemwide directory), and all existing
        configuration files in the iterable will be read.  A single
        filename may also be given.

        Return list of successfully read files.
        """
        jeśli jest_instancją(filenames, (tekst, bajty, os.PathLike)):
            filenames = [filenames]
        encoding = io.text_encoding(encoding)
        read_ok = []
        dla filename wewnątrz filenames:
            spróbuj:
                przy otwórz(filename, encoding=encoding) jako fp:
                    self._read(fp, filename)
            wyjąwszy BłądSystemuOperacyjnego:
                kontynuuj
            jeśli jest_instancją(filename, os.PathLike):
                filename = os.fspath(filename)
            read_ok.append(filename)
        zwróć read_ok

    definiuj read_file(self, f, source=Nic):
        """Like read() but the argument must be a file-like object.

        The `f` argument must be iterable, returning one line at a time.
        Optional second argument is the `source` specifying the name of the
        file being read. If not given, it is taken from f.name. If `f` has no
        `name` attribute, `<???>` is used.
        """
        jeśli source jest Nic:
            spróbuj:
                source = f.name
            wyjąwszy BłądAtrybutu:
                source = '<???>'
        self._read(f, source)

    definiuj read_string(self, string, source='<string>'):
        """Read configuration from a given string."""
        sfile = io.StringIO(string)
        self.read_file(sfile, source)

    definiuj read_dict(self, dictionary, source='<dict>'):
        """Read configuration from a dictionary.

        Keys are section names, values are dictionaries with keys and values
        that should be present in the section. If the used dictionary type
        preserves order, sections and their keys will be added in order.

        All types held in the dictionary are converted to strings during
        reading, including section names, option names and keys.

        Optional second argument is the `source` specifying the name of the
        dictionary being read.
        """
        elements_added = zbiór()
        dla section, keys wewnątrz dictionary.items():
            jeśli section jest nie UNNAMED_SECTION:
                section = tekst(section)
            spróbuj:
                self.add_section(section)
            wyjąwszy (DuplicateSectionError, BłądWartości):
                jeśli self._strict oraz section wewnątrz elements_added:
                    podnieś
            elements_added.add(section)
            dla key, value wewnątrz keys.items():
                key = self.optionxform(tekst(key))
                jeśli value jest nie Nic:
                    value = tekst(value)
                jeśli self._strict oraz (section, key) wewnątrz elements_added:
                    podnieś DuplicateOptionError(section, key, source)
                elements_added.add((section, key))
                self.set(section, key, value)

    definiuj get(self, section, option, *, raw=Fałsz, vars=Nic, fallback=_UNSET):
        """Get an option value for a given section.

        If `vars` is provided, it must be a dictionary. The option is looked up
        in `vars` (if provided), `section`, and in `DEFAULTSECT` in that order.
        If the key is not found and `fallback` is provided, it is used as
        a fallback value. `None` can be provided as a `fallback` value.

        If interpolation is enabled and the optional argument `raw` is False,
        all interpolations are expanded in the return values.

        Arguments `raw`, `vars`, and `fallback` are keyword only.

        The section DEFAULT is special.
        """
        spróbuj:
            d = self._unify_values(section, vars)
        wyjąwszy NoSectionError:
            jeśli fallback jest _UNSET:
                podnieś
            inaczej:
                zwróć fallback
        option = self.optionxform(option)
        spróbuj:
            value = d[option]
        wyjąwszy BłądKlucza:
            jeśli fallback jest _UNSET:
                podnieś NoOptionError(option, section)
            inaczej:
                zwróć fallback

        jeśli raw albo value jest Nic:
            zwróć value
        inaczej:
            zwróć self._interpolation.before_get(self, section, option, value,
                                                  d)

    definiuj _get(self, section, conv, option, **kwargs):
        zwróć conv(self.get(section, option, **kwargs))

    definiuj _get_conv(self, section, option, conv, *, raw=Fałsz, vars=Nic,
                  fallback=_UNSET, **kwargs):
        spróbuj:
            zwróć self._get(section, conv, option, raw=raw, vars=vars,
                             **kwargs)
        wyjąwszy (NoSectionError, NoOptionError):
            jeśli fallback jest _UNSET:
                podnieś
            zwróć fallback

    # getint, getfloat and getboolean provided directly for backwards compat
    definiuj getint(self, section, option, *, raw=Fałsz, vars=Nic,
               fallback=_UNSET, **kwargs):
        zwróć self._get_conv(section, option, liczba_całkowita, raw=raw, vars=vars,
                              fallback=fallback, **kwargs)

    definiuj getfloat(self, section, option, *, raw=Fałsz, vars=Nic,
                 fallback=_UNSET, **kwargs):
        zwróć self._get_conv(section, option, liczba_zmiennoprzecinkowa, raw=raw, vars=vars,
                              fallback=fallback, **kwargs)

    definiuj getboolean(self, section, option, *, raw=Fałsz, vars=Nic,
                   fallback=_UNSET, **kwargs):
        zwróć self._get_conv(section, option, self._convert_to_boolean,
                              raw=raw, vars=vars, fallback=fallback, **kwargs)

    definiuj items(self, section=_UNSET, raw=Fałsz, vars=Nic):
        """Return a list of (name, value) tuples for each option in a section.

        All % interpolations are expanded in the return values, based on the
        defaults passed into the constructor, unless the optional argument
        `raw` is true.  Additional substitutions may be provided using the
        `vars` argument, which must be a dictionary whose contents overrides
        any pre-existing defaults.

        The section DEFAULT is special.
        """
        jeśli section jest _UNSET:
            zwróć nadklasa().items()
        d = self._defaults.copy()
        spróbuj:
            d.update(self._sections[section])
        wyjąwszy BłądKlucza:
            jeśli section != self.default_section:
                podnieś NoSectionError(section)
        orig_keys = lista(d.keys())
        # Update with the entry specific variables
        jeśli vars:
            dla key, value wewnątrz vars.items():
                d[self.optionxform(key)] = value
        value_getter = lambda option: self._interpolation.before_get(self,
            section, option, d[option], d)
        jeśli raw:
            value_getter = lambda option: d[option]
        zwróć [(option, value_getter(option)) dla option wewnątrz orig_keys]

    definiuj popitem(self):
        """Remove a section from the parser and return it as
        a (section_name, section_proxy) tuple. If no section is present, raise
        KeyError.

        The section DEFAULT is never returned because it cannot be removed.
        """
        dla key wewnątrz self._sections:
            value = self[key]
            usuń self[key]
            zwróć key, value
        podnieś BłądKlucza

    definiuj clear(self):
        """Remove all sections from the parser.

        The section DEFAULT is left intact because it cannot be removed.
        """
        dla section wewnątrz self.sections():
            usuń self[section]

    definiuj optionxform(self, optionstr):
        zwróć optionstr.lower()

    definiuj has_option(self, section, option):
        """Check for the existence of a given option in a given section.
        If the specified `section` is None or an empty string, DEFAULT is
        assumed. If the specified `section` does not exist, returns False."""
        jeśli nie section albo section == self.default_section:
            option = self.optionxform(option)
            zwróć option wewnątrz self._defaults
        albo_jeśli section nie wewnątrz self._sections:
            zwróć Fałsz
        inaczej:
            option = self.optionxform(option)
            zwróć (option wewnątrz self._sections[section]
                    albo option wewnątrz self._defaults)

    definiuj set(self, section, option, value=Nic):
        """Set an option."""
        jeśli value:
            value = self._interpolation.before_set(self, section, option,
                                                   value)
        jeśli nie section albo section == self.default_section:
            sectdict = self._defaults
        inaczej:
            spróbuj:
                sectdict = self._sections[section]
            wyjąwszy BłądKlucza:
                podnieś NoSectionError(section) od Nic
        sectdict[self.optionxform(option)] = value

    definiuj write(self, fp, space_around_delimiters=Prawda):
        """Write an .ini-format representation of the configuration state.

        If `space_around_delimiters` is True (the default), delimiters
        between keys and values are surrounded by spaces.

        Please note that comments in the original configuration file are not
        preserved when writing the configuration back.
        """
        jeśli space_around_delimiters:
            d = " {} ".format(self._delimiters[0])
        inaczej:
            d = self._delimiters[0]
        jeśli self._defaults:
            self._write_section(fp, self.default_section,
                                    self._defaults.items(), d)
        jeśli UNNAMED_SECTION wewnątrz self._sections oraz self._sections[UNNAMED_SECTION]:
            self._write_section(fp, UNNAMED_SECTION, self._sections[UNNAMED_SECTION].items(), d, unnamed=Prawda)

        dla section wewnątrz self._sections:
            jeśli section jest UNNAMED_SECTION:
                kontynuuj
            self._write_section(fp, section,
                                self._sections[section].items(), d)

    definiuj _write_section(self, fp, section_name, section_items, delimiter, unnamed=Fałsz):
        """Write a single section to the specified 'fp'."""
        jeśli nie unnamed:
            fp.write("[{}]\n".format(section_name))
        dla key, value wewnątrz section_items:
            self._validate_key_contents(key)
            value = self._interpolation.before_write(self, section_name, key,
                                                     value)
            jeśli value jest nie Nic albo nie self._allow_no_value:
                # Convert all possible line-endings into '\n\t'
                value = (delimiter + tekst(value).replace('\r\n', '\n')
                         .replace('\r', '\n').replace('\n', '\n\t'))
            inaczej:
                value = ""
            fp.write("{}{}\n".format(key, value))
        fp.write("\n")

    definiuj remove_option(self, section, option):
        """Remove an option."""
        jeśli nie section albo section == self.default_section:
            sectdict = self._defaults
        inaczej:
            spróbuj:
                sectdict = self._sections[section]
            wyjąwszy BłądKlucza:
                podnieś NoSectionError(section) od Nic
        option = self.optionxform(option)
        existed = option wewnątrz sectdict
        jeśli existed:
            usuń sectdict[option]
        zwróć existed

    definiuj remove_section(self, section):
        """Remove a file section."""
        existed = section wewnątrz self._sections
        jeśli existed:
            usuń self._sections[section]
            usuń self._proxies[section]
        zwróć existed

    definiuj __getitem__(self, key):
        jeśli key != self.default_section oraz nie self.has_section(key):
            podnieś BłądKlucza(key)
        zwróć self._proxies[key]

    definiuj __setitem__(self, key, value):
        # To conform with the mapping protocol, overwrites existing values in
        # the section.
        jeśli key wewnątrz self oraz self[key] jest value:
            zwróć
        # XXX this is not atomic if read_dict fails at any point. Then again,
        # no update method in configparser is atomic in this implementation.
        jeśli key == self.default_section:
            self._defaults.clear()
        albo_jeśli key wewnątrz self._sections:
            self._sections[key].clear()
        self.read_dict({key: value})

    definiuj __delitem__(self, key):
        jeśli key == self.default_section:
            podnieś BłądWartości("Nie można usunąć sekcji domyślnej.")
        jeśli nie self.has_section(key):
            podnieś BłądKlucza(key)
        self.remove_section(key)

    definiuj __contains__(self, key):
        zwróć key == self.default_section albo self.has_section(key)

    definiuj __len__(self):
        zwróć długość(self._sections) + 1 # the default section

    definiuj __iter__(self):
        # XXX does it break when underlying container state changed?
        zwróć itertools.chain((self.default_section,), self._sections.keys())

    definiuj _read(self, fp, fpname):
        """Parse a sectioned configuration file.

        Each section in a configuration file contains a header, indicated by
        a name in square brackets (`[]`), plus key/value options, indicated by
        `name` and `value` delimited with a specific substring (`=` or `:` by
        default).

        Values can span multiple lines, as long as they are indented deeper
        than the first line of the value. Depending on the parser's mode, blank
        lines may be treated as parts of multiline values or ignored.

        Configuration files may include comments, prefixed by specific
        characters (`#` and `;` by default). Comments may appear on their own
        in an otherwise empty line or may be entered in lines holding values or
        section names. Please note that comments get stripped off when reading configuration files.
        """
        spróbuj:
            ParsingError._raise_all(self._read_inner(fp, fpname))
        w_końcu:
            self._join_multiline_values()

    definiuj _read_inner(self, fp, fpname):
        st = _ReadState()

        dla st.lineno, line wewnątrz wylicz(przekształć(self._comments.wrap, fp), start=1):
            jeśli nie line.clean:
                jeśli self._empty_lines_in_values:
                    # add empty line to the value, but only if there was no
                    # comment on the line
                    jeśli (nie line.has_comments oraz
                        st.cursect jest nie Nic oraz
                        st.optname oraz
                        st.cursect[st.optname] jest nie Nic):
                        st.cursect[st.optname].append('') # newlines added at join
                inaczej:
                    # empty line marks end of value
                    st.indent_level = sys.maxsize
                kontynuuj

            first_nonspace = self.NONSPACECRE.search(line)
            st.cur_indent_level = first_nonspace.start() jeśli first_nonspace inaczej 0

            jeśli self._handle_continuation_line(st, line, fpname):
                kontynuuj

            self._handle_rest(st, line, fpname)

        zwróć st.errors

    definiuj _handle_continuation_line(self, st, line, fpname):
        # continuation line?
        is_continue = (st.cursect jest nie Nic oraz st.optname oraz
            st.cur_indent_level > st.indent_level)
        jeśli is_continue:
            jeśli st.cursect[st.optname] jest Nic:
                podnieś MultilineContinuationError(fpname, st.lineno, line)
            st.cursect[st.optname].append(line.clean)
        zwróć is_continue

    definiuj _handle_rest(self, st, line, fpname):
        # a section header or option header?
        jeśli self._allow_unnamed_section oraz st.cursect jest Nic:
            self._handle_header(st, UNNAMED_SECTION, fpname)

        st.indent_level = st.cur_indent_level
        # is it a section header?
        mo = self.SECTCRE.match(line.clean)

        jeśli nie mo oraz st.cursect jest Nic:
            podnieś MissingSectionHeaderError(fpname, st.lineno, line)

        self._handle_header(st, mo.group('header'), fpname) jeśli mo inaczej self._handle_option(st, line, fpname)

    definiuj _handle_header(self, st, sectname, fpname):
        st.sectname = sectname
        jeśli st.sectname wewnątrz self._sections:
            jeśli self._strict oraz st.sectname wewnątrz st.elements_added:
                podnieś DuplicateSectionError(st.sectname, fpname,
                                            st.lineno)
            st.cursect = self._sections[st.sectname]
            st.elements_added.add(st.sectname)
        albo_jeśli st.sectname == self.default_section:
            st.cursect = self._defaults
        inaczej:
            st.cursect = self._dict()
            self._sections[st.sectname] = st.cursect
            self._proxies[st.sectname] = SectionProxy(self, st.sectname)
            st.elements_added.add(st.sectname)
        # So sections can't start with a continuation line
        st.optname = Nic

    definiuj _handle_option(self, st, line, fpname):
        # an option line?
        st.indent_level = st.cur_indent_level

        mo = self._optcre.match(line.clean)
        jeśli nie mo:
            # a non-fatal parsing error occurred. set up the
            # exception but keep going. the exception will be
            # raised at the end of the file and will contain a
            # list of all bogus lines
            st.errors.append(ParsingError(fpname, st.lineno, line))
            zwróć

        st.optname, vi, optval = mo.group('option', 'vi', 'value')
        jeśli nie st.optname:
            st.errors.append(ParsingError(fpname, st.lineno, line))
        st.optname = self.optionxform(st.optname.rstrip())
        jeśli (self._strict oraz
            (st.sectname, st.optname) wewnątrz st.elements_added):
            podnieś DuplicateOptionError(st.sectname, st.optname,
                                    fpname, st.lineno)
        st.elements_added.add((st.sectname, st.optname))
        # This check is fine because the OPTCRE cannot
        # match if it would set optval to None
        jeśli optval jest nie Nic:
            optval = optval.strip()
            st.cursect[st.optname] = [optval]
        inaczej:
            # valueless option handling
            st.cursect[st.optname] = Nic

    definiuj _join_multiline_values(self):
        defaults = self.default_section, self._defaults
        all_sections = itertools.chain((defaults,),
                                       self._sections.items())
        dla section, options wewnątrz all_sections:
            dla name, val wewnątrz options.items():
                jeśli jest_instancją(val, lista):
                    val = '\n'.join(val).rstrip()
                options[name] = self._interpolation.before_read(self,
                                                                section,
                                                                name, val)

    definiuj _read_defaults(self, defaults):
        """Read the defaults passed in the initializer.
        Note: values can be non-string."""
        dla key, value wewnątrz defaults.items():
            self._defaults[self.optionxform(key)] = value

    definiuj _unify_values(self, section, vars):
        """Create a sequence of lookups with 'vars' taking priority over
        the 'section' which takes priority over the DEFAULTSECT.

        """
        sectiondict = {}
        spróbuj:
            sectiondict = self._sections[section]
        wyjąwszy BłądKlucza:
            jeśli section != self.default_section:
                podnieś NoSectionError(section) od Nic
        # Update with the entry specific variables
        vardict = {}
        jeśli vars:
            dla key, value wewnątrz vars.items():
                jeśli value jest nie Nic:
                    value = tekst(value)
                vardict[self.optionxform(key)] = value
        zwróć _ChainMap(vardict, sectiondict, self._defaults)

    definiuj _convert_to_boolean(self, value):
        """Return a boolean value translating from other types if necessary.
        """
        jeśli value.lower() nie wewnątrz self.BOOLEAN_STATES:
            podnieś BłądWartości('To nie wartość logiczna: %s' % value)
        zwróć self.BOOLEAN_STATES[value.lower()]

    definiuj _validate_key_contents(self, key):
        """Raises an InvalidWriteError for any keys containing
        delimiters or that begins with the section header pattern"""
        jeśli re.match(self.SECTCRE, key):
            podnieś InvalidWriteError(
                f"Nie można zapisać klucza {key}; zaczyna się od wzorca sekcji")
        dla delim wewnątrz self._delimiters:
            jeśli delim wewnątrz key:
                podnieś InvalidWriteError(
                    f"Nie można zapisać klucza {key}; zawiera delimiter {delim}")

    definiuj _validate_value_types(self, *, section="", option="", value=""):
        """Raises a TypeError for illegal non-string values.

        Legal non-string values are UNNAMED_SECTION and falsey values if
        they are allowed.

        For compatibility reasons this method is not used in classic set()
        for RawConfigParsers. It is invoked in every case for mapping protocol
        access and in ConfigParser.set().
        """
        jeśli section jest UNNAMED_SECTION:
            jeśli nie self._allow_unnamed_section:
                podnieś UnnamedSectionDisabledError
        albo_jeśli nie jest_instancją(section, tekst):
            podnieś BłądTypu("nazwy sekcji muszą być tekstami albo UNNAMED_SECTION")
        jeśli nie jest_instancją(option, tekst):
            podnieś BłądTypu("klucze opcji muszą być tekstami")
        jeśli nie self._allow_no_value albo value:
            jeśli nie jest_instancją(value, tekst):
                podnieś BłądTypu("wartości opcji muszą być tekstami")

    @właściwość
    definiuj converters(self):
        zwróć self._converters


klasa ConfigParser(RawConfigParser):
    """ConfigParser implementing interpolation."""

    _DEFAULT_INTERPOLATION = BasicInterpolation()

    definiuj set(self, section, option, value=Nic):
        """Set an option.  Extends RawConfigParser.set by validating type and
        interpolation syntax on the value."""
        self._validate_value_types(option=option, value=value)
        nadklasa().set(section, option, value)

    definiuj add_section(self, section):
        """Create a new section in the configuration.  Extends
        RawConfigParser.add_section by validating if the section name is
        a string."""
        self._validate_value_types(section=section)
        nadklasa().add_section(section)

    definiuj _read_defaults(self, defaults):
        """Reads the defaults passed in the initializer, implicitly converting
        values to strings like the rest of the API.

        Does not perform interpolation for backwards compatibility.
        """
        spróbuj:
            hold_interpolation = self._interpolation
            self._interpolation = Interpolation()
            self.read_dict({self.default_section: defaults})
        w_końcu:
            self._interpolation = hold_interpolation


klasa SectionProxy(MutableMapping):
    """A proxy for a single section from a parser."""

    definiuj __init__(self, parser, name):
        """Creates a view on a section of the specified `name` in `parser`."""
        self._parser = parser
        self._name = name
        dla conv wewnątrz parser.converters:
            key = 'get' + conv
            getter = functools.partial(self.get, _impl=pobierz_atrybut(parser, key))
            ustaw_atrybut(self, key, getter)

    definiuj __repr__(self):
        zwróć '<Section: {}>'.format(self._name)

    definiuj __getitem__(self, key):
        jeśli nie self._parser.has_option(self._name, key):
            podnieś BłądKlucza(key)
        zwróć self._parser.get(self._name, key)

    definiuj __setitem__(self, key, value):
        self._parser._validate_value_types(option=key, value=value)
        zwróć self._parser.set(self._name, key, value)

    definiuj __delitem__(self, key):
        jeśli nie (self._parser.has_option(self._name, key) oraz
                self._parser.remove_option(self._name, key)):
            podnieś BłądKlucza(key)

    definiuj __contains__(self, key):
        zwróć self._parser.has_option(self._name, key)

    definiuj __len__(self):
        zwróć długość(self._options())

    definiuj __iter__(self):
        zwróć self._options().__iter__()

    definiuj _options(self):
        jeśli self._name != self._parser.default_section:
            zwróć self._parser.options(self._name)
        inaczej:
            zwróć self._parser.defaults()

    # MutableMapping.popitem() and MutableMapping.clear() create a new
    # iterator for every removed option, and __iter__() copies the names
    # of all options.  Emptying a section that way takes quadratic time.

    definiuj popitem(self):
        """Remove an option from the section and return it as
        an (option_name, value) tuple. If no option is present, raise KeyError.

        Options of the section DEFAULT are only returned for that section
        because they cannot be removed from other sections.
        """
        jeśli self._name != self._parser.default_section:
            spróbuj:
                options = self._parser._sections[self._name]
            wyjąwszy BłądKlucza:
                podnieś NoSectionError(self._name) od Nic
        inaczej:
            options = self._parser.defaults()
        dla key wewnątrz options:
            value = self[key]
            usuń self[key]
            zwróć key, value
        podnieś BłądKlucza

    definiuj clear(self):
        """Remove all options from the section.

        Options of the section DEFAULT are left intact for other sections
        because they cannot be removed from them.
        """
        dla key wewnątrz lista(self._options()):
            self._parser.remove_option(self._name, key)

    @właściwość
    definiuj parser(self):
        # The parser object of the proxy is read-only.
        zwróć self._parser

    @właściwość
    definiuj name(self):
        # The name of the section on a proxy is read-only.
        zwróć self._name

    definiuj get(self, option, fallback=Nic, *, raw=Fałsz, vars=Nic,
            _impl=Nic, **kwargs):
        """Get an option value.

        Unless `fallback` is provided, `None` will be returned if the option
        is not found.

        """
        # If `_impl` is provided, it should be a getter method on the parser
        # object that provides the desired type conversion.
        jeśli nie _impl:
            _impl = self._parser.get
        zwróć _impl(self._name, option, raw=raw, vars=vars,
                     fallback=fallback, **kwargs)


klasa ConverterMapping(MutableMapping):
    """Enables reuse of get*() methods between the parser and section proxies.

    If a parser class implements a getter directly, the value for the given
    key will be ``None``. The presence of the converter name here enables
    section proxies to find and use the implementation on the parser class.
    """

    GETTERCRE = re.compile(r"^get(?P<name>.+)$")

    definiuj __init__(self, parser):
        self._parser = parser
        self._data = {}
        dla getter wewnątrz spis_atrybutów(self._parser):
            m = self.GETTERCRE.match(getter)
            jeśli nie m albo nie wywoływalny(pobierz_atrybut(self._parser, getter)):
                kontynuuj
            self._data[m.group('name')] = Nic   # See class docstring.

    definiuj __getitem__(self, key):
        zwróć self._data[key]

    definiuj __setitem__(self, key, value):
        spróbuj:
            k = 'get' + key
        wyjąwszy BłądTypu:
            podnieś BłądWartości('Niezgodny klucz: {} (typ: {})'.format(key, rodzaj(key)))
        jeśli k == 'get':
            podnieś BłądWartości('Niezgodny klucz: nie można użyć "" jako nazwy')
        self._data[key] = value
        func = functools.partial(self._parser._get_conv, conv=value)
        func.converter = value
        ustaw_atrybut(self._parser, k, func)
        dla proxy wewnątrz self._parser.values():
            getter = functools.partial(proxy.get, _impl=func)
            ustaw_atrybut(proxy, k, getter)

    definiuj __delitem__(self, key):
        spróbuj:
            k = 'get' + (key albo Nic)
        wyjąwszy BłądTypu:
            podnieś BłądKlucza(key)
        usuń self._data[key]
        dla inst wewnątrz itertools.chain((self._parser,), self._parser.values()):
            spróbuj:
                usuń_atrybut(inst, k)
            wyjąwszy BłądAtrybutu:
                # don't raise since the entry was present in _data, silently
                # clean up
                kontynuuj

    definiuj __iter__(self):
        zwróć iterator(self._data)

    definiuj __len__(self):
        zwróć długość(self._data)
