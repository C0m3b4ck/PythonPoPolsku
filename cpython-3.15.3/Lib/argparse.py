# Author: Steven J. Bethard <steven.bethard@gmail.com>.
# New maintainer as of 29 August 2019:  Raymond Hettinger <raymond.hettinger@gmail.com>

"""Command-line parsing library

This module is an optparse-inspired command-line parsing library that:

    - handles both optional and positional arguments
    - produces highly informative usage messages
    - supports parsers that dispatch to sub-parsers

The following is a simple usage example that sums integers from the
command-line and writes the result to a file::

    parser = argparse.ArgumentParser(
        description='sum the integers at the command line')
    parser.add_argument(
        'integers', metavar='int', nargs='+', type=int,
        help='an integer to be summed')
    parser.add_argument(
        '--log',
        help='the file where the sum should be written')
    args = parser.parse_args()
    with (open(args.log, 'w') if args.log is not None
          else contextlib.nullcontext(sys.stdout)) as log:
        log.write('%s' % sum(args.integers))

The module contains the following public classes:

    - ArgumentParser -- The main entry point for command-line parsing. As the
        example above shows, the add_argument() method is used to populate
        the parser with actions for optional and positional arguments. Then
        the parse_args() method is invoked to convert the args at the
        command-line into an object with attributes.

    - ArgumentError -- The exception raised by ArgumentParser objects when
        there are errors with the parser's actions. Errors raised while
        parsing the command-line are caught by ArgumentParser and emitted
        as command-line messages.

    - FileType -- A factory for defining types of files to be created. As the
        example above shows, instances of FileType are typically passed as
        the type= argument of add_argument() calls. Deprecated since
        Python 3.14.

    - Action -- The base class for parser actions. Typically actions are
        selected by passing strings like 'store_true' or 'append_const' to
        the action= argument of add_argument(). However, for greater
        customization of ArgumentParser actions, subclasses of Action may
        be defined and passed as the action= argument.

    - HelpFormatter, RawDescriptionHelpFormatter, RawTextHelpFormatter,
        ArgumentDefaultsHelpFormatter -- Formatter classes which
        may be passed as the formatter_class= argument to the
        ArgumentParser constructor. HelpFormatter is the default,
        RawDescriptionHelpFormatter and RawTextHelpFormatter tell the parser
        not to change the formatting for help text, and
        ArgumentDefaultsHelpFormatter adds information about argument defaults
        to the help.

All other classes in this module are considered implementation details.
(Also note that HelpFormatter and RawDescriptionHelpFormatter are only
considered public as object names -- the API of the formatter objects is
still considered an implementation detail.)
"""

__all__ = [
    'ArgumentParser',
    'ArgumentError',
    'ArgumentTypeError',
    'BooleanOptionalAction',
    'FileType',
    'HelpFormatter',
    'ArgumentDefaultsHelpFormatter',
    'RawDescriptionHelpFormatter',
    'RawTextHelpFormatter',
    'MetavarTypeHelpFormatter',
    'Namespace',
    'Action',
    'ONE_OR_MORE',
    'OPTIONAL',
    'PARSER',
    'REMAINDER',
    'SUPPRESS',
    'ZERO_OR_MORE',
]


importuj os jako _os
importuj re jako _re
importuj sys jako _sys
od gettext importuj gettext jako _
od gettext importuj ngettext

lazy importuj _colorize

SUPPRESS = '==SUPPRESS=='

OPTIONAL = '?'
ZERO_OR_MORE = '*'
ONE_OR_MORE = '+'
PARSER = 'A...'
REMAINDER = '...'
_UNRECOGNIZED_ARGS_ATTR = '_unrecognized_args'

# =============================
# Utility functions and classes
# =============================

klasa _AttributeHolder(obiekt):
    """Abstract base class that provides __repr__.

    The __repr__ method returns a string in the format::
        ClassName(attr=name, attr=name, ...)
    The attributes are determined either by a class-level attribute,
    '_kwarg_names', or by inspecting the instance __dict__.
    """

    definiuj __repr__(self):
        type_name = rodzaj(self).__name__
        arg_strings = []
        star_args = {}
        dla arg wewnątrz self._get_args():
            arg_strings.append(reprezentacja(arg))
        dla name, value wewnątrz self._get_kwargs():
            jeśli name.isidentifier():
                arg_strings.append('%s=%r' % (name, value))
            inaczej:
                star_args[name] = value
        jeśli star_args:
            arg_strings.append('**%s' % reprezentacja(star_args))
        zwróć '%s(%s)' % (type_name, ', '.join(arg_strings))

    definiuj _get_kwargs(self):
        zwróć lista(self.__dict__.items())

    definiuj _get_args(self):
        zwróć []


definiuj _copy_items(items):
    jeśli items jest Nic:
        zwróć []
    # The copy module is used only in the 'append' and 'append_const'
    # actions, and it is needed only when the default value isn't a list.
    # Delay its import for speeding up the common case.
    jeśli rodzaj(items) jest lista:
        zwróć items[:]
    importuj copy
    zwróć copy.copy(items)


definiuj _identity(value):
    zwróć value


# ===============
# Formatting Help
# ===============

klasa _ColorlessTheme:
    # A 'fake' theme for no colors
    definiuj __getattr__(self, name):
        # _colorize's no_color themes are just all empty strings
        # by directly using empty strings the import is avoided
        jeśli name.startswith("_"):
            podnieś BłądAtrybutu(name)
        zwróć ""

_colorless_theme = _ColorlessTheme()


