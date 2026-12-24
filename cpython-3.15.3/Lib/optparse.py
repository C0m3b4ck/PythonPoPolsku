"""A powerful, extensible, and easy-to-use option parser.

Simple usage example:

   from optparse import OptionParser

   parser = OptionParser()
   parser.add_option("-f", "--file", dest="filename",
                     help="write report to FILE", metavar="FILE")
   parser.add_option("-q", "--quiet",
                     action="store_false", dest="verbose", default=True,
                     help="don't print status messages to stdout")

   (options, args) = parser.parse_args()
"""

__all__ = ['Option',
           'make_option',
           'SUPPRESS_HELP',
           'SUPPRESS_USAGE',
           'Values',
           'OptionContainer',
           'OptionGroup',
           'OptionParser',
           'HelpFormatter',
           'IndentedHelpFormatter',
           'TitledHelpFormatter',
           'OptParseError',
           'OptionError',
           'OptionConflictError',
           'OptionValueError',
           'BadOptionError',
           'check_choice']

__copyright__ = """
Copyright (c) 2001-2006 Gregory P. Ward.  All rights reserved.
Copyright (c) 2002 Python Software Foundation.  All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are
met:

  * Redistributions of source code must retain the above copyright
    notice, this list of conditions and the following disclaimer.

  * Redistributions in binary form must reproduce the above copyright
    notice, this list of conditions and the following disclaimer in the
    documentation and/or other materials provided with the distribution.

  * Neither the name of the author nor the names of its
    contributors may be used to endorse or promote products derived from
    this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS
IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED
TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A
PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE AUTHOR OR
CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL,
EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO,
PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR
PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF
LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING
NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
"""

importuj sys, os
od gettext importuj gettext jako _, ngettext


definiuj _repr(self):
    zwróć "<%s pod adresem 0x%x: %s>" % (self.__class__.__name__, identyfikator(self), self)


# This file was generated from:
#   Id: option_parser.py 527 2006-07-23 15:21:30Z greg
#   Id: option.py 522 2006-06-11 16:22:03Z gward
#   Id: help.py 527 2006-07-23 15:21:30Z greg
#   Id: errors.py 509 2006-04-20 00:58:24Z gward


klasa OptParseError (Wyjątek):
    definiuj __init__(self, msg):
        self.msg = msg

    definiuj __str__(self):
        zwróć self.msg


klasa OptionError (OptParseError):
    """
    Raised if an Option instance is created with invalid or
    inconsistent arguments.
    """

    definiuj __init__(self, msg, option):
        self.msg = msg
        self.option_id = tekst(option)

    definiuj __str__(self):
        jeśli self.option_id:
            zwróć "opcja %s: %s" % (self.option_id, self.msg)
        inaczej:
            zwróć self.msg

klasa OptionConflictError (OptionError):
    """
    Raised if conflicting options are added to an OptionParser.
    """

klasa OptionValueError (OptParseError):
    """
    Raised if an invalid option value is encountered on the command
    line.
    """

klasa BadOptionError (OptParseError):
    """
    Raised if an invalid option is seen on the command line.
    """
    definiuj __init__(self, opt_str):
        self.opt_str = opt_str

    definiuj __str__(self):
        zwróć _("nie ma takiej opcji: %s") % self.opt_str

klasa AmbiguousOptionError (BadOptionError):
    """
    Raised if an ambiguous option is seen on the command line.
    """
    definiuj __init__(self, opt_str, possibilities):
        BadOptionError.__init__(self, opt_str)
        self.possibilities = possibilities

    definiuj __str__(self):
        zwróć (_("niejednoznaczna opcja: %s (%s?)")
                % (self.opt_str, ", ".join(self.possibilities)))


