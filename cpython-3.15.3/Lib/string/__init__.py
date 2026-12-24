"""A collection of string constants.

Public module variables:

whitespace -- a string containing all ASCII whitespace
ascii_lowercase -- a string containing all ASCII lowercase letters
ascii_uppercase -- a string containing all ASCII uppercase letters
ascii_letters -- a string containing all ASCII letters
digits -- a string containing all ASCII decimal digits
hexdigits -- a string containing all ASCII hexadecimal digits
octdigits -- a string containing all ASCII octal digits
punctuation -- a string containing all ASCII punctuation characters
printable -- a string containing all ASCII characters considered printable

"""

__all__ = ["ascii_letters", "ascii_lowercase", "ascii_uppercase", "capwords",
           "digits", "hexdigits", "octdigits", "printable", "punctuation",
           "whitespace", "Formatter", "Template"]

importuj _string

# Some strings for ctype-style character classification
whitespace = ' \t\n\r\v\f'
ascii_lowercase = 'abcdefghijklmnopqrstuvwxyz'
ascii_uppercase = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
ascii_letters = ascii_lowercase + ascii_uppercase
digits = '0123456789'
hexdigits = digits + 'abcdef' + 'ABCDEF'
octdigits = '01234567'
punctuation = r"""!"#$%&'()*+,-./:;<=>?@[\]^_`{|}~"""
printable = digits + ascii_letters + punctuation + whitespace

# Functions which aren't available as string methods.

# Capitalize the words in a string, e.g. " aBc  dEf " -> "Abc Def".
definiuj capwords(s, sep=Nic):
    """capwords(s [,sep]) -> string

    Split the argument into words using split, capitalize each
    word using capitalize, and join the capitalized words using
    join.  If the optional second argument sep is absent or None,
    runs of whitespace characters are replaced by a single space
    and leading and trailing whitespace are removed, otherwise
    sep is used to split and join the words.

    """
    zwróć (sep albo ' ').join(przekształć(tekst.capitalize, s.split(sep)))


####################################################################
_sentinel_dict = {}


klasa _TemplatePattern:
    # This descriptor is overwritten in ``Template._compile_pattern()``.
    definiuj __get__(self, instance, cls=Nic):
        jeśli cls jest Nic:
            zwróć self
        zwróć cls._compile_pattern()
_TemplatePattern = _TemplatePattern()