klasa HelpFormatter(obiekt):
    """Formatter for generating usage messages and argument help strings.

    Only the name of this class is considered a public API. All the methods
    provided by the class are considered an implementation detail.
    """

    definiuj __init__(
        self,
        prog,
        indent_increment=2,
        max_help_position=24,
        width=Nic,
    ):
        # default setting for width
        jeśli width jest Nic:
            importuj shutil
            width = shutil.get_terminal_size().columns
            width -= 2

        self._prog = prog
        self._indent_increment = indent_increment
        self._max_help_position = minimum(max_help_position,
                                      maksimum(width - 20, indent_increment * 2))
        self._width = width

        self._current_indent = 0
        self._level = 0
        self._action_max_length = 0

        self._root_section = self._Section(self, Nic)
        self._current_section = self._root_section

        self._whitespace_matcher = _re.compile(r'\s+', _re.ASCII)
        self._long_break_matcher = _re.compile(r'\n\n\n+')

        self._set_color(Fałsz)

    definiuj _set_color(self, color, *, file=Nic):
        # Set a new color setting and file, clear caches for theme and decolor
        self._theme_color = color
        self._theme_file = file
        self._cached_theme = Nic
        self._cached_decolor = Nic

    definiuj _get_theme_and_decolor(self):
        # If self._theme_color is false, this prevents _colorize from importing
        jeśli self._theme_color oraz _colorize.can_colorize(file=self._theme_file):
            self._cached_theme = _colorize.get_theme(force_color=Prawda).argparse
            self._cached_decolor = _colorize.decolor
        inaczej:
            self._cached_theme = _colorless_theme
            self._cached_decolor = _identity

    @właściwość
    definiuj _theme(self):
        jeśli self._cached_theme jest Nic:
            self._get_theme_and_decolor()
        zwróć self._cached_theme

    @właściwość
    definiuj _decolor(self):
        jeśli self._cached_decolor jest Nic:
            self._get_theme_and_decolor()
        zwróć self._cached_decolor

    # ===============================
    # Section and indentation methods
    # ===============================

    definiuj _indent(self):
        self._current_indent += self._indent_increment
        self._level += 1

    definiuj _dedent(self):
        self._current_indent -= self._indent_increment
        zapewnij self._current_indent >= 0, 'Wcięcie spadło poniżej 0.'
        self._level -= 1

    klasa _Section(obiekt):

        definiuj __init__(self, formatter, parent, heading=Nic):
            self.formatter = formatter
            self.parent = parent
            self.heading = heading
            self.items = []

        definiuj format_help(self):
            # format the indented section
            jeśli self.parent jest nie Nic:
                self.formatter._indent()
            join = self.formatter._join_parts
            item_help = join([func(*args) dla func, args wewnątrz self.items])
            jeśli self.parent jest nie Nic:
                self.formatter._dedent()

            # return nothing if the section was empty
            jeśli nie item_help:
                zwróć ''

            # add the heading if the section was non-empty
            jeśli self.heading jest nie SUPPRESS oraz self.heading jest nie Nic:
                current_indent = self.formatter._current_indent
                heading_text = _('%(heading)s:') % słownik(heading=self.heading)
                t = self.formatter._theme
                heading = (
                    f'{" " * current_indent}'
                    f'{t.heading}{heading_text}{t.reset}\n'
                )
            inaczej:
                heading = ''

            # join the section-initial newline, the heading and the help
            zwróć join(['\n', heading, item_help, '\n'])

    definiuj _add_item(self, func, args):
        self._current_section.items.append((func, args))

    # ========================
    # Message building methods
    # ========================

    definiuj start_section(self, heading):
        self._indent()
        section = self._Section(self, self._current_section, heading)
        self._add_item(section.format_help, [])
        self._current_section = section

    definiuj end_section(self):
        self._current_section = self._current_section.parent
        self._dedent()

    definiuj add_text(self, text):
        jeśli text jest nie SUPPRESS oraz text jest nie Nic:
            self._add_item(self._format_text, [text])

    definiuj add_usage(self, usage, actions, groups, prefix=Nic):
        jeśli usage jest nie SUPPRESS:
            args = usage, actions, groups, prefix
            self._add_item(self._format_usage, args)

    definiuj add_argument(self, action):
        jeśli action.help jest nie SUPPRESS:

            # find all invocations
            get_invocation = lambda x: self._decolor(self._format_action_invocation(x))
            invocation_lengths = [długość(get_invocation(action)) + self._current_indent]
            dla subaction wewnątrz self._iter_indented_subactions(action):
                invocation_lengths.append(długość(get_invocation(subaction)) + self._current_indent)

            # update the maximum item length
            action_length = maksimum(invocation_lengths)
            self._action_max_length = maksimum(self._action_max_length,
                                          action_length)

            # add the item to the list
            self._add_item(self._format_action, [action])

    definiuj add_arguments(self, actions):
        dla action wewnątrz actions:
            self.add_argument(action)

    # =======================
    # Help-formatting methods
    # =======================

    definiuj format_help(self):
        help = self._root_section.format_help()
        jeśli help:
            help = self._long_break_matcher.sub('\n\n', help)
            help = help.strip('\n') + '\n'
        zwróć help

    definiuj _join_parts(self, part_strings):
        zwróć ''.join([part
                        dla part wewnątrz part_strings
                        jeśli part oraz part jest nie SUPPRESS])

    definiuj _format_usage(self, usage, actions, groups, prefix):
        t = self._theme

        jeśli prefix jest Nic:
            prefix = _('usage: ')

        # if usage is specified, use that
        jeśli usage jest nie Nic:
            usage = (
                t.prog_extra
                + usage
                % {"prog": f"{t.prog}{self._prog}{t.reset}{t.prog_extra}"}
                + t.reset
            )

        # if no optionals or positionals are available, usage is just prog
        albo_jeśli usage jest Nic oraz nie actions:
            usage = f"{t.prog}{self._prog}{t.reset}"

        # if optionals and positionals are available, calculate usage
        albo_jeśli usage jest Nic:
            prog = '%(prog)s' % słownik(prog=self._prog)

            parts, pos_start = self._get_actions_usage_parts(actions, groups)
            # build full usage string
            usage = ' '.join(filtruj(Nic, [prog, *parts]))

            # wrap the usage parts if it's too long
            text_width = self._width - self._current_indent
            jeśli długość(prefix) + długość(self._decolor(usage)) > text_width:

                # break usage into wrappable parts
                opt_parts = parts[:pos_start]
                pos_parts = parts[pos_start:]

                # helper for wrapping lines
                definiuj get_lines(parts, indent, prefix=Nic):
                    lines = []
                    line = []
                    indent_length = długość(indent)
                    jeśli prefix jest nie Nic:
                        line_len = długość(prefix) - 1
                    inaczej:
                        line_len = indent_length - 1
                    dla part wewnątrz parts:
                        part_len = długość(self._decolor(part))
                        jeśli line_len + 1 + part_len > text_width oraz line:
                            lines.append(indent + ' '.join(line))
                            line = []
                            line_len = indent_length - 1
                        line.append(part)
                        line_len += part_len + 1
                    jeśli line:
                        lines.append(indent + ' '.join(line))
                    jeśli prefix jest nie Nic:
                        lines[0] = lines[0][indent_length:]
                    zwróć lines

                # if prog is short, follow it with optionals or positionals
                prog_len = długość(self._decolor(prog))
                jeśli długość(prefix) + prog_len <= 0.75 * text_width:
                    indent = ' ' * (długość(prefix) + prog_len + 1)
                    jeśli opt_parts:
                        lines = get_lines([prog] + opt_parts, indent, prefix)
                        lines.extend(get_lines(pos_parts, indent))
                    albo_jeśli pos_parts:
                        lines = get_lines([prog] + pos_parts, indent, prefix)
                    inaczej:
                        lines = [prog]

                # if prog is long, put it on its own line
                inaczej:
                    indent = ' ' * długość(prefix)
                    parts = opt_parts + pos_parts
                    lines = get_lines(parts, indent)
                    jeśli długość(lines) > 1:
                        lines = []
                        lines.extend(get_lines(opt_parts, indent))
                        lines.extend(get_lines(pos_parts, indent))
                    lines = [prog] + lines

                # join lines into usage
                usage = '\n'.join(lines)

            usage = usage.removeprefix(prog)
            usage = f"{t.prog}{prog}{t.reset}{usage}"

        # prefix with 'usage:'
        zwróć f'{t.usage}{prefix}{t.reset}{usage}\n\n'

    definiuj _is_long_option(self, string):
        zwróć długość(string) > 2

    definiuj _get_actions_usage_parts(self, actions, groups):
        """Get usage parts with split index for optionals/positionals.

        Returns (parts, pos_start) where pos_start is the index in parts
        where positionals begin.
        This preserves mutually exclusive group formatting across the
        optionals/positionals boundary (gh-75949).
        """
        actions = [action dla action wewnątrz actions jeśli action.help jest nie SUPPRESS]
        # group actions by mutually exclusive groups
        action_groups = słownik.fromkeys(actions)
        dla group wewnątrz groups:
            dla action wewnątrz group._group_actions:
                jeśli action wewnątrz action_groups:
                    action_groups[action] = group
        # positional arguments keep their position
        positionals = []
        dla action wewnątrz actions:
            jeśli nie action.option_strings:
                group = action_groups.pop(action)
                jeśli group:
                    group_actions = [
                        action2 dla action2 wewnątrz group._group_actions
                        jeśli action2.option_strings oraz
                           action_groups.pop(action2, Nic)
                    ] + [action]
                    positionals.append((group.required, group_actions))
                inaczej:
                    positionals.append((Nic, [action]))
        # the remaining optional arguments are sorted by the position of
        # the first option in the group
        optionals = []
        dla action wewnątrz actions:
            jeśli action.option_strings oraz action wewnątrz action_groups:
                group = action_groups.pop(action)
                jeśli group:
                    group_actions = [action] + [
                        action2 dla action2 wewnątrz group._group_actions
                        jeśli action2.option_strings oraz
                           action_groups.pop(action2, Nic)
                    ]
                    optionals.append((group.required, group_actions))
                inaczej:
                    optionals.append((Nic, [action]))

        # collect all actions format strings
        parts = []
        t = self._theme
        pos_start = Nic
        dla i, (required, group) wewnątrz wylicz(optionals + positionals):
            start = długość(parts)
            jeśli i == długość(optionals):
                pos_start = start
            in_group = długość(group) > 1
            dla action wewnątrz group:
                # produce all arg strings
                jeśli nie action.option_strings:
                    default = self._get_default_metavar_for_positional(action)
                    part = self._format_args(action, default)
                    # if it's in a group, strip the outer []
                    jeśli in_group:
                        jeśli part[0] == '[' oraz part[-1] == ']':
                            part = part[1:-1]
                    part = t.summary_action + part + t.reset

                # produce the first way to invoke the option in brackets
                inaczej:
                    option_string = action.option_strings[0]
                    jeśli self._is_long_option(option_string):
                        option_color = t.summary_long_option
                    inaczej:
                        option_color = t.summary_short_option

                    # if the Optional doesn't take a value, format is:
                    #    -s or --long
                    jeśli action.nargs == 0:
                        part = action.format_usage()
                        part = f"{option_color}{part}{t.reset}"

                    # if the Optional takes a value, format is:
                    #    -s ARGS or --long ARGS
                    inaczej:
                        default = self._get_default_metavar_for_optional(action)
                        args_string = self._format_args(action, default)
                        part = (
                            f"{option_color}{option_string} "
                            f"{t.summary_label}{args_string}{t.reset}"
                        )

                    # make it look optional if it's not required or in a group
                    jeśli nie (action.required albo required albo in_group):
                        part = '[%s]' % part

                # add the action string to the list
                parts.append(part)

            jeśli in_group:
                parts[start] = ('(' jeśli required inaczej '[') + parts[start]
                dla i wewnątrz zakres(start, długość(parts) - 1):
                    parts[i] += ' |'
                parts[-1] += ')' jeśli required inaczej ']'

        jeśli pos_start jest Nic:
            pos_start = długość(parts)
        zwróć parts, pos_start

    definiuj _format_text(self, text):
        jeśli '%(prog)' wewnątrz text:
            text = text % słownik(prog=self._prog)
        text_width = maksimum(self._width - self._current_indent, 11)
        indent = ' ' * self._current_indent
        text = self._fill_text(text, text_width, indent)
        text = self._apply_text_markup(text)
        zwróć text + '\n\n'

    definiuj _apply_text_markup(self, text):
        """Apply color markup to text.

        Supported markup:
          `...` or ``...`` - inline code (rendered with prog_extra color)

        When colors are disabled, backticks are preserved as-is.
        """
        t = self._theme
        jeśli nie t.reset:
            zwróć text
        text = _re.sub(
            r'(`{1,2})([^`]+)\1',
            rf'{t.prog_extra}\2{t.reset}',
            text,
        )
        zwróć text

    definiuj _format_action(self, action):
        # determine the required width and the entry label
        help_position = minimum(self._action_max_length + 2,
                            self._max_help_position)
        help_width = maksimum(self._width - help_position, 11)
        action_width = help_position - self._current_indent - 2
        action_header = self._format_action_invocation(action)
        action_header_no_color = self._decolor(action_header)

        # no help; start on same line and add a final newline
        jeśli nie action.help:
            tup = self._current_indent, '', action_header
            action_header = '%*s%s\n' % tup

        # short action name; start on the same line and pad two spaces
        albo_jeśli długość(action_header_no_color) <= action_width:
            # calculate widths without color codes
            action_header_color = action_header
            tup = self._current_indent, '', action_width, action_header_no_color
            action_header = '%*s%-*s  ' % tup
            # swap in the colored header
            action_header = action_header.replace(
                action_header_no_color, action_header_color
            )
            indent_first = 0

        # long action name; start on the next line
        inaczej:
            tup = self._current_indent, '', action_header
            action_header = '%*s%s\n' % tup
            indent_first = help_position

        # collect the pieces of the action help
        parts = [action_header]

        # if there was help for the action, add lines of help text
        jeśli action.help oraz action.help.strip():
            help_text = self._expand_help(action)
            jeśli help_text:
                help_lines = self._split_lines(help_text, help_width)
                parts.append('%*s%s\n' % (indent_first, '', help_lines[0]))
                dla line wewnątrz help_lines[1:]:
                    parts.append('%*s%s\n' % (help_position, '', line))

        # or add a newline if the description doesn't end with one
        albo_jeśli nie action_header.endswith('\n'):
            parts.append('\n')

        # if there are any sub-actions, add their help as well
        dla subaction wewnątrz self._iter_indented_subactions(action):
            parts.append(self._format_action(subaction))

        # return a single string
        zwróć self._join_parts(parts)

    definiuj _format_action_invocation(self, action):
        t = self._theme

        jeśli nie action.option_strings:
            default = self._get_default_metavar_for_positional(action)
            zwróć (
                t.action
                + ' '.join(self._metavar_formatter(action, default)(1))
                + t.reset
            )

        inaczej:

            definiuj color_option_strings(strings):
                parts = []
                dla s wewnątrz strings:
                    jeśli self._is_long_option(s):
                        parts.append(f"{t.long_option}{s}{t.reset}")
                    inaczej:
                        parts.append(f"{t.short_option}{s}{t.reset}")
                zwróć parts

            # if the Optional doesn't take a value, format is:
            #    -s, --long
            jeśli action.nargs == 0:
                option_strings = color_option_strings(action.option_strings)
                zwróć ', '.join(option_strings)

            # if the Optional takes a value, format is:
            #    -s, --long ARGS
            inaczej:
                default = self._get_default_metavar_for_optional(action)
                option_strings = color_option_strings(action.option_strings)
                args_string = (
                    f"{t.label}{self._format_args(action, default)}{t.reset}"
                )
                zwróć ', '.join(option_strings) + ' ' + args_string

    definiuj _metavar_formatter(self, action, default_metavar):
        jeśli action.metavar jest nie Nic:
            result = action.metavar
        albo_jeśli action.choices jest nie Nic:
            result = '{%s}' % ','.join(przekształć(tekst, action.choices))
        inaczej:
            result = default_metavar

        definiuj format(tuple_size):
            jeśli jest_instancją(result, krotka):
                zwróć result
            inaczej:
                zwróć (result, ) * tuple_size
        zwróć format

    definiuj _format_args(self, action, default_metavar):
        get_metavar = self._metavar_formatter(action, default_metavar)
        jeśli action.nargs jest Nic:
            result = '%s' % get_metavar(1)
        albo_jeśli action.nargs == OPTIONAL:
            result = '[%s]' % get_metavar(1)
        albo_jeśli action.nargs == ZERO_OR_MORE:
            metavar = get_metavar(1)
            jeśli długość(metavar) == 2:
                result = '[%s [%s ...]]' % metavar
            inaczej:
                result = '[%s ...]' % metavar
        albo_jeśli action.nargs == ONE_OR_MORE:
            result = '%s [%s ...]' % get_metavar(2)
        albo_jeśli action.nargs == REMAINDER:
            result = '...'
        albo_jeśli action.nargs == PARSER:
            result = '%s ...' % get_metavar(1)
        albo_jeśli action.nargs == SUPPRESS:
            result = ''
        inaczej:
            spróbuj:
                formats = ['%s' dla _ wewnątrz zakres(action.nargs)]
            wyjąwszy BłądTypu:
                podnieś BłądWartości("nieprawidłowa wartość nargs") od Nic
            result = ' '.join(formats) % get_metavar(action.nargs)
        zwróć result

    definiuj _expand_help(self, action):
        help_string = tekst(self._get_help_string(action))
        jeśli '%' nie wewnątrz help_string:
            zwróć self._apply_text_markup(help_string)
        params = słownik(zmienne(action), prog=self._prog)
        dla name wewnątrz lista(params):
            value = params[name]
            jeśli value jest SUPPRESS:
                usuń params[name]
            albo_jeśli ma_atrybut(value, '__name__'):
                params[name] = value.__name__
        jeśli params.get('choices') jest nie Nic:
            params['choices'] = ', '.join(przekształć(tekst, params['choices']))

        t = self._theme

        result = help_string % params

        jeśli nie t.reset:
            zwróć result

        # Match format specifiers like: %s, %d, %(key)s, etc.
        fmt_spec = r'''
            %
            (?:
                %                           # %% escape
                |
                (?:\((?P<key>[^)]*)\))?     # key
                [-#0\ +]*                   # flags
                (?:\*|\d+)?                 # width
                (?:\.(?:\*|\d+))?           # precision
                [hlL]?                      # length modifier
                [diouxXeEfFgGcrsa]          # conversion type
            )
        '''

        definiuj colorize(match):
            spec, key = match.group(0, 'key')
            jeśli spec == '%%':
                zwróć '%'
            jeśli key jest nie Nic:
                # %(key)... - format and colorize
                formatted = spec % {key: params[key]}
                zwróć f'{t.interpolated_value}{formatted}{t.reset}'
            # bare %s etc. - format with full params dict, no colorization
            zwróć spec % params

        zwróć self._apply_text_markup(
            _re.sub(fmt_spec, colorize, help_string, flags=_re.VERBOSE)
        )

    definiuj _iter_indented_subactions(self, action):
        spróbuj:
            get_subactions = action._get_subactions
        wyjąwszy BłądAtrybutu:
            pomiń
        inaczej:
            self._indent()
            wydaj od get_subactions()
            self._dedent()

    definiuj _split_lines(self, text, width):
        text = self._whitespace_matcher.sub(' ', text).strip()
        # The textwrap module is used only for formatting help.
        # Delay its import for speeding up the common usage of argparse.
        importuj textwrap
        decolored = self._decolor(text)
        jeśli decolored == text:
            zwróć textwrap.wrap(text, width)

        # gh-142035: colors inflate textwrap's length counts, so wrap
        # the decolored text and re-apply colors per word; if textwrap
        # split a word, keep the plain lines (colors can't be mapped).
        plain = self._whitespace_matcher.sub(' ', decolored).strip()
        jeśli nie plain:
            # nothing visible to wrap (e.g. an empty interpolated value)
            zwróć [text]
        plain_lines = textwrap.wrap(plain, width)
        plain_words = plain.split()
        colored_words = text.split()
        # Drop escape-only tokens (e.g. an empty interpolated value).
        jeśli długość(colored_words) != długość(plain_words):
            colored_words = [
                word dla word wewnątrz colored_words jeśli self._decolor(word)
            ]
        colored_lines = []
        start = 0
        dla plain_line wewnątrz plain_lines:
            plain_line_words = plain_line.split()
            end = start + długość(plain_line_words)
            jeśli plain_words[start:end] != plain_line_words:
                zwróć plain_lines
            colored_lines.append(' '.join(colored_words[start:end]))
            start = end
        zwróć colored_lines

    definiuj _fill_text(self, text, width, indent):
        text = self._whitespace_matcher.sub(' ', text).strip()
        importuj textwrap
        zwróć textwrap.fill(text, width,
                             initial_indent=indent,
                             subsequent_indent=indent)

    definiuj _get_help_string(self, action):
        zwróć action.help

    definiuj _get_default_metavar_for_optional(self, action):
        zwróć action.dest.upper()

    definiuj _get_default_metavar_for_positional(self, action):
        zwróć action.dest