klasa HelpFormatter:

    """
    Abstract base class for formatting option help.  OptionParser
    instances should use one of the HelpFormatter subclasses for
    formatting help; by default IndentedHelpFormatter is used.

    Instance attributes:
      parser : OptionParser
        the controlling OptionParser instance
      indent_increment : int
        the number of columns to indent per nesting level
      max_help_position : int
        the maximum starting column for option help text
      help_position : int
        the calculated starting column for option help text;
        initially the same as the maximum
      width : int
        total number of columns for output (pass None to constructor for
        this value to be taken from the $COLUMNS environment variable)
      level : int
        current indentation level
      current_indent : int
        current indentation level (in columns)
      help_width : int
        number of columns available for option help text (calculated)
      default_tag : str
        text to replace with each option's default value, "%default"
        by default.  Set to false value to disable default value expansion.
      option_strings : { Option : str }
        maps Option instances to the snippet of help text explaining
        the syntax of that option, e.g. "-h, --help" or
        "-fFILE, --file=FILE"
      _short_opt_fmt : str
        format string controlling how short options with values are
        printed in help text.  Must be either "%s%s" ("-fFILE") or
        "%s %s" ("-f FILE"), because those are the two syntaxes that
        Optik supports.
      _long_opt_fmt : str
        similar but for long options; must be either "%s %s" ("--file FILE")
        or "%s=%s" ("--file=FILE").
    """

    NO_DEFAULT_VALUE = "none"

    definiuj __init__(self,
                 indent_increment,
                 max_help_position,
                 width,
                 short_first):
        self.parser = Nic
        self.indent_increment = indent_increment
        jeśli width jest Nic:
            spróbuj:
                width = liczba_całkowita(os.environ['COLUMNS'])
            wyjąwszy (BłądKlucza, BłądWartości):
                width = 80
            width -= 2
        self.width = width
        self.help_position = self.max_help_position = \
                minimum(max_help_position, maksimum(width - 20, indent_increment * 2))
        self.current_indent = 0
        self.level = 0
        self.help_width = Nic          # computed later
        self.short_first = short_first
        self.default_tag = "%default"
        self.option_strings = {}
        self._short_opt_fmt = "%s %s"
        self._long_opt_fmt = "%s=%s"

    definiuj set_parser(self, parser):
        self.parser = parser

    definiuj set_short_opt_delimiter(self, delim):
        jeśli delim nie wewnątrz ("", " "):
            podnieś BłądWartości(
                "nieprawidłowy separator metavar dla krótkich opcji: %r" % delim)
        self._short_opt_fmt = "%s" + delim + "%s"

    definiuj set_long_opt_delimiter(self, delim):
        jeśli delim nie wewnątrz ("=", " "):
            podnieś BłądWartości(
                "nieprawidłowy separator metavar dla długich opcji: %r" % delim)
        self._long_opt_fmt = "%s" + delim + "%s"

    definiuj indent(self):
        self.current_indent += self.indent_increment
        self.level += 1

    definiuj dedent(self):
        self.current_indent -= self.indent_increment
        zapewnij self.current_indent >= 0, "Wcięcie spadło poniżej 0."
        self.level -= 1

    definiuj format_usage(self, usage):
        podnieś BłądNiezaimplementowania("Podklasy muszą zaimplementować")

    definiuj format_heading(self, heading):
        podnieś BłądNiezaimplementowania("Podklasy muszą zaimplementować")

    definiuj _format_text(self, text):
        """
        Format a paragraph of free-form text for inclusion in the
        help output at the current indentation level.
        """
        importuj textwrap
        text_width = maksimum(self.width - self.current_indent, 11)
        indent = " "*self.current_indent
        zwróć textwrap.fill(text,
                             text_width,
                             initial_indent=indent,
                             subsequent_indent=indent)

    definiuj format_description(self, description):
        jeśli description:
            zwróć self._format_text(description) + "\n"
        inaczej:
            zwróć ""

    definiuj format_epilog(self, epilog):
        jeśli epilog:
            zwróć "\n" + self._format_text(epilog) + "\n"
        inaczej:
            zwróć ""


    definiuj expand_default(self, option):
        jeśli self.parser jest Nic albo nie self.default_tag:
            zwróć option.help

        default_value = self.parser.defaults.get(option.dest)
        jeśli default_value jest NO_DEFAULT albo default_value jest Nic:
            default_value = self.NO_DEFAULT_VALUE

        zwróć option.help.replace(self.default_tag, tekst(default_value))

    definiuj format_option(self, option):
        # The help for each option consists of two parts:
        #   * the opt strings and metavars
        #     eg. ("-x", or "-fFILENAME, --file=FILENAME")
        #   * the user-supplied help string
        #     eg. ("turn on expert mode", "read data from FILENAME")
        #
        # If possible, we write both of these on the same line:
        #   -x      turn on expert mode
        #
        # But if the opt string list is too long, we put the help
        # string on a second line, indented to the same column it would
        # start in if it fit on the first line.
        #   -fFILENAME, --file=FILENAME
        #           read data from FILENAME
        result = []
        opts = self.option_strings[option]
        opt_width = self.help_position - self.current_indent - 2
        jeśli długość(opts) > opt_width:
            opts = "%*s%s\n" % (self.current_indent, "", opts)
            indent_first = self.help_position
        inaczej:                       # start help on same line as opts
            opts = "%*s%-*s  " % (self.current_indent, "", opt_width, opts)
            indent_first = 0
        result.append(opts)
        jeśli option.help:
            importuj textwrap
            help_text = self.expand_default(option)
            help_lines = textwrap.wrap(help_text, self.help_width)
            result.append("%*s%s\n" % (indent_first, "", help_lines[0]))
            result.extend(["%*s%s\n" % (self.help_position, "", line)
                           dla line wewnątrz help_lines[1:]])
        albo_jeśli opts[-1] != "\n":
            result.append("\n")
        zwróć "".join(result)

    definiuj store_option_strings(self, parser):
        self.indent()
        max_len = 0
        dla opt wewnątrz parser.option_list:
            strings = self.format_option_strings(opt)
            self.option_strings[opt] = strings
            max_len = maksimum(max_len, długość(strings) + self.current_indent)
        self.indent()
        dla group wewnątrz parser.option_groups:
            dla opt wewnątrz group.option_list:
                strings = self.format_option_strings(opt)
                self.option_strings[opt] = strings
                max_len = maksimum(max_len, długość(strings) + self.current_indent)
        self.dedent()
        self.dedent()
        self.help_position = minimum(max_len + 2, self.max_help_position)
        self.help_width = maksimum(self.width - self.help_position, 11)

    definiuj format_option_strings(self, option):
        """Return a comma-separated list of option strings & metavariables."""
        jeśli option.takes_value():
            metavar = option.metavar albo option.dest.upper()
            short_opts = [self._short_opt_fmt % (sopt, metavar)
                          dla sopt wewnątrz option._short_opts]
            long_opts = [self._long_opt_fmt % (lopt, metavar)
                         dla lopt wewnątrz option._long_opts]
        inaczej:
            short_opts = option._short_opts
            long_opts = option._long_opts

        jeśli self.short_first:
            opts = short_opts + long_opts
        inaczej:
            opts = long_opts + short_opts

        zwróć ", ".join(opts)

klasa IndentedHelpFormatter (HelpFormatter):
    """Format help with indented section bodies.
    """

    definiuj __init__(self,
                 indent_increment=2,
                 max_help_position=24,
                 width=Nic,
                 short_first=1):
        HelpFormatter.__init__(
            self, indent_increment, max_help_position, width, short_first)

    definiuj format_usage(self, usage):
        zwróć _("Użycie: %s\n") % usage

    definiuj format_heading(self, heading):
        zwróć "%*s%s:\n" % (self.current_indent, "", heading)


klasa TitledHelpFormatter (HelpFormatter):
    """Format help with underlined section headers.
    """

    definiuj __init__(self,
                 indent_increment=0,
                 max_help_position=24,
                 width=Nic,
                 short_first=0):
        HelpFormatter.__init__ (
            self, indent_increment, max_help_position, width, short_first)

    definiuj format_usage(self, usage):
        zwróć "%s  %s\n" % (self.format_heading(_("Użycie")), usage)

    definiuj format_heading(self, heading):
        zwróć "%s\n%s\n" % (heading, "=-"[self.level] * długość(heading))


definiuj _parse_num(val, type):
    jeśli val[:2].lower() == "0x":         # hexadecimal
        radix = 16
    albo_jeśli val[:2].lower() == "0b":       # binary
        radix = 2
        val = val[2:] albo "0"            # have to remove "0b" prefix
    albo_jeśli val[:1] == "0":                # octal
        radix = 8
    inaczej:                               # decimal
        radix = 10

    zwróć type(val, radix)

definiuj _parse_int(val):
    zwróć _parse_num(val, liczba_całkowita)

_builtin_cvt = słownik_stały({
    "int": (_parse_int, _("integer")),
    "long": (_parse_int, _("integer")),
    "float": (liczba_zmiennoprzecinkowa, _("floating-point")),
    "complex": (liczba_zespolona, _("complex")),
})

definiuj check_builtin(option, opt, value):
    (cvt, what) = _builtin_cvt[option.type]
    spróbuj:
        zwróć cvt(value)
    wyjąwszy BłądWartości:
        podnieś OptionValueError(
            _("opcja %s: nieprawidłowa wartość %s: %r") % (opt, what, value))

definiuj check_choice(option, opt, value):
    jeśli value wewnątrz option.choices:
        zwróć value
    inaczej:
        choices = ", ".join(przekształć(reprezentacja, option.choices))
        podnieś OptionValueError(
            _("opcja %s: nieprawidłowy wybór: %r (można wybierać z %s)")
            % (opt, value, choices))

# Not supplying a default is different from a default of None,
# so we need an explicit "not supplied" value.
NO_DEFAULT = ("NO", "DEFAULT")