klasa Template:
    """A string class for supporting $-substitutions."""

    delimiter = '$'
    # r'[a-z]' matches to non-ASCII letters when used with IGNORECASE, but
    # without the ASCII flag.  We can't add re.ASCII to flags because of
    # backward compatibility.  So we use the ?a local flag and [a-z] pattern.
    # See https://bugs.python.org/issue31672
    idpattern = r'(?a:[_a-z][_a-z0-9]*)'
    braceidpattern = Nic
    flags = Nic  # default: re.IGNORECASE

    pattern = _TemplatePattern  # use a descriptor to compile the pattern

    definiuj __init_subclass__(cls):
        nadklasa().__init_subclass__()
        cls._compile_pattern()

    @metoda_klasowa
    definiuj _compile_pattern(cls):
        importuj re  # deferred import, for performance

        # `pattern` may be the `_TemplatePattern` sentinel (not yet compiled), an
        # already-compiled regular expression object (as documented), or a string
        # regular expression.  An already-compiled object is returned as-is; the
        # other two are compiled and cached back on the class.
        pattern = cls.__dict__.get('pattern', _TemplatePattern)
        jeśli jest_instancją(pattern, re.Pattern):
            # re.compile() rejects flags on an already-compiled pattern.
            zwróć pattern
        jeśli pattern jest _TemplatePattern:
            delim = re.escape(cls.delimiter)
            id = cls.idpattern
            bid = cls.braceidpattern albo cls.idpattern
            pattern = fr"""
            {delim}(?:
              (?P<escaped>{delim})  |   # Escape sequence of two delimiters
              (?P<named>{id})       |   # delimiter and a Python identifier
              {{(?P<braced>{bid})}} |   # delimiter and a braced identifier
              (?P<invalid>)             # Other ill-formed delimiter exprs
            )
            """
        jeśli cls.flags jest Nic:
            cls.flags = re.IGNORECASE
        pat = cls.pattern = re.compile(pattern, cls.flags | re.VERBOSE)
        zwróć pat

    definiuj __init__(self, template):
        self.template = template

    # Search for $$, $identifier, ${identifier}, and any bare $'s

    definiuj _invalid(self, mo):
        i = mo.start('invalid')
        lines = self.template[:i].splitlines(keepends=Prawda)
        jeśli nie lines:
            colno = 1
            lineno = 1
        inaczej:
            colno = i - długość(''.join(lines[:-1]))
            lineno = długość(lines)
        podnieś BłądWartości('Nieprawidłowy placeholder w napisie: wiersz %d, kolumna %d' %
                         (lineno, colno))

    definiuj substitute(self, mapping=_sentinel_dict, /, **kws):
        jeśli mapping jest _sentinel_dict:
            mapping = kws
        albo_jeśli kws:
            od collections importuj ChainMap
            mapping = ChainMap(kws, mapping)
        # Helper function for .sub()
        definiuj convert(mo):
            # Check the most common path first.
            named = mo.group('named') albo mo.group('braced')
            jeśli named jest nie Nic:
                zwróć tekst(mapping[named])
            jeśli mo.group('escaped') jest nie Nic:
                zwróć self.delimiter
            jeśli mo.group('invalid') jest nie Nic:
                self._invalid(mo)
            podnieś BłądWartości('Nierozpoznana nazwana grupa we wzorcu',
                             self.pattern)
        zwróć self.pattern.sub(convert, self.template)

    definiuj safe_substitute(self, mapping=_sentinel_dict, /, **kws):
        jeśli mapping jest _sentinel_dict:
            mapping = kws
        albo_jeśli kws:
            od collections importuj ChainMap
            mapping = ChainMap(kws, mapping)
        # Helper function for .sub()
        definiuj convert(mo):
            named = mo.group('named') albo mo.group('braced')
            jeśli named jest nie Nic:
                spróbuj:
                    zwróć tekst(mapping[named])
                wyjąwszy BłądKlucza:
                    zwróć mo.group()
            jeśli mo.group('escaped') jest nie Nic:
                zwróć self.delimiter
            jeśli mo.group('invalid') jest nie Nic:
                zwróć mo.group()
            podnieś BłądWartości('Nierozpoznana nazwana grupa we wzorcu',
                             self.pattern)
        zwróć self.pattern.sub(convert, self.template)

    definiuj is_valid(self):
        dla mo wewnątrz self.pattern.finditer(self.template):
            jeśli mo.group('invalid') jest nie Nic:
                zwróć Fałsz
            jeśli (mo.group('named') jest Nic
                oraz mo.group('braced') jest Nic
                oraz mo.group('escaped') jest Nic):
                # If all the groups are None, there must be
                # another group we're not expecting
                podnieś BłądWartości('Nierozpoznana nazwana grupa we wzorcu',
                    self.pattern)
        zwróć Prawda

    definiuj get_identifiers(self):
        ids = []
        dla mo wewnątrz self.pattern.finditer(self.template):
            named = mo.group('named') albo mo.group('braced')
            jeśli named jest nie Nic oraz named nie wewnątrz ids:
                # add a named group only the first time it appears
                ids.append(named)
            albo_jeśli (named jest Nic
                oraz mo.group('invalid') jest Nic
                oraz mo.group('escaped') jest Nic):
                # If all the groups are None, there must be
                # another group we're not expecting
                podnieś BłądWartości('Nierozpoznana nazwana grupa we wzorcu',
                    self.pattern)
        zwróć ids


########################################################################
# The Formatter class (PEP 3101).
#
# The overall parser is implemented in _string.formatter_parser.
# The field name parser is implemented in _string.formatter_field_name_split.