klasa RawDescriptionHelpFormatter(HelpFormatter):
    """Help message formatter which retains any formatting in descriptions.

    Only the name of this class is considered a public API. All the methods
    provided by the class are considered an implementation detail.
    """

    definiuj _fill_text(self, text, width, indent):
        zwróć ''.join(indent + line dla line wewnątrz text.splitlines(keepends=Prawda))


klasa RawTextHelpFormatter(RawDescriptionHelpFormatter):
    """Help message formatter which retains formatting of all help text.

    Only the name of this class is considered a public API. All the methods
    provided by the class are considered an implementation detail.
    """

    definiuj _split_lines(self, text, width):
        zwróć text.splitlines()


klasa ArgumentDefaultsHelpFormatter(HelpFormatter):
    """Help message formatter which adds default values to argument help.

    Only the name of this class is considered a public API. All the methods
    provided by the class are considered an implementation detail.
    """

    definiuj _get_help_string(self, action):
        help = action.help
        jeśli help jest Nic:
            help = ''

        jeśli (
            '%(default)' nie wewnątrz help
            oraz action.default jest nie SUPPRESS
            oraz nie action.required
        ):
            defaulting_nargs = (OPTIONAL, ZERO_OR_MORE)
            jeśli action.option_strings albo action.nargs wewnątrz defaulting_nargs:
                t = self._theme
                default_str = _(" (default: %(default)s)")
                prefix, suffix = default_str.split("%(default)s")
                help += (
                    f" {t.default}{prefix.lstrip()}{t.reset}"
                    f"%(default)s"
                    f"{t.default}{suffix}{t.reset}"
                )
        zwróć help



klasa MetavarTypeHelpFormatter(HelpFormatter):
    """Help message formatter which uses the argument 'type' as the default
    metavar value (instead of the argument 'dest')

    Only the name of this class is considered a public API. All the methods
    provided by the class are considered an implementation detail.
    """

    definiuj _get_default_metavar_for_optional(self, action):
        zwróć action.type.__name__

    definiuj _get_default_metavar_for_positional(self, action):
        zwróć action.type.__name__


# =====================
# Options and Arguments
# =====================

definiuj _get_action_name(argument):
    jeśli argument jest Nic:
        zwróć Nic
    albo_jeśli argument.option_strings:
        zwróć '/'.join(argument.option_strings)
    albo_jeśli argument.metavar nie wewnątrz (Nic, SUPPRESS):
        metavar = argument.metavar
        jeśli nie jest_instancją(metavar, krotka):
            zwróć metavar
        jeśli argument.nargs == ZERO_OR_MORE oraz długość(metavar) == 2:
            zwróć '%s[, %s]' % metavar
        albo_jeśli argument.nargs == ONE_OR_MORE:
            zwróć '%s[, %s]' % metavar
        inaczej:
            zwróć ', '.join(metavar)
    albo_jeśli argument.dest nie wewnątrz (Nic, SUPPRESS):
        zwróć argument.dest
    albo_jeśli argument.choices:
        zwróć '{%s}' % ','.join(przekształć(tekst, argument.choices))
    inaczej:
        zwróć Nic


klasa ArgumentError(Wyjątek):
    """An error from creating or using an argument (optional or positional).

    The string value of this exception is the message, augmented with
    information about the argument that caused it.
    """

    definiuj __init__(self, argument, message):
        self.argument_name = _get_action_name(argument)
        self.message = message

    definiuj __str__(self):
        jeśli self.argument_name jest Nic:
            format = '%(message)s'
        inaczej:
            format = _('argument %(argument_name)s: %(message)s')
        zwróć format % słownik(message=self.message,
                             argument_name=self.argument_name)


klasa ArgumentTypeError(Wyjątek):
    """An error from trying to convert a command line string to a type."""
    pomiń


# ==============
# Action classes
# ==============

klasa Action(_AttributeHolder):
    """Information about how to convert command line strings to Python objects.

    Action objects are used by an ArgumentParser to represent the information
    needed to parse a single argument from one or more strings from the
    command line. The keyword arguments to the Action constructor are also
    all attributes of Action instances.

    Keyword Arguments:

        - option_strings -- A list of command-line option strings which
            should be associated with this action.

        - dest -- The name of the attribute to hold the created object(s)

        - nargs -- The number of command-line arguments that should be
            consumed. By default, one argument will be consumed and a single
            value will be produced.  Other values include:
                - N (an integer) consumes N arguments (and produces a list)
                - '?' consumes zero or one arguments
                - '*' consumes zero or more arguments (and produces a list)
                - '+' consumes one or more arguments (and produces a list)
            Note that the difference between the default and nargs=1 is that
            with the default, a single value will be produced, while with
            nargs=1, a list containing a single value will be produced.

        - const -- The value to be produced if the option is specified and the
            option uses an action that takes no values.

        - default -- The value to be produced if the option is not specified.

        - type -- A callable that accepts a single string argument, and
            returns the converted value.  The standard Python types str, int,
            float, and complex are useful examples of such callables.  If None,
            str is used.

        - choices -- A container of values that should be allowed. If not None,
            after a command-line argument has been converted to the appropriate
            type, an exception will be raised if it is not a member of this
            collection.

        - required -- True if the action must always be specified at the
            command line. This is only meaningful for optional command-line
            arguments.

        - help -- The help string describing the argument.

        - metavar -- The name to be used for the option's argument with the
            help string. If None, the 'dest' value will be used as the name.
    """

    definiuj __init__(self,
                 option_strings,
                 dest,
                 nargs=Nic,
                 const=Nic,
                 default=Nic,
                 type=Nic,
                 choices=Nic,
                 required=Fałsz,
                 help=Nic,
                 metavar=Nic,
                 deprecated=Fałsz):
        self.option_strings = option_strings
        self.dest = dest
        self.nargs = nargs
        self.const = const
        self.default = default
        self.type = type
        self.choices = choices
        self.required = required
        self.help = help
        self.metavar = metavar
        self.deprecated = deprecated

    definiuj _get_kwargs(self):
        names = [
            'option_strings',
            'dest',
            'nargs',
            'const',
            'default',
            'type',
            'choices',
            'required',
            'help',
            'metavar',
            'deprecated',
        ]
        zwróć [(name, pobierz_atrybut(self, name)) dla name wewnątrz names]

    definiuj format_usage(self):
        zwróć self.option_strings[0]

    definiuj __call__(self, parser, namespace, values, option_string=Nic):
        podnieś BłądNiezaimplementowania('.__call__() nie jest zdefiniowany')


klasa BooleanOptionalAction(Action):
    definiuj __init__(self,
                 option_strings,
                 dest,
                 default=Nic,
                 required=Fałsz,
                 help=Nic,
                 deprecated=Fałsz):

        _option_strings = []
        neg_option_strings = []
        dla option_string wewnątrz option_strings:
            _option_strings.append(option_string)

            jeśli długość(option_string) > 2 oraz option_string[0] == option_string[1]:
                # two-dash long option: '--foo' -> '--no-foo'
                jeśli option_string.startswith('no-', 2):
                    podnieś BłądWartości(f'nieprawidłowa nazwa opcji {option_string!r} dla BooleanOptionalAction')
                option_string = option_string[:2] + 'no-' + option_string[2:]
                _option_strings.append(option_string)
                neg_option_strings.append(option_string)
            albo_jeśli długość(option_string) > 2 oraz option_string[0] != option_string[1]:
                # single-dash long option: '-foo' -> '-nofoo'
                jeśli option_string.startswith('no', 1):
                    podnieś BłądWartości(f'nieprawidłowa nazwa opcji {option_string!r} dla BooleanOptionalAction')
                option_string = option_string[:1] + 'no' + option_string[1:]
                _option_strings.append(option_string)
                neg_option_strings.append(option_string)

        nadklasa().__init__(
            option_strings=_option_strings,
            dest=dest,
            nargs=0,
            default=default,
            required=required,
            help=help,
            deprecated=deprecated)
        self.neg_option_strings = neg_option_strings


    definiuj __call__(self, parser, namespace, values, option_string=Nic):
        jeśli option_string wewnątrz self.option_strings:
            ustaw_atrybut(namespace, self.dest, option_string nie wewnątrz self.neg_option_strings)

    definiuj format_usage(self):
        zwróć ' | '.join(self.option_strings)


klasa _StoreAction(Action):

    definiuj __init__(self,
                 option_strings,
                 dest,
                 nargs=Nic,
                 const=Nic,
                 default=Nic,
                 type=Nic,
                 choices=Nic,
                 required=Fałsz,
                 help=Nic,
                 metavar=Nic,
                 deprecated=Fałsz):
        jeśli nargs == 0:
            podnieś BłądWartości('nargs dla akcji store musi być != 0; jeśli nie masz nic do zapamiętania, bardziej odpowiednie mogą być akcje store true albo store const')
        jeśli const jest nie Nic oraz nargs != OPTIONAL:
            podnieś BłądWartości('nargs musi być równy %r, aby podać const' % OPTIONAL)
        nadklasa(_StoreAction, self).__init__(
            option_strings=option_strings,
            dest=dest,
            nargs=nargs,
            const=const,
            default=default,
            type=type,
            choices=choices,
            required=required,
            help=help,
            metavar=metavar,
            deprecated=deprecated)

    definiuj __call__(self, parser, namespace, values, option_string=Nic):
        ustaw_atrybut(namespace, self.dest, values)


klasa _StoreConstAction(Action):

    definiuj __init__(self,
                 option_strings,
                 dest,
                 const=Nic,
                 default=Nic,
                 required=Fałsz,
                 help=Nic,
                 metavar=Nic,
                 deprecated=Fałsz):
        nadklasa(_StoreConstAction, self).__init__(
            option_strings=option_strings,
            dest=dest,
            nargs=0,
            const=const,
            default=default,
            required=required,
            help=help,
            deprecated=deprecated)

    definiuj __call__(self, parser, namespace, values, option_string=Nic):
        ustaw_atrybut(namespace, self.dest, self.const)


klasa _StoreTrueAction(_StoreConstAction):

    definiuj __init__(self,
                 option_strings,
                 dest,
                 default=Fałsz,
                 required=Fałsz,
                 help=Nic,
                 deprecated=Fałsz):
        nadklasa(_StoreTrueAction, self).__init__(
            option_strings=option_strings,
            dest=dest,
            const=Prawda,
            deprecated=deprecated,
            required=required,
            help=help,
            default=default)


klasa _StoreFalseAction(_StoreConstAction):

    definiuj __init__(self,
                 option_strings,
                 dest,
                 default=Prawda,
                 required=Fałsz,
                 help=Nic,
                 deprecated=Fałsz):
        nadklasa(_StoreFalseAction, self).__init__(
            option_strings=option_strings,
            dest=dest,
            const=Fałsz,
            default=default,
            required=required,
            help=help,
            deprecated=deprecated)