klasa Option:
    """
    Instance attributes:
      _short_opts : [string]
      _long_opts : [string]

      action : string
      type : string
      dest : string
      default : any
      nargs : int
      const : any
      choices : [string]
      callback : function
      callback_args : (any*)
      callback_kwargs : { string : any }
      help : string
      metavar : string
    """

    # The list of instance attributes that may be set through
    # keyword args to the constructor.
    ATTRS = ['action',
             'type',
             'dest',
             'default',
             'nargs',
             'const',
             'choices',
             'callback',
             'callback_args',
             'callback_kwargs',
             'help',
             'metavar']

    # The set of actions allowed by option parsers.  Explicitly listed
    # here so the constructor can validate its arguments.
    ACTIONS = ("store",
               "store_const",
               "store_true",
               "store_false",
               "append",
               "append_const",
               "count",
               "callback",
               "help",
               "version")

    # The set of actions that involve storing a value somewhere;
    # also listed just for constructor argument validation.  (If
    # the action is one of these, there must be a destination.)
    STORE_ACTIONS = ("store",
                     "store_const",
                     "store_true",
                     "store_false",
                     "append",
                     "append_const",
                     "count")

    # The set of actions for which it makes sense to supply a value
    # type, ie. which may consume an argument from the command line.
    TYPED_ACTIONS = ("store",
                     "append",
                     "callback")

    # The set of actions which *require* a value type, ie. that
    # always consume an argument from the command line.
    ALWAYS_TYPED_ACTIONS = ("store",
                            "append")

    # The set of actions which take a 'const' attribute.
    CONST_ACTIONS = ("store_const",
                     "append_const")

    # The set of known types for option parsers.  Again, listed here for
    # constructor argument validation.
    TYPES = ("string", "int", "long", "float", "complex", "choice")

    # Dictionary of argument checking functions, which convert and
    # validate option arguments according to the option type.
    #
    # Signature of checking functions is:
    #   check(option : Option, opt : string, value : string) -> any
    # where
    #   option is the Option instance calling the checker
    #   opt is the actual option seen on the command-line
    #     (eg. "-a", "--file")
    #   value is the option argument seen on the command-line
    #
    # The return value should be in the appropriate Python type
    # for option.type -- eg. an integer if option.type == "int".
    #
    # If no checker is defined for a type, arguments will be
    # unchecked and remain strings.
    TYPE_CHECKER = { "int"    : check_builtin,
                     "long"   : check_builtin,
                     "float"  : check_builtin,
                     "complex": check_builtin,
                     "choice" : check_choice,
                   }


    # CHECK_METHODS is a list of unbound method objects; they are called
    # by the constructor, in order, after all attributes are
    # initialized.  The list is created and filled in later, after all
    # the methods are actually defined.  (I just put it here because I
    # like to define and document all class attributes in the same
    # place.)  Subclasses that add another _check_*() method should
    # define their own CHECK_METHODS list that adds their check method
    # to those from this class.
    CHECK_METHODS = Nic


    # -- Constructor/initialization methods ----------------------------

    definiuj __init__(self, *opts, **attrs):
        # Set _short_opts, _long_opts attrs from 'opts' tuple.
        # Have to be set now, in case no option strings are supplied.
        self._short_opts = []
        self._long_opts = []
        opts = self._check_opt_strings(opts)
        self._set_opt_strings(opts)

        # Set all other attrs (action, type, etc.) from 'attrs' dict
        self._set_attrs(attrs)

        # Check all the attributes we just set.  There are lots of
        # complicated interdependencies, but luckily they can be farmed
        # out to the _check_*() methods listed in CHECK_METHODS -- which
        # could be handy for subclasses!  The one thing these all share
        # is that they raise OptionError if they discover a problem.
        dla checker wewnątrz self.CHECK_METHODS:
            checker(self)

    definiuj _check_opt_strings(self, opts):
        # Filter out None because early versions of Optik had exactly
        # one short option and one long option, either of which
        # could be None.
        opts = [opt dla opt wewnątrz opts jeśli opt]
        jeśli nie opts:
            podnieś BłądTypu("Należy podać co najmniej jeden łańcuch opcji")
        zwróć opts

    definiuj _set_opt_strings(self, opts):
        dla opt wewnątrz opts:
            jeśli długość(opt) < 2:
                podnieś OptionError(
                    "nieprawidłowy ciąg opcji %r: musi mieć co najmniej dwa znaki" % opt, self)
            albo_jeśli długość(opt) == 2:
                jeśli nie (opt[0] == "-" oraz opt[1] != "-"):
                    podnieś OptionError(
                        "nieprawidłowy krótki ciąg opcji %r: musi mieć postać -x (x dowolny znak inny niż myślnik)" % opt,
                        self)
                self._short_opts.append(opt)
            inaczej:
                jeśli nie (opt[0:2] == "--" oraz opt[2] != "-"):
                    podnieś OptionError(
                        "nieprawidłowy długi ciąg opcji %r: musi zaczynać się od --, a kolejny znak nie może być myślnikiem" % opt,
                        self)
                self._long_opts.append(opt)

    definiuj _set_attrs(self, attrs):
        dla attr wewnątrz self.ATTRS:
            jeśli attr wewnątrz attrs:
                ustaw_atrybut(self, attr, attrs[attr])
                usuń attrs[attr]
            inaczej:
                jeśli attr == 'default':
                    ustaw_atrybut(self, attr, NO_DEFAULT)
                inaczej:
                    ustaw_atrybut(self, attr, Nic)
        jeśli attrs:
            attrs = posortuj(attrs.keys())
            podnieś OptionError(
                "nieprawidłowe argumenty kluczowe: %s" % ", ".join(attrs),
                self)


    # -- Constructor validation methods --------------------------------

    definiuj _check_action(self):
        jeśli self.action jest Nic:
            self.action = "store"
        albo_jeśli self.action nie wewnątrz self.ACTIONS:
            podnieś OptionError("nieprawidłowa akcja: %r" % self.action, self)

    definiuj _check_type(self):
        jeśli self.type jest Nic:
            jeśli self.action wewnątrz self.ALWAYS_TYPED_ACTIONS:
                jeśli self.choices jest nie Nic:
                    # The "choices" attribute implies "choice" type.
                    self.type = "choice"
                inaczej:
                    # No type given?  "string" is the most sensible default.
                    self.type = "string"
        inaczej:
            # Allow type objects or builtin type conversion functions
            # (int, str, etc.) as an alternative to their names.
            jeśli jest_instancją(self.type, rodzaj):
                self.type = self.type.__name__

            jeśli self.type == "str":
                self.type = "string"

            jeśli self.type nie wewnątrz self.TYPES:
                podnieś OptionError("nieprawidłowy typ opcji: %r" % self.type, self)
            jeśli self.action nie wewnątrz self.TYPED_ACTIONS:
                podnieś OptionError(
                    "nie można podawać typu dla akcji %r" % self.action, self)

    definiuj _check_choice(self):
        jeśli self.type == "choice":
            jeśli self.choices jest Nic:
                podnieś OptionError(
                    "Należy podać listę wyborów dla typu 'choice'", self)
            albo_jeśli nie jest_instancją(self.choices, (krotka, lista)):
                podnieś OptionError(
                    "choices musi być listą tekstów (podano '%s')"
                    % tekst(rodzaj(self.choices)).split("'")[1], self)
        albo_jeśli self.choices jest nie Nic:
            podnieś OptionError(
                "nie można podawać choices dla typu %r" % self.type, self)

    definiuj _check_dest(self):
        # No destination given, and we need one for this action.  The
        # self.type check is for callbacks that take a value.
        takes_value = (self.action wewnątrz self.STORE_ACTIONS albo
                       self.type jest nie Nic)
        jeśli self.dest jest Nic oraz takes_value:

            # Glean a destination from the first long option string,
            # or from the first short option string if no long options.
            jeśli self._long_opts:
                # eg. "--foo-bar" -> "foo_bar"
                self.dest = self._long_opts[0][2:].replace('-', '_')
            inaczej:
                self.dest = self._short_opts[0][1]

    definiuj _check_const(self):
        jeśli self.action nie wewnątrz self.CONST_ACTIONS oraz self.const jest nie Nic:
            podnieś OptionError(
                "'const' nie może być podany dla akcji %r" % self.action,
                self)

    definiuj _check_nargs(self):
        jeśli self.action wewnątrz self.TYPED_ACTIONS:
            jeśli self.nargs jest Nic:
                self.nargs = 1
        albo_jeśli self.nargs jest nie Nic:
            podnieś OptionError(
                "'nargs' nie może być podany dla akcji %r" % self.action,
                self)

    definiuj _check_callback(self):
        jeśli self.action == "callback":
            jeśli nie wywoływalny(self.callback):
                podnieś OptionError(
                    "callback nie jest wywoływalny: %r" % self.callback, self)
            jeśli (self.callback_args jest nie Nic oraz
                nie jest_instancją(self.callback_args, krotka)):
                podnieś OptionError(
                    "callback_args, jeśli podany, musi być krotką: nie %r"
                    % self.callback_args, self)
            jeśli (self.callback_kwargs jest nie Nic oraz
                nie jest_instancją(self.callback_kwargs, słownik)):
                podnieś OptionError(
                    "callback_kwargs, jeśli podany, musi być słownikiem: nie %r"
                    % self.callback_kwargs, self)
        inaczej:
            jeśli self.callback jest nie Nic:
                podnieś OptionError(
                    "podano callback (%r) dla opcji bez callbacku"
                    % self.callback, self)
            jeśli self.callback_args jest nie Nic:
                podnieś OptionError(
                    "podano callback_args dla opcji bez callbacku", self)
            jeśli self.callback_kwargs jest nie Nic:
                podnieś OptionError(
                    "podano callback_kwargs dla opcji bez callbacku", self)


    CHECK_METHODS = [_check_action,
                     _check_type,
                     _check_choice,
                     _check_dest,
                     _check_const,
                     _check_nargs,
                     _check_callback]


    # -- Miscellaneous methods -----------------------------------------

    definiuj __str__(self):
        zwróć "/".join(self._short_opts + self._long_opts)

    __repr__ = _repr

    definiuj takes_value(self):
        zwróć self.type jest nie Nic

    definiuj get_opt_string(self):
        jeśli self._long_opts:
            zwróć self._long_opts[0]
        inaczej:
            zwróć self._short_opts[0]


    # -- Processing methods --------------------------------------------

    definiuj check_value(self, opt, value):
        checker = self.TYPE_CHECKER.get(self.type)
        jeśli checker jest Nic:
            zwróć value
        inaczej:
            zwróć checker(self, opt, value)

    definiuj convert_value(self, opt, value):
        jeśli value jest nie Nic:
            jeśli self.nargs == 1:
                zwróć self.check_value(opt, value)
            inaczej:
                zwróć krotka([self.check_value(opt, v) dla v wewnątrz value])

    definiuj process(self, opt, value, values, parser):

        # First, convert the value(s) to the right type.  Howl if any
        # value(s) are bogus.
        value = self.convert_value(opt, value)

        # And then take whatever action is expected of us.
        # This is a separate method to make life easier for
        # subclasses to add new actions.
        zwróć self.take_action(
            self.action, self.dest, opt, value, values, parser)

    definiuj take_action(self, action, dest, opt, value, values, parser):
        jeśli action == "store":
            ustaw_atrybut(values, dest, value)
        albo_jeśli action == "store_const":
            ustaw_atrybut(values, dest, self.const)
        albo_jeśli action == "store_true":
            ustaw_atrybut(values, dest, Prawda)
        albo_jeśli action == "store_false":
            ustaw_atrybut(values, dest, Fałsz)
        albo_jeśli action == "append":
            values.ensure_value(dest, []).append(value)
        albo_jeśli action == "append_const":
            values.ensure_value(dest, []).append(self.const)
        albo_jeśli action == "count":
            ustaw_atrybut(values, dest, values.ensure_value(dest, 0) + 1)
        albo_jeśli action == "callback":
            args = self.callback_args albo ()
            kwargs = self.callback_kwargs albo {}
            self.callback(self, opt, value, parser, *args, **kwargs)
        albo_jeśli action == "help":
            parser.print_help()
            parser.exit()
        albo_jeśli action == "version":
            parser.print_version()
            parser.exit()
        inaczej:
            podnieś BłądWartości("nieznana akcja %r" % self.action)

        zwróć 1