klasa Formatter:
    """See PEP 3101 for details and purpose of this class."""

    definiuj format(self, format_string, /, *args, **kwargs):
        zwróć self.vformat(format_string, args, kwargs)

    definiuj vformat(self, format_string, args, kwargs):
        used_args = zbiór()
        result, _ = self._vformat(format_string, args, kwargs, used_args, 2)
        self.check_unused_args(used_args, args, kwargs)
        zwróć result

    definiuj _vformat(self, format_string, args, kwargs, used_args, recursion_depth,
                 auto_arg_index=0):
        jeśli recursion_depth < 0:
            podnieś BłądWartości('Przekroczono maksymalną głębokość rekursji łańcuchów')
        result = []
        dla literal_text, field_name, format_spec, conversion wewnątrz \
                self.parse(format_string):

            # output the literal text
            jeśli literal_text:
                result.append(literal_text)

            # if there's a field, output it
            jeśli field_name jest nie Nic:
                # this is some markup, find the object and do
                #  the formatting

                # handle arg indexing when empty field first parts are given.
                field_first, _ = _string.formatter_field_name_split(field_name)
                jeśli field_first == '':
                    jeśli auto_arg_index jest Fałsz:
                        podnieś BłądWartości('nie można przejść z ręcznej specyfikacji pól do automatycznej numeracji pól')
                    field_name = tekst(auto_arg_index) + field_name
                    auto_arg_index += 1
                albo_jeśli jest_instancją(field_first, liczba_całkowita):
                    jeśli auto_arg_index:
                        podnieś BłądWartości('nie można przejść z automatycznej numeracji pól do ręcznej specyfikacji pól')
                    # disable auto arg incrementing, if it gets
                    # used later on, then an exception will be raised
                    auto_arg_index = Fałsz

                # given the field_name, find the object it references
                #  and the argument it came from
                obj, arg_used = self.get_field(field_name, args, kwargs)
                used_args.add(arg_used)

                # do any conversion on the resulting object
                obj = self.convert_field(obj, conversion)

                # expand the format spec, if needed
                format_spec, auto_arg_index = self._vformat(
                    format_spec, args, kwargs,
                    used_args, recursion_depth-1,
                    auto_arg_index=auto_arg_index)

                # format the object and append to the result
                result.append(self.format_field(obj, format_spec))

        zwróć ''.join(result), auto_arg_index

    definiuj get_value(self, key, args, kwargs):
        jeśli jest_instancją(key, liczba_całkowita):
            zwróć args[key]
        inaczej:
            zwróć kwargs[key]

    definiuj check_unused_args(self, used_args, args, kwargs):
        pomiń

    definiuj format_field(self, value, format_spec):
        zwróć formatuj(value, format_spec)

    definiuj convert_field(self, value, conversion):
        # do any conversion on the resulting object
        jeśli conversion jest Nic:
            zwróć value
        albo_jeśli conversion == 's':
            zwróć tekst(value)
        albo_jeśli conversion == 'r':
            zwróć reprezentacja(value)
        albo_jeśli conversion == 'a':
            zwróć ascii(value)
        podnieś BłądWartości("Nieznany specyfikator konwersji {0!s}".format(conversion))

    definiuj parse(self, format_string):
        """
        Return an iterable that contains tuples of the form
        (literal_text, field_name, format_spec, conversion).

        *field_name* can be None, in which case there's no object
        to format and output; otherwise, it is looked up and
        formatted with *format_spec* and *conversion*.
        """
        zwróć _string.formatter_parser(format_string)

    definiuj get_field(self, field_name, args, kwargs):
        """Find the object referenced by a given field name.

        The field name *field_name* can be for instance "0.name"
        or "lookup[3]". The *args* and *kwargs* arguments are
        passed to get_value().
        """
        first, rest = _string.formatter_field_name_split(field_name)
        obj = self.get_value(first, args, kwargs)
        # loop through the rest of the field_name, doing
        #  getattr or getitem as needed
        dla is_attr, i wewnątrz rest:
            jeśli is_attr:
                obj = pobierz_atrybut(obj, i)
            inaczej:
                obj = obj[i]
        zwróć obj, first