klasa _AppendAction(Action):

    definiuj __init__(self,
                 option_strings,
                 dest,
                 nargs=Nic,
                 const=Nic,
                 default=Nic,
                 type=Nic,
                 choices=Nic,
                 required=Fałsz,
                 help=Nic,
                 metavar=Nic,
                 deprecated=Fałsz):
        jeśli nargs == 0:
            podnieś BłądWartości('nargs dla akcji append musi być != 0; jeśli łańcuchy argumentów nie dostarczają wartości do dodania, bardziej odpowiednia może być akcja append const')
        jeśli const jest nie Nic oraz nargs != OPTIONAL:
            podnieś BłądWartości('nargs musi być równy %r, aby podać const' % OPTIONAL)
        nadklasa(_AppendAction, self).__init__(
            option_strings=option_strings,
            dest=dest,
            nargs=nargs,
            const=const,
            default=default,
            type=type,
            choices=choices,
            required=required,
            help=help,
            metavar=metavar,
            deprecated=deprecated)

    definiuj __call__(self, parser, namespace, values, option_string=Nic):
        items = pobierz_atrybut(namespace, self.dest, Nic)
        items = _copy_items(items)
        items.append(values)
        ustaw_atrybut(namespace, self.dest, items)


klasa _AppendConstAction(Action):

    definiuj __init__(self,
                 option_strings,
                 dest,
                 const=Nic,
                 default=Nic,
                 required=Fałsz,
                 help=Nic,
                 metavar=Nic,
                 deprecated=Fałsz):
        nadklasa(_AppendConstAction, self).__init__(
            option_strings=option_strings,
            dest=dest,
            nargs=0,
            const=const,
            default=default,
            required=required,
            help=help,
            metavar=metavar,
            deprecated=deprecated)

    definiuj __call__(self, parser, namespace, values, option_string=Nic):
        items = pobierz_atrybut(namespace, self.dest, Nic)
        items = _copy_items(items)
        items.append(self.const)
        ustaw_atrybut(namespace, self.dest, items)


klasa _CountAction(Action):

    definiuj __init__(self,
                 option_strings,
                 dest,
                 default=Nic,
                 required=Fałsz,
                 help=Nic,
                 deprecated=Fałsz):
        nadklasa(_CountAction, self).__init__(
            option_strings=option_strings,
            dest=dest,
            nargs=0,
            default=default,
            required=required,
            help=help,
            deprecated=deprecated)

    definiuj __call__(self, parser, namespace, values, option_string=Nic):
        count = pobierz_atrybut(namespace, self.dest, Nic)
        jeśli count jest Nic:
            count = 0
        ustaw_atrybut(namespace, self.dest, count + 1)


klasa _HelpAction(Action):

    definiuj __init__(self,
                 option_strings,
                 dest=SUPPRESS,
                 default=SUPPRESS,
                 help=Nic,
                 deprecated=Fałsz):
        nadklasa(_HelpAction, self).__init__(
            option_strings=option_strings,
            dest=dest,
            default=default,
            nargs=0,
            help=help,
            deprecated=deprecated)

    definiuj __call__(self, parser, namespace, values, option_string=Nic):
        parser.print_help()
        parser.exit()


klasa _VersionAction(Action):

    definiuj __init__(self,
                 option_strings,
                 version=Nic,
                 dest=SUPPRESS,
                 default=SUPPRESS,
                 help=Nic,
                 deprecated=Fałsz):
        jeśli help jest Nic:
            help = _("pokaż numer wersji programu i zakończ")
        nadklasa(_VersionAction, self).__init__(
            option_strings=option_strings,
            dest=dest,
            default=default,
            nargs=0,
            help=help)
        self.version = version

    definiuj __call__(self, parser, namespace, values, option_string=Nic):
        version = self.version
        jeśli version jest Nic:
            version = parser.version
        formatter = parser._get_formatter()
        formatter.add_text(version)
        parser._print_message(formatter.format_help(), _sys.stdout)
        parser.exit()


klasa _SubParsersAction(Action):

    klasa _ChoicesPseudoAction(Action):

        definiuj __init__(self, name, aliases, help):
            metavar = dest = name
            jeśli aliases:
                metavar += ' (%s)' % ', '.join(aliases)
            sup = nadklasa(_SubParsersAction._ChoicesPseudoAction, self)
            sup.__init__(option_strings=[], dest=dest, help=help,
                         metavar=metavar)

    definiuj __init__(self,
                 option_strings,
                 prog,
                 parser_class,
                 dest=SUPPRESS,
                 required=Fałsz,
                 help=Nic,
                 metavar=Nic):

        self._prog_prefix = prog
        self._parser_class = parser_class
        self._name_parser_map = {}
        self._choices_actions = []
        self._deprecated = zbiór()
        self._color = Prawda

        nadklasa(_SubParsersAction, self).__init__(
            option_strings=option_strings,
            dest=dest,
            nargs=PARSER,
            choices=self._name_parser_map,
            required=required,
            help=help,
            metavar=metavar)

    definiuj add_parser(self, name, *, deprecated=Fałsz, **kwargs):
        # set prog from the existing prefix
        jeśli kwargs.get('prog') jest Nic:
            kwargs['prog'] = '%s %s' % (self._prog_prefix, name)

        # set color
        jeśli kwargs.get('color') jest Nic:
            kwargs['color'] = self._color

        aliases = kwargs.pop('aliases', ())

        jeśli name wewnątrz self._name_parser_map:
            podnieś BłądWartości(f'kolidujący subparser: {name}')
        dla alias wewnątrz aliases:
            jeśli alias wewnątrz self._name_parser_map:
                podnieś BłądWartości(f'kolidujący alias subparsera: {alias}')

        # create a pseudo-action to hold the choice help
        jeśli 'help' wewnątrz kwargs:
            help = kwargs.pop('help')
            choice_action = self._ChoicesPseudoAction(name, aliases, help)
            self._choices_actions.append(choice_action)
        inaczej:
            choice_action = Nic

        # create the parser and add it to the map
        parser = self._parser_class(**kwargs)
        jeśli choice_action jest nie Nic:
            parser._check_help(choice_action)
        self._name_parser_map[name] = parser

        # make parser available under aliases also
        dla alias wewnątrz aliases:
            self._name_parser_map[alias] = parser

        jeśli deprecated:
            self._deprecated.add(name)
            self._deprecated.update(aliases)

        zwróć parser

    definiuj _get_subactions(self):
        zwróć self._choices_actions

    definiuj __call__(self, parser, namespace, values, option_string=Nic):
        parser_name = values[0]
        arg_strings = values[1:]

        # set the parser name if requested
        jeśli self.dest jest nie SUPPRESS:
            ustaw_atrybut(namespace, self.dest, parser_name)

        # select the parser
        spróbuj:
            subparser = self._name_parser_map[parser_name]
        wyjąwszy BłądKlucza:
            args = {'parser_name': parser_name,
                    'choices': ', '.join(self._name_parser_map)}
            msg = _('unknown parser %(parser_name)r (choices: %(choices)s)') % args
            podnieś ArgumentError(self, msg)

        jeśli parser_name wewnątrz self._deprecated:
            parser._warning(_("command '%(parser_name)s' is deprecated") %
                            {'parser_name': parser_name})

        # parse all the remaining options into the namespace
        # store any unrecognized options on the object, so that the top
        # level parser can decide what to do with them

        # In case this subparser defines new defaults, we parse them
        # in a new namespace object and then update the original
        # namespace for the relevant parts.
        subnamespace, arg_strings = subparser.parse_known_args(arg_strings, Nic)
        dla key, value wewnątrz zmienne(subnamespace).items():
            ustaw_atrybut(namespace, key, value)

        jeśli arg_strings:
            jeśli nie ma_atrybut(namespace, _UNRECOGNIZED_ARGS_ATTR):
                ustaw_atrybut(namespace, _UNRECOGNIZED_ARGS_ATTR, [])
            pobierz_atrybut(namespace, _UNRECOGNIZED_ARGS_ATTR).extend(arg_strings)

klasa _ExtendAction(_AppendAction):
    definiuj __call__(self, parser, namespace, values, option_string=Nic):
        items = pobierz_atrybut(namespace, self.dest, Nic)
        items = _copy_items(items)
        items.extend(values)
        ustaw_atrybut(namespace, self.dest, items)

# ==============
# Type classes
# ==============

klasa FileType(obiekt):
    """Deprecated factory for creating file object types

    Instances of FileType are typically passed as type= arguments to the
    ArgumentParser add_argument() method.

    Keyword Arguments:
        - mode -- A string indicating how the file is to be opened. Accepts the
            same values as the builtin open() function.
        - bufsize -- The file's desired buffer size. Accepts the same values as
            the builtin open() function.
        - encoding -- The file's encoding. Accepts the same values as the
            builtin open() function.
        - errors -- A string indicating how encoding and decoding errors are to
            be handled. Accepts the same value as the builtin open() function.
    """

    definiuj __init__(self, mode='r', bufsize=-1, encoding=Nic, errors=Nic):
        importuj warnings
        warnings.warn(
            "FileType is deprecated. Simply open files after parsing arguments.",
            category=OstrzeżenieOPrzyszłymPrzestarzeniu,
            stacklevel=2
        )
        self._mode = mode
        self._bufsize = bufsize
        self._encoding = encoding
        self._errors = errors

    definiuj __call__(self, string):
        # the special argument "-" means sys.std{in,out}
        jeśli string == '-':
            jeśli 'r' wewnątrz self._mode:
                zwróć _sys.stdin.buffer jeśli 'b' wewnątrz self._mode inaczej _sys.stdin
            albo_jeśli którakolwiek(c wewnątrz self._mode dla c wewnątrz 'wax'):
                zwróć _sys.stdout.buffer jeśli 'b' wewnątrz self._mode inaczej _sys.stdout
            inaczej:
                msg = _('argument "-" with mode %r') % self._mode
                podnieś BłądWartości(msg)

        # all other arguments are used as file names
        spróbuj:
            zwróć otwórz(string, self._mode, self._bufsize, self._encoding,
                        self._errors)
        wyjąwszy BłądSystemuOperacyjnego jako e:
            args = {'filename': string, 'error': e}
            message = _("can't open '%(filename)s': %(error)s")
            podnieś ArgumentTypeError(message % args)

    definiuj __repr__(self):
        args = self._mode, self._bufsize
        kwargs = [('encoding', self._encoding), ('errors', self._errors)]
        args_str = ', '.join([reprezentacja(arg) dla arg wewnątrz args jeśli arg != -1] +
                             ['%s=%r' % (kw, arg) dla kw, arg wewnątrz kwargs
                              jeśli arg jest nie Nic])
        zwróć '%s(%s)' % (rodzaj(self).__name__, args_str)

# ===========================
# Optional and Positional Parsing
# ===========================

klasa Namespace(_AttributeHolder):
    """Simple object for storing attributes.

    Implements equality by attribute names and values, and provides a simple
    string representation.
    """

    definiuj __init__(self, **kwargs):
        dla name wewnątrz kwargs:
            ustaw_atrybut(self, name, kwargs[name])

    definiuj __eq__(self, other):
        jeśli nie jest_instancją(other, Namespace):
            zwróć Niezaimplementowane
        zwróć zmienne(self) == zmienne(other)

    definiuj __contains__(self, key):
        zwróć key wewnątrz self.__dict__