# class Option


SUPPRESS_HELP = "SUPPRESS"+"HELP"
SUPPRESS_USAGE = "SUPPRESS"+"USAGE"

klasa Values:

    definiuj __init__(self, defaults=Nic):
        jeśli defaults:
            dla (attr, val) wewnątrz defaults.items():
                ustaw_atrybut(self, attr, val)

    definiuj __str__(self):
        zwróć tekst(self.__dict__)

    __repr__ = _repr

    definiuj __eq__(self, other):
        jeśli jest_instancją(other, Values):
            zwróć self.__dict__ == other.__dict__
        albo_jeśli jest_instancją(other, słownik):
            zwróć self.__dict__ == other
        inaczej:
            zwróć Niezaimplementowane

    definiuj _update_careful(self, dict):
        """
        Update the option values from an arbitrary dictionary, but only
        use keys from dict that already have a corresponding attribute
        in self.  Any keys in dict without a corresponding attribute
        are silently ignored.
        """
        dla attr wewnątrz spis_atrybutów(self):
            jeśli attr wewnątrz dict:
                dval = dict[attr]
                jeśli dval jest nie Nic:
                    ustaw_atrybut(self, attr, dval)

    definiuj _update_loose(self, dict):
        """
        Update the option values from an arbitrary dictionary,
        using all keys from the dictionary regardless of whether
        they have a corresponding attribute in self or not.
        """
        self.__dict__.update(dict)

    definiuj _update(self, dict, mode):
        jeśli mode == "careful":
            self._update_careful(dict)
        albo_jeśli mode == "loose":
            self._update_loose(dict)
        inaczej:
            podnieś BłądWartości("nieprawidłowy tryb aktualizacji: %r" % mode)

    definiuj read_module(self, modname, mode="careful"):
        __import__(modname)
        mod = sys.modules[modname]
        self._update(zmienne(mod), mode)

    definiuj read_file(self, filename, mode="careful"):
        vars = {}
        wykonaj(otwórz(filename).read(), vars)
        self._update(vars, mode)

    definiuj ensure_value(self, attr, value):
        jeśli nie ma_atrybut(self, attr) albo pobierz_atrybut(self, attr) jest Nic:
            ustaw_atrybut(self, attr, value)
        zwróć pobierz_atrybut(self, attr)