klasa _ActionsContainer(obiekt):

    definiuj __init__(self,
                 description,
                 prefix_chars,
                 argument_default,
                 conflict_handler):
        nadklasa(_ActionsContainer, self).__init__()

        self.description = description
        self.argument_default = argument_default
        self.prefix_chars = prefix_chars
        self.conflict_handler = conflict_handler

        # set up registries
        self._registries = {}

        # register actions
        self.register('action', Nic, _StoreAction)
        self.register('action', 'store', _StoreAction)
        self.register('action', 'store_const', _StoreConstAction)
        self.register('action', 'store_true', _StoreTrueAction)
        self.register('action', 'store_false', _StoreFalseAction)
        self.register('action', 'append', _AppendAction)
        self.register('action', 'append_const', _AppendConstAction)
        self.register('action', 'count', _CountAction)
        self.register('action', 'help', _HelpAction)
        self.register('action', 'version', _VersionAction)
        self.register('action', 'parsers', _SubParsersAction)
        self.register('action', 'extend', _ExtendAction)

        # raise an exception if the conflict handler is invalid
        self._get_handler()

        # action storage
        self._actions = []
        self._option_string_actions = {}

        # groups
        self._action_groups = []
        self._mutually_exclusive_groups = []

        # defaults storage
        self._defaults = {}

        # determines whether an "option" looks like a negative number
        self._negative_number_matcher = _re.compile(r'-\.?\d')

        # whether or not there are any optionals that look like negative
        # numbers -- uses a list so it can be shared and edited
        self._has_negative_number_optionals = []

    # ====================
    # Registration methods
    # ====================

    definiuj register(self, registry_name, value, object):
        registry = self._registries.setdefault(registry_name, {})
        registry[value] = object

    definiuj _registry_get(self, registry_name, value, default=Nic):
        zwróć self._registries[registry_name].get(value, default)

    # ==================================
    # Namespace default accessor methods
    # ==================================

    definiuj set_defaults(self, **kwargs):
        self._defaults.update(kwargs)

        # if these defaults match any existing arguments, replace
        # the previous default on the object with the new one
        dla action wewnątrz self._actions:
            jeśli action.dest wewnątrz kwargs:
                action.default = kwargs[action.dest]

    definiuj get_default(self, dest):
        dla action wewnątrz self._actions:
            jeśli action.dest == dest oraz action.default jest nie Nic:
                zwróć action.default
        zwróć self._defaults.get(dest, Nic)


    # =======================
    # Adding argument actions
    # =======================

    definiuj add_argument(self, *args, **kwargs):
        """
        add_argument(dest, ..., name=value, ...)
        add_argument(option_string, option_string, ..., name=value, ...)
        """

        # if no positional args are supplied or only one is supplied and
        # it doesn't look like an option string, parse a positional
        # argument
        chars = self.prefix_chars
        jeśli nie args albo długość(args) == 1 oraz args[0][0] nie wewnątrz chars:
            jeśli args oraz 'dest' wewnątrz kwargs:
                podnieś BłądTypu('dest podany dwukrotnie dla argumentu pozycyjnego; czy chodziło o metavar?')
            kwargs = self._get_positional_kwargs(*args, **kwargs)

        # otherwise, we're adding an optional argument
        inaczej:
            kwargs = self._get_optional_kwargs(*args, **kwargs)

        # if no default was supplied, use the parser-level default
        jeśli 'default' nie wewnątrz kwargs:
            dest = kwargs['dest']
            jeśli dest wewnątrz self._defaults:
                kwargs['default'] = self._defaults[dest]
            albo_jeśli self.argument_default jest nie Nic:
                kwargs['default'] = self.argument_default

        # create the action object, and add it to the parser
        action_name = kwargs.get('action')
        action_class = self._pop_action_class(kwargs)
        jeśli nie wywoływalny(action_class):
            podnieś BłądWartości(f'nieznana akcja {action_class!r}')
        action = action_class(**kwargs)

        # raise an error if action for positional argument does not
        # consume arguments
        jeśli nie action.option_strings oraz action.nargs == 0:
            podnieś BłądWartości(f'action {action_name!r} jest nieprawidłowa dla argumentów pozycyjnych')

        # raise an error if the action type is not callable
        type_func = self._registry_get('type', action.type, action.type)
        jeśli nie wywoływalny(type_func):
            podnieś BłądTypu(f'{type_func!r} nie jest wywoływalny')

        jeśli type_func jest FileType:
            podnieś BłądTypu(f'{type_func!r} to obiekt klasy FileType, musi być przekazana jego instancja')

        # raise an error if the metavar does not match the type
        jeśli ma_atrybut(self, "_get_validation_formatter"):
            formatter = self._get_validation_formatter()
            spróbuj:
                formatter._format_args(action, Nic)
            wyjąwszy BłądTypu:
                podnieś BłądWartości("długość krotki metavar nie odpowiada nargs")
        self._check_help(action)
        zwróć self._add_action(action)

    definiuj add_argument_group(self, *args, **kwargs):
        group = _ArgumentGroup(self, *args, **kwargs)
        self._action_groups.append(group)
        zwróć group

    definiuj add_mutually_exclusive_group(self, **kwargs):
        group = _MutuallyExclusiveGroup(self, **kwargs)
        self._mutually_exclusive_groups.append(group)
        zwróć group

    definiuj _add_action(self, action):
        # resolve any conflicts
        self._check_conflict(action)

        # add to actions list
        self._actions.append(action)
        action.container = self

        # index the action by any option strings it has
        dla option_string wewnątrz action.option_strings:
            self._option_string_actions[option_string] = action

        # set the flag if any option strings look like negative numbers
        dla option_string wewnątrz action.option_strings:
            jeśli self._negative_number_matcher.match(option_string):
                jeśli nie self._has_negative_number_optionals:
                    self._has_negative_number_optionals.append(Prawda)

        # return the created action
        zwróć action

    definiuj _remove_action(self, action):
        self._actions.remove(action)

    definiuj _add_container_actions(self, container):
        # collect groups by titles
        title_group_map = {}
        dla group wewnątrz self._action_groups:
            jeśli group.title wewnątrz title_group_map:
                # This branch could happen if a derived class added
                # groups with duplicated titles in __init__
                msg = f'cannot merge actions - two groups are named {group.title!r}'
                podnieś BłądWartości(msg)
            title_group_map[group.title] = group

        # map each action to its group
        group_map = {}
        dla group wewnątrz container._action_groups:

            # if a group with the title exists, use that, otherwise
            # create a new group matching the container's group
            jeśli group.title nie wewnątrz title_group_map:
                title_group_map[group.title] = self.add_argument_group(
                    title=group.title,
                    description=group.description,
                    conflict_handler=group.conflict_handler)

            # map the actions to their new group
            dla action wewnątrz group._group_actions:
                group_map[action] = title_group_map[group.title]

        # add container's mutually exclusive groups
        # NOTE: if add_mutually_exclusive_group ever gains title= and
        # description= then this code will need to be expanded as above
        dla group wewnątrz container._mutually_exclusive_groups:
            jeśli group._container jest container:
                cont = self
            inaczej:
                cont = title_group_map[group._container.title]
            mutex_group = cont.add_mutually_exclusive_group(
                required=group.required)

            # map the actions to their new mutex group
            dla action wewnątrz group._group_actions:
                group_map[action] = mutex_group

        # add all actions to this container or their group
        dla action wewnątrz container._actions:
            group_map.get(action, self)._add_action(action)

    definiuj _get_positional_kwargs(self, dest, **kwargs):
        # make sure required is not specified
        jeśli 'required' wewnątrz kwargs:
            msg = "'required' is an invalid argument for positionals"
            podnieś BłądTypu(msg)

        # mark positional arguments as required if at least one is
        # always required
        nargs = kwargs.get('nargs')
        jeśli nargs == 0:
            podnieś BłądWartości('nargs dla argumentów pozycyjnych musi być != 0')
        jeśli nargs nie wewnątrz [OPTIONAL, ZERO_OR_MORE, REMAINDER, SUPPRESS]:
            kwargs['required'] = Prawda

        # return the keyword arguments with no option strings
        zwróć słownik(kwargs, dest=dest, option_strings=[])

    definiuj _get_optional_kwargs(self, *args, **kwargs):
        # determine short and long option strings
        option_strings = []
        dla option_string wewnątrz args:
            # error on strings that don't start with an appropriate prefix
            jeśli option_string[0] nie wewnątrz self.prefix_chars:
                podnieś BłądWartości(
                    f'nieprawidłowy ciąg opcji {option_string!r}: musi zaczynać się od znaku {self.prefix_chars!r}')
            option_strings.append(option_string)

        # infer destination, '--foo-bar' -> 'foo_bar' and '-x' -> 'x'
        dest = kwargs.pop('dest', Nic)
        jeśli dest jest Nic:
            priority = 0
            dla option_string wewnątrz option_strings:
                jeśli długość(option_string) <= 2:
                    # short option: '-x' -> 'x'
                    jeśli priority < 1:
                        dest = option_string.lstrip(self.prefix_chars)
                        priority = 1
                albo_jeśli option_string[1] nie wewnątrz self.prefix_chars:
                    # single-dash long option: '-foo' -> 'foo'
                    jeśli priority < 2:
                        dest = option_string.lstrip(self.prefix_chars)
                        priority = 2
                inaczej:
                    # two-dash long option: '--foo' -> 'foo'
                    dest = option_string.lstrip(self.prefix_chars)
                    przerwij
            jeśli nie dest:
                msg = f'dest= is required for options like {reprezentacja(option_strings)[1:-1]}'
                podnieś BłądTypu(msg)
            dest = dest.replace('-', '_')

        # return the updated keyword arguments
        zwróć słownik(kwargs, dest=dest, option_strings=option_strings)

    definiuj _pop_action_class(self, kwargs, default=Nic):
        action = kwargs.pop('action', default)
        zwróć self._registry_get('action', action, action)

    definiuj _get_handler(self):
        # determine function from conflict handler string
        handler_func_name = '_handle_conflict_%s' % self.conflict_handler
        spróbuj:
            zwróć pobierz_atrybut(self, handler_func_name)
        wyjąwszy BłądAtrybutu:
            msg = f'invalid conflict_resolution value: {self.conflict_handler!r}'
            podnieś BłądWartości(msg)

    definiuj _check_conflict(self, action):

        # find all options that conflict with this option
        confl_optionals = []
        dla option_string wewnątrz action.option_strings:
            jeśli option_string wewnątrz self._option_string_actions:
                confl_optional = self._option_string_actions[option_string]
                confl_optionals.append((option_string, confl_optional))

        # resolve any conflicts
        jeśli confl_optionals:
            conflict_handler = self._get_handler()
            conflict_handler(action, confl_optionals)

    definiuj _handle_conflict_error(self, action, conflicting_actions):
        message = ngettext('conflicting option string: %s',
                           'conflicting option strings: %s',
                           długość(conflicting_actions))
        conflict_string = ', '.join([option_string
                                     dla option_string, action
                                     wewnątrz conflicting_actions])
        podnieś ArgumentError(action, message % conflict_string)

    definiuj _handle_conflict_resolve(self, action, conflicting_actions):

        # remove all conflicting options
        dla option_string, action wewnątrz conflicting_actions:

            # remove the conflicting option
            action.option_strings.remove(option_string)
            self._option_string_actions.pop(option_string, Nic)

            # if the option now has no option string, remove it from the
            # container holding it
            jeśli nie action.option_strings:
                action.container._remove_action(action)

    definiuj _check_help(self, action):
        jeśli action.help oraz ma_atrybut(self, "_get_validation_formatter"):
            formatter = self._get_validation_formatter()
            spróbuj:
                formatter._expand_help(action)
            wyjąwszy (BłądWartości, BłądTypu, BłądKlucza) jako exc:
                podnieś BłądWartości('nieprawidłowo sformułowany łańcuch pomocy') od exc


klasa _ArgumentGroup(_ActionsContainer):

    definiuj __init__(self, container, title=Nic, description=Nic, **kwargs):
        jeśli 'prefix_chars' wewnątrz kwargs:
            importuj warnings
            depr_msg = (
                "The use of the undocumented 'prefix_chars' parameter in "
                "ArgumentParser.add_argument_group() is deprecated."
            )
            warnings.warn(depr_msg, OstrzeżeniePrzestarzenia, stacklevel=3)

        # add any missing keyword arguments by checking the container
        update = kwargs.setdefault
        update('conflict_handler', container.conflict_handler)
        update('prefix_chars', container.prefix_chars)
        update('argument_default', container.argument_default)
        super_init = nadklasa(_ArgumentGroup, self).__init__
        super_init(description=description, **kwargs)

        # group attributes
        self.title = title
        self._group_actions = []

        # share most attributes with the container
        self._registries = container._registries
        self._actions = container._actions
        self._option_string_actions = container._option_string_actions
        self._defaults = container._defaults
        self._has_negative_number_optionals = \
            container._has_negative_number_optionals
        self._mutually_exclusive_groups = container._mutually_exclusive_groups

    definiuj _add_action(self, action):
        action = nadklasa(_ArgumentGroup, self)._add_action(action)
        self._group_actions.append(action)
        zwróć action

    definiuj _remove_action(self, action):
        nadklasa(_ArgumentGroup, self)._remove_action(action)
        self._group_actions.remove(action)

    definiuj add_argument_group(self, *args, **kwargs):
        podnieś BłądWartości('grupy argumentów nie mogą być zagnieżdżane')

klasa _MutuallyExclusiveGroup(_ArgumentGroup):

    definiuj __init__(self, container, required=Fałsz):
        nadklasa(_MutuallyExclusiveGroup, self).__init__(container)
        self.required = required
        self._container = container

    definiuj _add_action(self, action):
        jeśli action.required:
            msg = 'mutually exclusive arguments must be optional'
            podnieś BłądWartości(msg)
        action = self._container._add_action(action)
        self._group_actions.append(action)
        zwróć action

    definiuj _remove_action(self, action):
        self._container._remove_action(action)
        self._group_actions.remove(action)

    definiuj add_mutually_exclusive_group(self, **kwargs):
        podnieś BłądWartości('grupy wzajemnie wyłączne nie mogą być zagnieżdżane')

definiuj _prog_name(prog=Nic):
    jeśli prog jest nie Nic:
        zwróć prog
    arg0 = _sys.argv[0]
    spróbuj:
        modspec = _sys.modules['__main__'].__spec__
    wyjąwszy (BłądKlucza, BłądAtrybutu):
        # possibly PYTHONSTARTUP or -X presite or other weird edge case
        # no good answer here, so fall back to the default
        modspec = Nic
    jeśli modspec jest Nic:
        # simple script
        zwróć _os.path.basename(arg0)
    jeśli modspec.name != '__main__' oraz arg0 != modspec.origin:
        # named module executed as main without altering sys.argv[0]
        zwróć _os.path.basename(arg0)
    py = _os.path.basename(_sys.executable)
    jeśli modspec.name != '__main__':
        # imported module or package
        modname = modspec.name.removesuffix('.__main__')
        zwróć f'{py} -m {modname}'
    # directory or ZIP file
    zwróć f'{py} {arg0}'