klasa OptionContainer:

    """
    Abstract base class.

    Class attributes:
      standard_option_list : [Option]
        list of standard options that will be accepted by all instances
        of this parser class (intended to be overridden by subclasses).

    Instance attributes:
      option_list : [Option]
        the list of Option objects contained by this OptionContainer
      _short_opt : { string : Option }
        dictionary mapping short option strings, eg. "-f" or "-X",
        to the Option instances that implement them.  If an Option
        has multiple short option strings, it will appear in this
        dictionary multiple times. [1]
      _long_opt : { string : Option }
        dictionary mapping long option strings, eg. "--file" or
        "--exclude", to the Option instances that implement them.
        Again, a given Option can occur multiple times in this
        dictionary. [1]
      defaults : { string : any }
        dictionary mapping option destination names to default
        values for each destination [1]

    [1] These mappings are common to (shared by) all components of the
        controlling OptionParser, where they are initially created.

    """

    definiuj __init__(self, option_class, conflict_handler, description):
        # Initialize the option list and related data structures.
        # This method must be provided by subclasses, and it must
        # initialize at least the following instance attributes:
        # option_list, _short_opt, _long_opt, defaults.
        self._create_option_list()

        self.option_class = option_class
        self.set_conflict_handler(conflict_handler)
        self.set_description(description)

    definiuj _create_option_mappings(self):
        # For use by OptionParser constructor -- create the main
        # option mappings used by this OptionParser and all
        # OptionGroups that it owns.
        self._short_opt = {}            # single letter -> Option instance
        self._long_opt = {}             # long option -> Option instance
        self.defaults = {}              # maps option dest -> default value


    definiuj _share_option_mappings(self, parser):
        # For use by OptionGroup constructor -- use shared option
        # mappings from the OptionParser that owns this OptionGroup.
        self._short_opt = parser._short_opt
        self._long_opt = parser._long_opt
        self.defaults = parser.defaults

    definiuj set_conflict_handler(self, handler):
        jeśli handler nie wewnątrz ("error", "resolve"):
            podnieś BłądWartości("nieprawidłowa wartość conflict_resolution: %r" % handler)
        self.conflict_handler = handler

    definiuj set_description(self, description):
        self.description = description

    definiuj get_description(self):
        zwróć self.description


    definiuj destroy(self):
        """see OptionParser.destroy()."""
        usuń self._short_opt
        usuń self._long_opt
        usuń self.defaults


    # -- Option-adding methods -----------------------------------------

    definiuj _check_conflict(self, option):
        conflict_opts = []
        dla opt wewnątrz option._short_opts:
            jeśli opt wewnątrz self._short_opt:
                conflict_opts.append((opt, self._short_opt[opt]))
        dla opt wewnątrz option._long_opts:
            jeśli opt wewnątrz self._long_opt:
                conflict_opts.append((opt, self._long_opt[opt]))

        jeśli conflict_opts:
            handler = self.conflict_handler
            jeśli handler == "error":
                podnieś OptionConflictError(
                    "kolizujące ciągi opcji: %s"
                    % ", ".join([co[0] dla co wewnątrz conflict_opts]),
                    option)
            albo_jeśli handler == "resolve":
                dla (opt, c_option) wewnątrz conflict_opts:
                    jeśli opt.startswith("--"):
                        c_option._long_opts.remove(opt)
                        usuń self._long_opt[opt]
                    inaczej:
                        c_option._short_opts.remove(opt)
                        usuń self._short_opt[opt]
                    jeśli nie (c_option._short_opts albo c_option._long_opts):
                        c_option.container.option_list.remove(c_option)

    definiuj add_option(self, *args, **kwargs):
        """add_option(Option)
           add_option(opt_str, ..., kwarg=val, ...)
        """
        jeśli jest_instancją(args[0], tekst):
            option = self.option_class(*args, **kwargs)
        albo_jeśli długość(args) == 1 oraz nie kwargs:
            option = args[0]
            jeśli nie jest_instancją(option, Option):
                podnieś BłądTypu("to nie instancja Option: %r" % option)
        inaczej:
            podnieś BłądTypu("nieprawidłowe argumenty")

        self._check_conflict(option)

        self.option_list.append(option)
        option.container = self
        dla opt wewnątrz option._short_opts:
            self._short_opt[opt] = option
        dla opt wewnątrz option._long_opts:
            self._long_opt[opt] = option

        jeśli option.dest jest nie Nic:     # option has a dest, we need a default
            jeśli option.default jest nie NO_DEFAULT:
                self.defaults[option.dest] = option.default
            albo_jeśli option.dest nie wewnątrz self.defaults:
                self.defaults[option.dest] = Nic

        zwróć option

    definiuj add_options(self, option_list):
        dla option wewnątrz option_list:
            self.add_option(option)

    # -- Option query/removal methods ----------------------------------

    definiuj get_option(self, opt_str):
        zwróć (self._short_opt.get(opt_str) albo
                self._long_opt.get(opt_str))

    definiuj has_option(self, opt_str):
        zwróć (opt_str wewnątrz self._short_opt albo
                opt_str wewnątrz self._long_opt)

    definiuj remove_option(self, opt_str):
        option = self._short_opt.get(opt_str)
        jeśli option jest Nic:
            option = self._long_opt.get(opt_str)
        jeśli option jest Nic:
            podnieś BłądWartości("nie ma takiej opcji %r" % opt_str)

        dla opt wewnątrz option._short_opts:
            usuń self._short_opt[opt]
        dla opt wewnątrz option._long_opts:
            usuń self._long_opt[opt]
        option.container.option_list.remove(option)


    # -- Help-formatting methods ---------------------------------------

    definiuj format_option_help(self, formatter):
        jeśli nie self.option_list:
            zwróć ""
        result = []
        dla option wewnątrz self.option_list:
            jeśli nie option.help jest SUPPRESS_HELP:
                result.append(formatter.format_option(option))
        zwróć "".join(result)

    definiuj format_description(self, formatter):
        zwróć formatter.format_description(self.get_description())

    definiuj format_help(self, formatter):
        result = []
        jeśli self.description:
            result.append(self.format_description(formatter))
        jeśli self.option_list:
            result.append(self.format_option_help(formatter))
        zwróć "\n".join(result)