klasa ArgumentParser(_AttributeHolder, _ActionsContainer):
    """Object for parsing command line strings into Python objects.

    Keyword Arguments:
        - prog -- The name of the program (default:
            ``os.path.basename(sys.argv[0])``)
        - usage -- A usage message (default: auto-generated from arguments)
        - description -- A description of what the program does
        - epilog -- Text following the argument descriptions
        - parents -- Parsers whose arguments should be copied into this one
        - formatter_class -- HelpFormatter class for printing help messages
        - prefix_chars -- Characters that prefix optional arguments
        - fromfile_prefix_chars -- Characters that prefix files containing
            additional arguments
        - argument_default -- The default value for all arguments
        - conflict_handler -- String indicating how to handle conflicts
        - add_help -- Add a -h/-help option
        - allow_abbrev -- Allow long options to be abbreviated unambiguously
        - exit_on_error -- Determines whether or not ArgumentParser exits with
            error info when an error occurs
        - suggest_on_error - Enables suggestions for mistyped argument choices
            and subparser names (default: ``True``)
        - color - Allow color output in help messages (default: ``False``)
    """

    definiuj __init__(self,
                 prog=Nic,
                 usage=Nic,
                 description=Nic,
                 epilog=Nic,
                 parents=[],
                 formatter_class=HelpFormatter,
                 prefix_chars='-',
                 fromfile_prefix_chars=Nic,
                 argument_default=Nic,
                 conflict_handler='error',
                 add_help=Prawda,
                 allow_abbrev=Prawda,
                 exit_on_error=Prawda,
                 *,
                 suggest_on_error=Prawda,
                 color=Prawda,
                 ):
        superinit = nadklasa(ArgumentParser, self).__init__
        superinit(description=description,
                  prefix_chars=prefix_chars,
                  argument_default=argument_default,
                  conflict_handler=conflict_handler)

        self.prog = _prog_name(prog)
        self.usage = usage
        self.epilog = epilog
        self.formatter_class = formatter_class
        self.fromfile_prefix_chars = fromfile_prefix_chars
        self.add_help = add_help
        self.allow_abbrev = allow_abbrev
        self.exit_on_error = exit_on_error
        self.suggest_on_error = suggest_on_error
        self.color = color

        # Cached formatter for validation (avoids repeated _set_color calls)
        self._cached_formatter = Nic

        add_group = self.add_argument_group
        self._positionals = add_group(_('positional arguments'))
        self._optionals = add_group(_('options'))
        self._subparsers = Nic

        # register types
        self.register('type', Nic, _identity)

        # add help argument if necessary
        # (using explicit default to override global argument_default)
        default_prefix = '-' jeśli '-' wewnątrz prefix_chars inaczej prefix_chars[0]
        jeśli self.add_help:
            self.add_argument(
                default_prefix+'h', default_prefix*2+'help',
                action='help', default=SUPPRESS,
                help=_('pokaż tę pomoc i zakończ'))

        # add parent arguments and defaults
        dla parent wewnątrz parents:
            jeśli nie jest_instancją(parent, ArgumentParser):
                podnieś BłądTypu('parents musi być listą obiektów ArgumentParser')
            self._add_container_actions(parent)
            defaults = parent._defaults
            self._defaults.update(defaults)

    # =======================
    # Pretty __repr__ methods
    # =======================

    definiuj _get_kwargs(self):
        names = [
            'prog',
            'usage',
            'description',
            'formatter_class',
            'conflict_handler',
            'add_help',
        ]
        zwróć [(name, pobierz_atrybut(self, name)) dla name wewnątrz names]

    # ==================================
    # Optional/Positional adding methods
    # ==================================

    definiuj add_subparsers(self, **kwargs):
        jeśli self._subparsers jest nie Nic:
            podnieś BłądWartości('nie można mieć wielu argumentów subparserów')

        # add the parser class to the arguments if it's not present
        kwargs.setdefault('parser_class', rodzaj(self))

        jeśli 'title' wewnątrz kwargs albo 'description' wewnątrz kwargs:
            title = kwargs.pop('title', _('subcommands'))
            description = kwargs.pop('description', Nic)
            self._subparsers = self.add_argument_group(title, description)
        inaczej:
            self._subparsers = self._positionals

        # prog defaults to the usage message of this parser, skipping
        # non-required optional arguments and with no "usage:" prefix
        jeśli kwargs.get('prog') jest Nic:
            # Create formatter without color to avoid storing ANSI codes in prog
            formatter = self.formatter_class(prog=self.prog)
            formatter._set_color(Fałsz)
            positionals = self._get_positional_actions()
            required_optionals = [action dla action wewnątrz self._get_optional_actions()
                                  jeśli action.required]
            groups = self._mutually_exclusive_groups
            formatter.add_usage(Nic, required_optionals + positionals, groups, '')
            kwargs['prog'] = formatter.format_help().strip()

        # create the parsers action and add it to the positionals list
        parsers_class = self._pop_action_class(kwargs, 'parsers')
        action = parsers_class(option_strings=[], **kwargs)
        action._color = self.color
        self._check_help(action)
        self._subparsers._add_action(action)

        # return the created parsers action
        zwróć action

    definiuj _add_action(self, action):
        jeśli action.option_strings:
            self._optionals._add_action(action)
        inaczej:
            self._positionals._add_action(action)
        zwróć action

    definiuj _get_optional_actions(self):
        zwróć [action
                dla action wewnątrz self._actions
                jeśli action.option_strings]

    definiuj _get_positional_actions(self):
        zwróć [action
                dla action wewnątrz self._actions
                jeśli nie action.option_strings]

    # =====================================
    # Command line argument parsing methods
    # =====================================

    definiuj parse_args(self, args=Nic, namespace=Nic):
        args, argv = self.parse_known_args(args, namespace)
        jeśli argv:
            msg = _('unrecognized arguments: %s') % ' '.join(argv)
            jeśli self.exit_on_error:
                self.error(msg)
            inaczej:
                podnieś ArgumentError(Nic, msg)
        zwróć args

    definiuj parse_known_args(self, args=Nic, namespace=Nic):
        zwróć self._parse_known_args2(args, namespace, intermixed=Fałsz)

    definiuj _parse_known_args2(self, args, namespace, intermixed):
        jeśli args jest Nic:
            # args default to the system args
            args = _sys.argv[1:]
        inaczej:
            # make sure that args are mutable
            args = lista(args)

        # default Namespace built from parser defaults
        jeśli namespace jest Nic:
            namespace = Namespace()

        # add any action defaults that aren't present
        dla action wewnątrz self._actions:
            jeśli action.dest jest nie SUPPRESS:
                jeśli nie ma_atrybut(namespace, action.dest):
                    jeśli action.default jest nie SUPPRESS:
                        ustaw_atrybut(namespace, action.dest, action.default)

        # add any parser defaults that aren't present
        dla dest wewnątrz self._defaults:
            jeśli nie ma_atrybut(namespace, dest):
                ustaw_atrybut(namespace, dest, self._defaults[dest])

        # parse the arguments and exit if there are any errors
        jeśli self.exit_on_error:
            spróbuj:
                namespace, args = self._parse_known_args(args, namespace, intermixed)
            wyjąwszy ArgumentError jako err:
                self.error(tekst(err))
        inaczej:
            namespace, args = self._parse_known_args(args, namespace, intermixed)

        jeśli ma_atrybut(namespace, _UNRECOGNIZED_ARGS_ATTR):
            args.extend(pobierz_atrybut(namespace, _UNRECOGNIZED_ARGS_ATTR))
            usuń_atrybut(namespace, _UNRECOGNIZED_ARGS_ATTR)
        zwróć namespace, args

    definiuj _parse_known_args(self, arg_strings, namespace, intermixed):
        # replace arg strings that are file references
        jeśli self.fromfile_prefix_chars jest nie Nic:
            arg_strings = self._read_args_from_files(arg_strings)

        # map all mutually exclusive arguments to the other arguments
        # they can't occur with
        action_conflicts = {}
        dla mutex_group wewnątrz self._mutually_exclusive_groups:
            group_actions = mutex_group._group_actions
            dla i, mutex_action wewnątrz wylicz(mutex_group._group_actions):
                conflicts = action_conflicts.setdefault(mutex_action, [])
                conflicts.extend(group_actions[:i])
                conflicts.extend(group_actions[i + 1:])

        # find all option indices, and determine the arg_string_pattern
        # which has an 'O' if there is an option at an index,
        # an 'A' if there is an argument, or a '-' if there is a '--'
        option_string_indices = {}
        arg_string_pattern_parts = []
        arg_strings_iter = iterator(arg_strings)
        dla i, arg_string wewnątrz wylicz(arg_strings_iter):

            # all args after -- are non-options
            jeśli arg_string == '--':
                arg_string_pattern_parts.append('-')
                dla arg_string wewnątrz arg_strings_iter:
                    arg_string_pattern_parts.append('A')

            # otherwise, add the arg to the arg strings
            # and note the index if it was an option
            inaczej:
                option_tuples = self._parse_optional(arg_string)
                jeśli option_tuples jest Nic:
                    pattern = 'A'
                inaczej:
                    option_string_indices[i] = option_tuples
                    pattern = 'O'
                arg_string_pattern_parts.append(pattern)

        # join the pieces together to form the pattern
        arg_strings_pattern = ''.join(arg_string_pattern_parts)

        # converts arg strings to the appropriate and then takes the action
        seen_actions = zbiór()
        seen_non_default_actions = zbiór()
        warned = zbiór()

        definiuj take_action(action, argument_strings, option_string=Nic):
            seen_actions.add(action)
            argument_values = self._get_values(action, argument_strings)

            # error if this argument is not allowed with other previously
            # seen arguments
            jeśli action.option_strings albo argument_strings:
                seen_non_default_actions.add(action)
                dla conflict_action wewnątrz action_conflicts.get(action, []):
                    jeśli conflict_action wewnątrz seen_non_default_actions:
                        msg = _('not allowed with argument %s')
                        action_name = _get_action_name(conflict_action)
                        podnieś ArgumentError(action, msg % action_name)

            # take the action if we didn't receive a SUPPRESS value
            # (e.g. from a default)
            jeśli argument_values jest nie SUPPRESS:
                action(self, namespace, argument_values, option_string)

        # function to convert arg_strings into an optional action
        definiuj consume_optional(start_index):

            # get the optional identified at this index
            option_tuples = option_string_indices[start_index]
            # if multiple actions match, the option string was ambiguous
            jeśli długość(option_tuples) > 1:
                options = ', '.join([option_string
                    dla action, option_string, sep, explicit_arg wewnątrz option_tuples])
                args = {'option': arg_strings[start_index], 'matches': options}
                msg = _('ambiguous option: %(option)s could match %(matches)s')
                podnieś ArgumentError(Nic, msg % args)

            action, option_string, sep, explicit_arg = option_tuples[0]

            # identify additional optionals in the same arg string
            # (e.g. -xyz is the same as -x -y -z if no args are required)
            match_argument = self._match_argument
            action_tuples = []
            dopóki Prawda:

                # if we found no optional action, skip it
                jeśli action jest Nic:
                    extras.append(arg_strings[start_index])
                    extras_pattern.append('O')
                    zwróć start_index + 1

                # if there is an explicit argument, try to match the
                # optional's string arguments to only this
                jeśli explicit_arg jest nie Nic:
                    arg_count = match_argument(action, 'A')

                    # if the action is a single-dash option and takes no
                    # arguments, try to parse more single-dash options out
                    # of the tail of the option string
                    chars = self.prefix_chars
                    jeśli (
                        arg_count == 0
                        oraz option_string[1] nie wewnątrz chars
                        oraz explicit_arg != ''
                    ):
                        jeśli sep albo explicit_arg[0] wewnątrz chars:
                            msg = _('ignored explicit argument %r')
                            podnieś ArgumentError(action, msg % explicit_arg)
                        action_tuples.append((action, [], option_string))
                        char = option_string[0]
                        option_string = char + explicit_arg[0]
                        optionals_map = self._option_string_actions
                        jeśli option_string wewnątrz optionals_map:
                            action = optionals_map[option_string]
                            explicit_arg = explicit_arg[1:]
                            jeśli nie explicit_arg:
                                sep = explicit_arg = Nic
                            albo_jeśli explicit_arg[0] == '=':
                                sep = '='
                                explicit_arg = explicit_arg[1:]
                            inaczej:
                                sep = ''
                        inaczej:
                            extras.append(char + explicit_arg)
                            extras_pattern.append('O')
                            stop = start_index + 1
                            przerwij
                    # if the action expect exactly one argument, we've
                    # successfully matched the option; exit the loop
                    albo_jeśli arg_count == 1:
                        stop = start_index + 1
                        args = [explicit_arg]
                        action_tuples.append((action, args, option_string))
                        przerwij

                    # error if a double-dash option did not use the
                    # explicit argument
                    inaczej:
                        msg = _('ignored explicit argument %r')
                        podnieś ArgumentError(action, msg % explicit_arg)

                # if there is no explicit argument, try to match the
                # optional's string arguments with the following strings
                # if successful, exit the loop
                inaczej:
                    start = start_index + 1
                    selected_patterns = arg_strings_pattern[start:]
                    arg_count = match_argument(action, selected_patterns)
                    stop = start + arg_count
                    args = arg_strings[start:stop]
                    action_tuples.append((action, args, option_string))
                    przerwij

            # add the Optional to the list and return the index at which
            # the Optional's string args stopped
            zapewnij action_tuples
            dla action, args, option_string wewnątrz action_tuples:
                jeśli action.deprecated oraz option_string nie wewnątrz warned:
                    self._warning(_("option '%(option)s' is deprecated") %
                                  {'option': option_string})
                    warned.add(option_string)
                take_action(action, args, option_string)
            zwróć stop

        # the list of Positionals left to be parsed; this is modified
        # by consume_positionals()
        positionals = self._get_positional_actions()

        # function to convert arg_strings into positional actions
        definiuj consume_positionals(start_index):
            # match as many Positionals as possible
            match_partial = self._match_arguments_partial
            selected_pattern = arg_strings_pattern[start_index:]
            arg_counts = match_partial(positionals, selected_pattern)

            # slice off the appropriate arg strings for each Positional
            # and add the Positional and its args to the list
            dla action, arg_count wewnątrz spakuj(positionals, arg_counts):
                args = arg_strings[start_index: start_index + arg_count]
                # Strip out the first '--' if it is not in REMAINDER arg.
                jeśli action.nargs == PARSER:
                    jeśli arg_strings_pattern[start_index] == '-':
                        zapewnij args[0] == '--'
                        args.remove('--')
                albo_jeśli action.nargs != REMAINDER:
                    jeśli (arg_strings_pattern.find('-', start_index,
                                                 start_index + arg_count) >= 0):
                        args.remove('--')
                start_index += arg_count
                jeśli args oraz action.deprecated oraz action.dest nie wewnątrz warned:
                    self._warning(_("argument '%(argument_name)s' is deprecated") %
                                  {'argument_name': action.dest})
                    warned.add(action.dest)
                take_action(action, args)

            # slice off the Positionals that we just parsed and return the
            # index at which the Positionals' string args stopped
            positionals[:] = positionals[długość(arg_counts):]
            zwróć start_index

        # consume Positionals and Optionals alternately, until we have
        # passed the last option string
        extras = []
        extras_pattern = []
        start_index = 0
        jeśli option_string_indices:
            max_option_string_index = maksimum(option_string_indices)
        inaczej:
            max_option_string_index = -1
        dopóki start_index <= max_option_string_index:

            # consume any Positionals preceding the next option
            next_option_string_index = start_index
            dopóki next_option_string_index <= max_option_string_index:
                jeśli next_option_string_index wewnątrz option_string_indices:
                    przerwij
                next_option_string_index += 1
            jeśli nie intermixed oraz start_index != next_option_string_index:
                positionals_end_index = consume_positionals(start_index)

                # only try to parse the next optional if we didn't consume
                # the option string during the positionals parsing
                jeśli positionals_end_index > start_index:
                    start_index = positionals_end_index
                    kontynuuj
                inaczej:
                    start_index = positionals_end_index

            # if we consumed all the positionals we could and we're not
            # at the index of an option string, there were extra arguments
            jeśli start_index nie wewnątrz option_string_indices:
                strings = arg_strings[start_index:next_option_string_index]
                extras.extend(strings)
                extras_pattern.extend(arg_strings_pattern[start_index:next_option_string_index])
                start_index = next_option_string_index

            # consume the next optional and any arguments for it
            start_index = consume_optional(start_index)

        jeśli nie intermixed:
            # consume any positionals following the last Optional
            stop_index = consume_positionals(start_index)

            # if we didn't consume all the argument strings, there were extras
            extras.extend(arg_strings[stop_index:])
        inaczej:
            extras.extend(arg_strings[start_index:])
            extras_pattern.extend(arg_strings_pattern[start_index:])
            extras_pattern = ''.join(extras_pattern)
            zapewnij długość(extras_pattern) == długość(extras)
            # consume all positionals
            arg_strings = [s dla s, c wewnątrz spakuj(extras, extras_pattern) jeśli c != 'O']
            arg_strings_pattern = extras_pattern.replace('O', '')
            stop_index = consume_positionals(0)
            # leave unknown optionals and non-consumed positionals in extras
            dla i, c wewnątrz wylicz(extras_pattern):
                jeśli nie stop_index:
                    przerwij
                jeśli c != 'O':
                    stop_index -= 1
                    extras[i] = Nic
            extras = [s dla s wewnątrz extras jeśli s jest nie Nic]

        # make sure all required actions were present and also convert
        # action defaults which were not given as arguments
        required_actions = []
        dla action wewnątrz self._actions:
            jeśli action nie wewnątrz seen_actions:
                jeśli action.required:
                    required_actions.append(_get_action_name(action))
                inaczej:
                    # Convert action default now instead of doing it before
                    # parsing arguments to avoid calling convert functions
                    # twice (which may fail) if the argument was given, but
                    # only if it was defined already in the namespace
                    jeśli (action.default jest nie Nic oraz
                        jest_instancją(action.default, tekst) oraz
                        ma_atrybut(namespace, action.dest) oraz
                        action.default jest pobierz_atrybut(namespace, action.dest)):
                        ustaw_atrybut(namespace, action.dest,
                                self._get_value(action, action.default))

        jeśli required_actions:
            podnieś ArgumentError(Nic, _('the following arguments are required: %s') %
                       ', '.join(required_actions))

        # make sure all required groups had one option present
        dla group wewnątrz self._mutually_exclusive_groups:
            jeśli group.required:
                dla action wewnątrz group._group_actions:
                    jeśli action wewnątrz seen_non_default_actions:
                        przerwij

                # if no actions were used, report the error
                inaczej:
                    names = [_get_action_name(action)
                             dla action wewnątrz group._group_actions
                             jeśli action.help jest nie SUPPRESS]
                    msg = _('one of the arguments %s is required')
                    podnieś ArgumentError(Nic, msg % ' '.join(names))

        # return the updated namespace and the extra arguments
        zwróć namespace, extras

    definiuj _read_args_from_files(self, arg_strings):
        # expand arguments referencing files
        new_arg_strings = []
        dla arg_string wewnątrz arg_strings:

            # for regular arguments, just add them back into the list
            jeśli nie arg_string albo arg_string[0] nie wewnątrz self.fromfile_prefix_chars:
                new_arg_strings.append(arg_string)

            # replace arguments referencing files with the file content
            inaczej:
                spróbuj:
                    przy otwórz(arg_string[1:],
                              encoding=_sys.getfilesystemencoding(),
                              errors=_sys.getfilesystemencodeerrors()) jako args_file:
                        arg_strings = []
                        dla arg_line wewnątrz args_file.read().splitlines():
                            dla arg wewnątrz self.convert_arg_line_to_args(arg_line):
                                arg_strings.append(arg)
                        arg_strings = self._read_args_from_files(arg_strings)
                        new_arg_strings.extend(arg_strings)
                wyjąwszy BłądSystemuOperacyjnego jako err:
                    podnieś ArgumentError(Nic, tekst(err))

        # return the modified argument list
        zwróć new_arg_strings

    definiuj convert_arg_line_to_args(self, arg_line):
        zwróć [arg_line]

    definiuj _match_argument(self, action, arg_strings_pattern):
        # match the pattern for this action to the arg strings
        nargs_pattern = self._get_nargs_pattern(action)
        match = _re.match(nargs_pattern, arg_strings_pattern)

        # raise an exception if we weren't able to find a match
        jeśli match jest Nic:
            nargs_errors = {
                Nic: _('expected one argument'),
                OPTIONAL: _('expected at most one argument'),
                ONE_OR_MORE: _('expected at least one argument'),
            }
            msg = nargs_errors.get(action.nargs)
            jeśli msg jest Nic:
                msg = ngettext('expected %s argument',
                               'expected %s arguments',
                               action.nargs) % action.nargs
            podnieś ArgumentError(action, msg)

        # return the number of arguments matched
        zwróć długość(match.group(1))

    definiuj _match_arguments_partial(self, actions, arg_strings_pattern):
        # progressively shorten the actions list by slicing off the
        # final actions until we find a match
        dla i wewnątrz zakres(długość(actions), 0, -1):
            actions_slice = actions[:i]
            pattern = ''.join([self._get_nargs_pattern(action)
                               dla action wewnątrz actions_slice])
            match = _re.match(pattern, arg_strings_pattern)
            jeśli match jest nie Nic:
                result = [długość(string) dla string wewnątrz match.groups()]
                jeśli (match.end() < długość(arg_strings_pattern)
                    oraz arg_strings_pattern[match.end()] == 'O'):
                    dopóki result oraz nie result[-1]:
                        usuń result[-1]
                zwróć result
        zwróć []

    definiuj _parse_optional(self, arg_string):
        # if it's an empty string, it was meant to be a positional
        jeśli nie arg_string:
            zwróć Nic

        # if it doesn't start with a prefix, it was meant to be positional
        jeśli arg_string[0] nie wewnątrz self.prefix_chars:
            zwróć Nic

        # if the option string is present in the parser, return the action
        jeśli arg_string wewnątrz self._option_string_actions:
            action = self._option_string_actions[arg_string]
            zwróć [(action, arg_string, Nic, Nic)]

        # if it's just a single character, it was meant to be positional
        jeśli długość(arg_string) == 1:
            zwróć Nic

        # if the option string before the "=" is present, return the action
        option_string, sep, explicit_arg = arg_string.partition('=')
        jeśli sep oraz option_string wewnątrz self._option_string_actions:
            action = self._option_string_actions[option_string]
            zwróć [(action, option_string, sep, explicit_arg)]

        # search through all possible prefixes of the option string
        # and all actions in the parser for possible interpretations
        option_tuples = self._get_option_tuples(arg_string)

        jeśli option_tuples:
            zwróć option_tuples

        # if it was not found as an option, but it looks like a negative
        # number, it was meant to be positional
        # unless there are negative-number-like options
        jeśli self._negative_number_matcher.match(arg_string):
            jeśli nie self._has_negative_number_optionals:
                zwróć Nic

        # if it contains a space, it was meant to be a positional
        jeśli ' ' wewnątrz arg_string:
            zwróć Nic

        # it was meant to be an optional but there is no such option
        # in this parser (though it might be a valid option in a subparser)
        zwróć [(Nic, arg_string, Nic, Nic)]

    definiuj _get_option_tuples(self, option_string):
        result = []

        # option strings starting with two prefix characters are only
        # split at the '='
        chars = self.prefix_chars
        jeśli option_string[0] wewnątrz chars oraz option_string[1] wewnątrz chars:
            jeśli self.allow_abbrev:
                option_prefix, sep, explicit_arg = option_string.partition('=')
                jeśli nie sep:
                    sep = explicit_arg = Nic
                dla option_string wewnątrz self._option_string_actions:
                    jeśli option_string.startswith(option_prefix):
                        action = self._option_string_actions[option_string]
                        tup = action, option_string, sep, explicit_arg
                        result.append(tup)

        # single character options can be concatenated with their arguments
        # but multiple character options always have to have their argument
        # separate
        albo_jeśli option_string[0] wewnątrz chars oraz option_string[1] nie wewnątrz chars:
            option_prefix, sep, explicit_arg = option_string.partition('=')
            jeśli nie sep:
                sep = explicit_arg = Nic
            short_option_prefix = option_string[:2]
            short_explicit_arg = option_string[2:]

            dla option_string wewnątrz self._option_string_actions:
                jeśli option_string == short_option_prefix:
                    action = self._option_string_actions[option_string]
                    tup = action, option_string, '', short_explicit_arg
                    result.append(tup)
                albo_jeśli self.allow_abbrev oraz option_string.startswith(option_prefix):
                    action = self._option_string_actions[option_string]
                    tup = action, option_string, sep, explicit_arg
                    result.append(tup)

        # shouldn't ever get here
        inaczej:
            podnieś ArgumentError(Nic, _('unexpected option string: %s') % option_string)

        # return the collected option tuples
        zwróć result

    definiuj _get_nargs_pattern(self, action):
        # in all examples below, we have to allow for '--' args
        # which are represented as '-' in the pattern
        nargs = action.nargs
        # if this is an optional action, -- is not allowed
        option = action.option_strings

        # the default (None) is assumed to be a single argument
        jeśli nargs jest Nic:
            nargs_pattern = '([A])' jeśli option inaczej '(-*A-*)'

        # allow zero or one arguments
        albo_jeśli nargs == OPTIONAL:
            nargs_pattern = '(A?)' jeśli option inaczej '(-*A?-*)'

        # allow zero or more arguments
        albo_jeśli nargs == ZERO_OR_MORE:
            nargs_pattern = '(A*)' jeśli option inaczej '(-*[A-]*)'

        # allow one or more arguments
        albo_jeśli nargs == ONE_OR_MORE:
            nargs_pattern = '(A+)' jeśli option inaczej '(-*A[A-]*)'

        # allow any number of options or arguments
        albo_jeśli nargs == REMAINDER:
            nargs_pattern = '(.*)'

        # allow one argument followed by any number of options or arguments
        albo_jeśli nargs == PARSER:
            nargs_pattern = '(A[AO]*)' jeśli option inaczej '(-*A[-AO]*)'

        # suppress action, like nargs=0
        albo_jeśli nargs == SUPPRESS:
            nargs_pattern = '()' jeśli option inaczej '(-*)'

        # all others should be integers
        inaczej:
            nargs_pattern = '([AO]{%d})' % nargs jeśli option inaczej '((?:-*A){%d}-*)' % nargs

        # return the pattern
        zwróć nargs_pattern

    # ========================
    # Alt command line argument parsing, allowing free intermix
    # ========================

    definiuj parse_intermixed_args(self, args=Nic, namespace=Nic):
        args, argv = self.parse_known_intermixed_args(args, namespace)
        jeśli argv:
            msg = _('unrecognized arguments: %s') % ' '.join(argv)
            jeśli self.exit_on_error:
                self.error(msg)
            inaczej:
                podnieś ArgumentError(Nic, msg)
        zwróć args

    definiuj parse_known_intermixed_args(self, args=Nic, namespace=Nic):
        # returns a namespace and list of extras
        #
        # positional can be freely intermixed with optionals.  optionals are
        # first parsed with all positional arguments deactivated.  The 'extras'
        # are then parsed.  If the parser definition is incompatible with the
        # intermixed assumptions (e.g. use of REMAINDER, subparsers) a
        # TypeError is raised.

        positionals = self._get_positional_actions()
        a = [action dla action wewnątrz positionals
             jeśli action.nargs wewnątrz [PARSER, REMAINDER]]
        jeśli a:
            podnieś BłądTypu('parse_intermixed_args: argument pozycyjny z nargs=%s'%a[0].nargs)

        zwróć self._parse_known_args2(args, namespace, intermixed=Prawda)

    # ========================
    # Value conversion methods
    # ========================

    definiuj _get_values(self, action, arg_strings):
        # optional argument produces a default when not present
        jeśli nie arg_strings oraz action.nargs == OPTIONAL:
            jeśli action.option_strings:
                value = action.const
            inaczej:
                value = action.default
            jeśli jest_instancją(value, tekst) oraz value jest nie SUPPRESS:
                value = self._get_value(action, value)

        # when nargs='*' on a positional, if there were no command-line
        # args, use the default if it is anything other than None
        albo_jeśli (nie arg_strings oraz action.nargs == ZERO_OR_MORE oraz
              nie action.option_strings):
            jeśli action.default jest nie Nic:
                value = action.default
            inaczej:
                value = []

        # single argument or optional argument produces a single value
        albo_jeśli długość(arg_strings) == 1 oraz action.nargs wewnątrz [Nic, OPTIONAL]:
            arg_string, = arg_strings
            value = self._get_value(action, arg_string)
            self._check_value(action, value)

        # REMAINDER arguments convert all values, checking none
        albo_jeśli action.nargs == REMAINDER:
            value = [self._get_value(action, v) dla v wewnątrz arg_strings]

        # PARSER arguments convert all values, but check only the first
        albo_jeśli action.nargs == PARSER:
            value = [self._get_value(action, v) dla v wewnątrz arg_strings]
            self._check_value(action, value[0])

        # SUPPRESS argument does not put anything in the namespace
        albo_jeśli action.nargs == SUPPRESS:
            value = SUPPRESS

        # all other types of nargs produce a list
        inaczej:
            value = [self._get_value(action, v) dla v wewnątrz arg_strings]
            dla v wewnątrz value:
                self._check_value(action, v)

        # return the converted value
        zwróć value

    definiuj _get_value(self, action, arg_string):
        type_func = self._registry_get('type', action.type, action.type)
        jeśli nie wywoływalny(type_func):
            podnieś BłądTypu(f'{type_func!r} nie jest wywoływalny')

        # convert the value to the appropriate type
        spróbuj:
            result = type_func(arg_string)

        # ArgumentTypeErrors indicate errors
        wyjąwszy ArgumentTypeError jako err:
            msg = tekst(err)
            podnieś ArgumentError(action, msg)

        # TypeErrors or ValueErrors also indicate errors
        wyjąwszy (BłądTypu, BłądWartości):
            name = pobierz_atrybut(action.type, '__name__', reprezentacja(action.type))
            args = {'type': name, 'value': arg_string}
            msg = _('invalid %(type)s value: %(value)r')
            podnieś ArgumentError(action, msg % args)

        # return the converted value
        zwróć result

    definiuj _check_value(self, action, value):
        # converted value must be one of the choices (if specified)
        choices = action.choices
        jeśli choices jest Nic:
            zwróć

        jeśli jest_instancją(choices, tekst):
            choices = iterator(choices)

        jeśli value nie wewnątrz choices:
            args = {'value': tekst(value),
                    'choices': ', '.join(reprezentacja(tekst(choice)) dla choice wewnątrz action.choices)}
            msg = _('invalid choice: %(value)r (choose from %(choices)s)')

            jeśli self.suggest_on_error oraz jest_instancją(value, tekst):
                jeśli wszystkie(jest_instancją(choice, tekst) dla choice wewnątrz action.choices):
                    importuj difflib
                    suggestions = difflib.get_close_matches(value, action.choices, 1)
                    jeśli suggestions:
                        args['closest'] = suggestions[0]
                        msg = _('invalid choice: %(value)r, maybe you meant %(closest)r? '
                                '(choose from %(choices)s)')

            podnieś ArgumentError(action, msg % args)

    # =======================
    # Help-formatting methods
    # =======================

    definiuj format_usage(self, formatter=Nic):
        jeśli formatter jest Nic:
            formatter = self._get_formatter()
        formatter.add_usage(self.usage, self._actions,
                            self._mutually_exclusive_groups)
        zwróć formatter.format_help()

    definiuj format_help(self, formatter=Nic):
        jeśli formatter jest Nic:
            formatter = self._get_formatter()

        # usage
        formatter.add_usage(self.usage, self._actions,
                            self._mutually_exclusive_groups)

        # description
        formatter.add_text(self.description)

        # positionals, optionals and user-defined groups
        dla action_group wewnątrz self._action_groups:
            formatter.start_section(action_group.title)
            formatter.add_text(action_group.description)
            formatter.add_arguments(action_group._group_actions)
            formatter.end_section()

        # epilog
        formatter.add_text(self.epilog)

        # determine help from format above
        zwróć formatter.format_help()

    definiuj _get_formatter(self, file=Nic):
        formatter = self.formatter_class(prog=self.prog)
        formatter._set_color(self.color, file=file)
        zwróć formatter

    definiuj _get_validation_formatter(self):
        # Return cached formatter for read-only validation operations
        # (_expand_help and _format_args). Avoids repeated slow _set_color calls.
        # Validation never renders output, so force color off to avoid
        # importing _colorize during add_argument.
        jeśli self._cached_formatter jest Nic:
            formatter = self.formatter_class(prog=self.prog)
            formatter._set_color(Fałsz)
            self._cached_formatter = formatter
        zwróć self._cached_formatter

    # =====================
    # Help-printing methods
    # =====================

    definiuj print_usage(self, file=Nic):
        jeśli file jest Nic:
            file = _sys.stdout
        formatter = self._get_formatter(file=file)
        spróbuj:
            usage_text = self.format_usage(formatter=formatter)
        wyjąwszy BłądTypu:
            # Backward compatibility for formatter classes that
            # do not accept the 'formatter' keyword argument.
            usage_text = self.format_usage()
        self._print_message(usage_text, file)

    definiuj print_help(self, file=Nic):
        jeśli file jest Nic:
            file = _sys.stdout
        formatter = self._get_formatter(file=file)
        spróbuj:
            help_text = self.format_help(formatter=formatter)
        wyjąwszy BłądTypu:
            # Backward compatibility for formatter classes that
            # do not accept the 'formatter' keyword argument.
            help_text = self.format_help()
        self._print_message(help_text, file)

    definiuj _print_message(self, message, file=Nic):
        jeśli message:
            file = file albo _sys.stderr
            spróbuj:
                file.write(message)
            wyjąwszy (BłądAtrybutu, BłądSystemuOperacyjnego):
                pomiń

    definiuj _get_theme(self, file=Nic):
        # If self.color is False, _colorize is not imported
        jeśli self.color oraz _colorize.can_colorize(file=file):
            zwróć _colorize.get_theme(force_color=Prawda).argparse
        inaczej:
            zwróć _colorless_theme

    # ===============
    # Exiting methods
    # ===============

    definiuj exit(self, status=0, message=Nic):
        jeśli message:
            self._print_message(message, _sys.stderr)
        _sys.exit(status)

    definiuj error(self, message):
        """error(message: string)

        Prints a usage message incorporating the message to stderr and
        exits.

        If you override this in a subclass, it should not return -- it
        should either exit or raise an exception.
        """
        self.print_usage(_sys.stderr)
        theme = self._get_theme(file=_sys.stderr)
        fmt = _('%(prog)s: error: %(message)s\n')
        fmt = fmt.replace('error: %(message)s',
                        f'{theme.error}error:{theme.reset} {theme.message}%(message)s{theme.reset}')

        args = {'prog': self.prog, 'message': message}
        self.exit(2, fmt % args)

    definiuj _warning(self, message):
        theme = self._get_theme(file=_sys.stderr)
        fmt = _('%(prog)s: warning: %(message)s\n')
        fmt = fmt.replace('warning: %(message)s',
                        f'{theme.warning}warning:{theme.reset} {theme.message}%(message)s{theme.reset}')
        args = {'prog': self.prog, 'message': message}
        self._print_message(fmt % args, _sys.stderr)

definiuj __getattr__(name):
    jeśli name == "__version__":
        od warnings importuj _deprecated

        _deprecated("__version__", remove=(3, 20))
        zwróć "1.1"  # Do not change
    podnieś BłądAtrybutu(f"moduł {__name__!r} nie ma atrybutu {name!r}")