klasa OptionGroup (OptionContainer):

    definiuj __init__(self, parser, title, description=Nic):
        self.parser = parser
        OptionContainer.__init__(
            self, parser.option_class, parser.conflict_handler, description)
        self.title = title

    definiuj _create_option_list(self):
        self.option_list = []
        self._share_option_mappings(self.parser)

    definiuj set_title(self, title):
        self.title = title

    definiuj destroy(self):
        """see OptionParser.destroy()."""
        OptionContainer.destroy(self)
        usuń self.option_list

    # -- Help-formatting methods ---------------------------------------

    definiuj format_help(self, formatter):
        result = formatter.format_heading(self.title)
        formatter.indent()
        result += OptionContainer.format_help(self, formatter)
        formatter.dedent()
        zwróć result


klasa OptionParser (OptionContainer):

    """
    Class attributes:
      standard_option_list : [Option]
        list of standard options that will be accepted by all instances
        of this parser class (intended to be overridden by subclasses).

    Instance attributes:
      usage : string
        a usage string for your program.  Before it is displayed
        to the user, "%prog" will be expanded to the name of
        your program (self.prog or os.path.basename(sys.argv[0])).
      prog : string
        the name of the current program (to override
        os.path.basename(sys.argv[0])).
      description : string
        A paragraph of text giving a brief overview of your program.
        optparse reformats this paragraph to fit the current terminal
        width and prints it when the user requests help (after usage,
        but before the list of options).
      epilog : string
        paragraph of help text to print after option help

      option_groups : [OptionGroup]
        list of option groups in this parser (option groups are
        irrelevant for parsing the command-line, but very useful
        for generating help)

      allow_interspersed_args : bool = true
        if true, positional arguments may be interspersed with options.
        Assuming -a and -b each take a single argument, the command-line
          -ablah foo bar -bboo baz
        will be interpreted the same as
          -ablah -bboo -- foo bar baz
        If this flag were false, that command line would be interpreted as
          -ablah -- foo bar -bboo baz
        -- ie. we stop processing options as soon as we see the first
        non-option argument.  (This is the tradition followed by
        Python's getopt module, Perl's Getopt::Std, and other argument-
        parsing libraries, but it is generally annoying to users.)

      process_default_values : bool = true
        if true, option default values are processed similarly to option
        values from the command line: that is, they are passed to the
        type-checking function for the option's type (as long as the
        default value is a string).  (This really only matters if you
        have defined custom types; see SF bug #955889.)  Set it to false
        to restore the behaviour of Optik 1.4.1 and earlier.

      rargs : [string]
        the argument list currently being parsed.  Only set when
        parse_args() is active, and continually trimmed down as
        we consume arguments.  Mainly there for the benefit of
        callback options.
      largs : [string]
        the list of leftover arguments that we have skipped while
        parsing options.  If allow_interspersed_args is false, this
        list is always empty.
      values : Values
        the set of option values currently being accumulated.  Only
        set when parse_args() is active.  Also mainly for callbacks.

    Because of the 'rargs', 'largs', and 'values' attributes,
    OptionParser is not thread-safe.  If, for some perverse reason, you
    need to parse command-line arguments simultaneously in different
    threads, use different OptionParser instances.

    """

    standard_option_list = []

    definiuj __init__(self,
                 usage=Nic,
                 option_list=Nic,
                 option_class=Option,
                 version=Nic,
                 conflict_handler="error",
                 description=Nic,
                 formatter=Nic,
                 add_help_option=Prawda,
                 prog=Nic,
                 epilog=Nic):
        OptionContainer.__init__(
            self, option_class, conflict_handler, description)
        self.set_usage(usage)
        self.prog = prog
        self.version = version
        self.allow_interspersed_args = Prawda
        self.process_default_values = Prawda
        jeśli formatter jest Nic:
            formatter = IndentedHelpFormatter()
        self.formatter = formatter
        self.formatter.set_parser(self)
        self.epilog = epilog

        # Populate the option list; initial sources are the
        # standard_option_list class attribute, the 'option_list'
        # argument, and (if applicable) the _add_version_option() and
        # _add_help_option() methods.
        self._populate_option_list(option_list,
                                   add_help=add_help_option)

        self._init_parsing_state()


    definiuj destroy(self):
        """
        Declare that you are done with this OptionParser.  This cleans up
        reference cycles so the OptionParser (and all objects referenced by
        it) can be garbage-collected promptly.  After calling destroy(), the
        OptionParser is unusable.
        """
        OptionContainer.destroy(self)
        dla group wewnątrz self.option_groups:
            group.destroy()
        usuń self.option_list
        usuń self.option_groups
        usuń self.formatter


    # -- Private methods -----------------------------------------------
    # (used by our or OptionContainer's constructor)

    definiuj _create_option_list(self):
        self.option_list = []
        self.option_groups = []
        self._create_option_mappings()

    definiuj _add_help_option(self):
        self.add_option("-h", "--help",
                        action="help",
                        help=_("pokaż tę pomoc i zakończ"))

    definiuj _add_version_option(self):
        self.add_option("--version",
                        action="version",
                        help=_("pokaż numer wersji programu i zakończ"))

    definiuj _populate_option_list(self, option_list, add_help=Prawda):
        jeśli self.standard_option_list:
            self.add_options(self.standard_option_list)
        jeśli option_list:
            self.add_options(option_list)
        jeśli self.version:
            self._add_version_option()
        jeśli add_help:
            self._add_help_option()

    definiuj _init_parsing_state(self):
        # These are set in parse_args() for the convenience of callbacks.
        self.rargs = Nic
        self.largs = Nic
        self.values = Nic


    # -- Simple modifier methods ---------------------------------------

    definiuj set_usage(self, usage):
        jeśli usage jest Nic:
            self.usage = _("%prog [opcje]")
        albo_jeśli usage jest SUPPRESS_USAGE:
            self.usage = Nic
        # For backwards compatibility with Optik 1.3 and earlier.
        albo_jeśli usage.lower().startswith("usage: "):
            self.usage = usage[7:]
        inaczej:
            self.usage = usage

    definiuj enable_interspersed_args(self):
        """Set parsing to not stop on the first non-option, allowing
        interspersing switches with command arguments. This is the
        default behavior. See also disable_interspersed_args() and the
        class documentation description of the attribute
        allow_interspersed_args."""
        self.allow_interspersed_args = Prawda

    definiuj disable_interspersed_args(self):
        """Set parsing to stop on the first non-option. Use this if
        you have a command processor which runs another command that
        has options of its own and you want to make sure these options
        don't get confused.
        """
        self.allow_interspersed_args = Fałsz

    definiuj set_process_default_values(self, process):
        self.process_default_values = process

    definiuj set_default(self, dest, value):
        self.defaults[dest] = value

    definiuj set_defaults(self, **kwargs):
        self.defaults.update(kwargs)

    definiuj _get_all_options(self):
        options = self.option_list[:]
        dla group wewnątrz self.option_groups:
            options.extend(group.option_list)
        zwróć options

    definiuj get_default_values(self):
        jeśli nie self.process_default_values:
            # Old, pre-Optik 1.5 behaviour.
            zwróć Values(self.defaults)

        defaults = self.defaults.copy()
        dla option wewnątrz self._get_all_options():
            default = defaults.get(option.dest)
            jeśli jest_instancją(default, tekst):
                opt_str = option.get_opt_string()
                defaults[option.dest] = option.check_value(opt_str, default)

        zwróć Values(defaults)


    # -- OptionGroup methods -------------------------------------------

    definiuj add_option_group(self, *args, **kwargs):
        # XXX lots of overlap with OptionContainer.add_option()
        jeśli jest_instancją(args[0], tekst):
            group = OptionGroup(self, *args, **kwargs)
        albo_jeśli długość(args) == 1 oraz nie kwargs:
            group = args[0]
            jeśli nie jest_instancją(group, OptionGroup):
                podnieś BłądTypu("to nie instancja OptionGroup: %r" % group)
            jeśli group.parser jest nie self:
                podnieś BłądWartości("nieprawidłowy OptionGroup (nieprawidłowy parser)")
        inaczej:
            podnieś BłądTypu("nieprawidłowe argumenty")

        self.option_groups.append(group)
        zwróć group

    definiuj get_option_group(self, opt_str):
        option = (self._short_opt.get(opt_str) albo
                  self._long_opt.get(opt_str))
        jeśli option oraz option.container jest nie self:
            zwróć option.container
        zwróć Nic


    # -- Option-parsing methods ----------------------------------------

    definiuj _get_args(self, args):
        jeśli args jest Nic:
            zwróć sys.argv[1:]
        inaczej:
            zwróć args[:]              # don't modify caller's list

    definiuj parse_args(self, args=Nic, values=Nic):
        """
        parse_args(args : [string] = sys.argv[1:],
                   values : Values = None)
        -> (values : Values, args : [string])

        Parse the command-line options found in 'args' (default:
        sys.argv[1:]).  Any errors result in a call to 'error()', which
        by default prints the usage message to stderr and calls
        sys.exit() with an error message.  On success returns a pair
        (values, args) where 'values' is a Values instance (with all
        your option values) and 'args' is the list of arguments left
        over after parsing options.
        """
        rargs = self._get_args(args)
        jeśli values jest Nic:
            values = self.get_default_values()

        # Store the halves of the argument list as attributes for the
        # convenience of callbacks:
        #   rargs
        #     the rest of the command-line (the "r" stands for
        #     "remaining" or "right-hand")
        #   largs
        #     the leftover arguments -- ie. what's left after removing
        #     options and their arguments (the "l" stands for "leftover"
        #     or "left-hand")
        self.rargs = rargs
        self.largs = largs = []
        self.values = values

        spróbuj:
            self._process_args(largs, rargs, values)
        wyjąwszy (BadOptionError, OptionValueError) jako err:
            self.error(tekst(err))

        args = largs + rargs
        zwróć self.check_values(values, args)

    definiuj check_values(self, values, args):
        """
        check_values(values : Values, args : [string])
        -> (values : Values, args : [string])

        Check that the supplied option values and leftover arguments are
        valid.  Returns the option values and leftover arguments
        (possibly adjusted, possibly completely new -- whatever you
        like).  Default implementation just returns the passed-in
        values; subclasses may override as desired.
        """
        zwróć (values, args)

    definiuj _process_args(self, largs, rargs, values):
        """_process_args(largs : [string],
                         rargs : [string],
                         values : Values)

        Process command-line arguments and populate 'values', consuming
        options and arguments from 'rargs'.  If 'allow_interspersed_args' is
        false, stop at the first non-option argument.  If true, accumulate any
        interspersed non-option arguments in 'largs'.
        """
        dopóki rargs:
            arg = rargs[0]
            # We handle bare "--" explicitly, and bare "-" is handled by the
            # standard arg handler since the short arg case ensures that the
            # len of the opt string is greater than 1.
            jeśli arg == "--":
                usuń rargs[0]
                zwróć
            albo_jeśli arg[0:2] == "--":
                # process a single long option (possibly with value(s))
                self._process_long_opt(rargs, values)
            albo_jeśli arg[:1] == "-" oraz długość(arg) > 1:
                # process a cluster of short options (possibly with
                # value(s) for the last one only)
                self._process_short_opts(rargs, values)
            albo_jeśli self.allow_interspersed_args:
                largs.append(arg)
                usuń rargs[0]
            inaczej:
                zwróć                  # stop now, leave this arg in rargs

        # Say this is the original argument list:
        # [arg0, arg1, ..., arg(i-1), arg(i), arg(i+1), ..., arg(N-1)]
        #                            ^
        # (we are about to process arg(i)).
        #
        # Then rargs is [arg(i), ..., arg(N-1)] and largs is a *subset* of
        # [arg0, ..., arg(i-1)] (any options and their arguments will have
        # been removed from largs).
        #
        # The while loop will usually consume 1 or more arguments per pass.
        # If it consumes 1 (eg. arg is an option that takes no arguments),
        # then after _process_arg() is done the situation is:
        #
        #   largs = subset of [arg0, ..., arg(i)]
        #   rargs = [arg(i+1), ..., arg(N-1)]
        #
        # If allow_interspersed_args is false, largs will always be
        # *empty* -- still a subset of [arg0, ..., arg(i-1)], but
        # not a very interesting subset!

    definiuj _match_long_opt(self, opt):
        """_match_long_opt(opt : string) -> string

        Determine which long option string 'opt' matches, ie. which one
        it is an unambiguous abbreviation for.  Raises BadOptionError if
        'opt' doesn't unambiguously match any long option string.
        """
        zwróć _match_abbrev(opt, self._long_opt)

    definiuj _process_long_opt(self, rargs, values):
        arg = rargs.pop(0)

        # Value explicitly attached to arg?  Pretend it's the next
        # argument.
        jeśli "=" wewnątrz arg:
            (opt, next_arg) = arg.split("=", 1)
            rargs.insert(0, next_arg)
            had_explicit_value = Prawda
        inaczej:
            opt = arg
            had_explicit_value = Fałsz

        opt = self._match_long_opt(opt)
        option = self._long_opt[opt]
        jeśli option.takes_value():
            nargs = option.nargs
            jeśli długość(rargs) < nargs:
                self.error(ngettext(
                    "opcja %(option)s wymaga %(number)d argument",
                    "opcja %(option)s wymaga %(number)d argumentów",
                    nargs) % {"option": opt, "number": nargs})
            albo_jeśli nargs == 1:
                value = rargs.pop(0)
            inaczej:
                value = krotka(rargs[0:nargs])
                usuń rargs[0:nargs]

        albo_jeśli had_explicit_value:
            self.error(_("opcja %s nie przyjmuje wartości") % opt)

        inaczej:
            value = Nic

        option.process(opt, value, values, self)

    definiuj _process_short_opts(self, rargs, values):
        arg = rargs.pop(0)
        stop = Fałsz
        i = 1
        dla ch wewnątrz arg[1:]:
            opt = "-" + ch
            option = self._short_opt.get(opt)
            i += 1                      # we have consumed a character

            jeśli nie option:
                podnieś BadOptionError(opt)
            jeśli option.takes_value():
                # Any characters left in arg?  Pretend they're the
                # next arg, and stop consuming characters of arg.
                jeśli i < długość(arg):
                    rargs.insert(0, arg[i:])
                    stop = Prawda

                nargs = option.nargs
                jeśli długość(rargs) < nargs:
                    self.error(ngettext(
                        "opcja %(option)s wymaga %(number)d argument",
                        "opcja %(option)s wymaga %(number)d argumentów",
                        nargs) % {"option": opt, "number": nargs})
                albo_jeśli nargs == 1:
                    value = rargs.pop(0)
                inaczej:
                    value = krotka(rargs[0:nargs])
                    usuń rargs[0:nargs]

            inaczej:                       # option doesn't take a value
                value = Nic

            option.process(opt, value, values, self)

            jeśli stop:
                przerwij


    # -- Feedback methods ----------------------------------------------

    definiuj get_prog_name(self):
        jeśli self.prog jest Nic:
            zwróć os.path.basename(sys.argv[0])
        inaczej:
            zwróć self.prog

    definiuj expand_prog_name(self, s):
        zwróć s.replace("%prog", self.get_prog_name())

    definiuj get_description(self):
        zwróć self.expand_prog_name(self.description)

    definiuj exit(self, status=0, msg=Nic):
        jeśli msg:
            sys.stderr.write(msg)
        sys.exit(status)

    definiuj error(self, msg):
        """error(msg : string)

        Print a usage message incorporating 'msg' to stderr and exit.
        If you override this in a subclass, it should not return -- it
        should either exit or raise an exception.
        """
        self.print_usage(sys.stderr)
        self.exit(2, "%s: błąd: %s\n" % (self.get_prog_name(), msg))

    definiuj get_usage(self):
        jeśli self.usage:
            zwróć self.formatter.format_usage(
                self.expand_prog_name(self.usage))
        inaczej:
            zwróć ""

    definiuj print_usage(self, file=Nic):
        """print_usage(file : file = stdout)

        Print the usage message for the current program (self.usage) to
        'file' (default stdout).  Any occurrence of the string "%prog" in
        self.usage is replaced with the name of the current program
        (basename of sys.argv[0]).  Does nothing if self.usage is empty
        or not defined.
        """
        jeśli self.usage:
            wyświetl(self.get_usage(), file=file)

    definiuj get_version(self):
        jeśli self.version:
            zwróć self.expand_prog_name(self.version)
        inaczej:
            zwróć ""

    definiuj print_version(self, file=Nic):
        """print_version(file : file = stdout)

        Print the version message for this program (self.version) to
        'file' (default stdout).  As with print_usage(), any occurrence
        of "%prog" in self.version is replaced by the current program's
        name.  Does nothing if self.version is empty or undefined.
        """
        jeśli self.version:
            wyświetl(self.get_version(), file=file)

    definiuj format_option_help(self, formatter=Nic):
        jeśli formatter jest Nic:
            formatter = self.formatter
        formatter.store_option_strings(self)
        result = []
        result.append(formatter.format_heading(_("Options")))
        formatter.indent()
        jeśli self.option_list:
            result.append(OptionContainer.format_option_help(self, formatter))
            result.append("\n")
        dla group wewnątrz self.option_groups:
            result.append(group.format_help(formatter))
            result.append("\n")
        formatter.dedent()
        # Drop the last "\n", or the header if no options or option groups:
        zwróć "".join(result[:-1])

    definiuj format_epilog(self, formatter):
        zwróć formatter.format_epilog(self.epilog)

    definiuj format_help(self, formatter=Nic):
        jeśli formatter jest Nic:
            formatter = self.formatter
        result = []
        jeśli self.usage:
            result.append(self.get_usage() + "\n")
        jeśli self.description:
            result.append(self.format_description(formatter) + "\n")
        result.append(self.format_option_help(formatter))
        result.append(self.format_epilog(formatter))
        zwróć "".join(result)

    definiuj print_help(self, file=Nic):
        """print_help(file : file = stdout)

        Print an extended help message, listing all options and any
        help text provided with them, to 'file' (default stdout).
        """
        jeśli file jest Nic:
            file = sys.stdout
        file.write(self.format_help())

# class OptionParser


definiuj _match_abbrev(s, wordmap):
    """_match_abbrev(s : string, wordmap : {string : Option}) -> string

    Return the string key in 'wordmap' for which 's' is an unambiguous
    abbreviation.  If 's' is found to be ambiguous or doesn't match any of
    'words', raise BadOptionError.
    """
    # Is there an exact match?
    jeśli s wewnątrz wordmap:
        zwróć s
    inaczej:
        # Isolate all words with s as a prefix.
        possibilities = [word dla word wewnątrz wordmap.keys()
                         jeśli word.startswith(s)]
        # No exact match, so there had better be just one possibility.
        jeśli długość(possibilities) == 1:
            zwróć possibilities[0]
        albo_jeśli nie possibilities:
            podnieś BadOptionError(s)
        inaczej:
            # More than one possible completion: ambiguous prefix.
            possibilities.sort()
            podnieś AmbiguousOptionError(s, possibilities)


# Some day, there might be many Option classes.  As of Optik 1.3, the
# preferred way to instantiate Options is indirectly, via make_option(),
# which will become a factory function when there are many Option
# classes.
make_option = Option


definiuj __getattr__(name):
    jeśli name == "__version__":
        od warnings importuj _deprecated

        _deprecated("__version__", remove=(3, 20))
        zwróć "1.5.3"  # Do not change
    podnieś BłądAtrybutu(f"moduł {__name__!r} nie ma atrybutu {name!r}")
