"""Parser for command line options.

This module helps scripts to parse the command line arguments in
sys.argv.  It supports the same conventions as the Unix getopt()
function (including the special meanings of arguments of the form '-'
and '--').  Long options similar to those supported by GNU software
may be used as well via an optional third argument.  This module
provides two functions and an exception:

getopt() -- Parse command line options
gnu_getopt() -- Like getopt(), but allow option and non-option arguments
to be intermixed.
GetoptError -- exception (class) raised with 'opt' attribute, which is the
option involved with the exception.
"""

# Long option support added by Lars Wirzenius <liw@iki.fi>.
#
# Gerrit Holl <gerrit@nl.linux.org> moved the string-based exceptions
# to class-based exceptions.
#
# Peter Åstrand <astrand@lysator.liu.se> added gnu_getopt().
#
# TODO for gnu_getopt():
#
# - GNU getopt_long_only mechanism
# - an option string with a W followed by semicolon should
#   treat "-W foo" as "--foo"

__all__ = ["GetoptError","error","getopt","gnu_getopt"]

importuj os
od gettext importuj gettext jako _


klasa GetoptError(Wyjątek):
    opt = ''
    msg = ''
    definiuj __init__(self, msg, opt=''):
        self.msg = msg
        self.opt = opt
        Wyjątek.__init__(self, msg, opt)

    definiuj __str__(self):
        zwróć self.msg

error = GetoptError # backward compatibility

definiuj getopt(args, shortopts, longopts = []):
    """getopt(args, options[, long_options]) -> opts, args

    Parses command line options and parameter list.  args is the
    argument list to be parsed, without the leading reference to the
    running program.  Typically, this means "sys.argv[1:]".  shortopts
    is the string of option letters that the script wants to
    recognize, with options that require an argument followed by a
    colon and options that accept an optional argument followed by
    two colons (i.e., the same format that Unix getopt() uses).  If
    specified, longopts is a list of strings with the names of the
    long options which should be supported.  The leading '--'
    characters should not be included in the option name.  Options
    which require an argument should be followed by an equal sign
    ('=').  Options which accept an optional argument should be
    followed by an equal sign and question mark ('=?').

    The return value consists of two elements: the first is a list of
    (option, value) pairs; the second is the list of program arguments
    left after the option list was stripped (this is a trailing slice
    of the first argument).  Each option-and-value pair returned has
    the option as its first element, prefixed with a hyphen (e.g.,
    '-x'), and the option argument as its second element, or an empty
    string if the option has no argument.  The options occur in the
    list in the same order in which they were found, thus allowing
    multiple occurrences.  Long and short options may be mixed.

    """

    opts = []
    jeśli jest_instancją(longopts, tekst):
        longopts = [longopts]
    inaczej:
        longopts = lista(longopts)
    dopóki args oraz args[0].startswith('-') oraz args[0] != '-':
        jeśli args[0] == '--':
            args = args[1:]
            przerwij
        jeśli args[0].startswith('--'):
            opts, args = do_longs(opts, args[0][2:], longopts, args[1:])
        inaczej:
            opts, args = do_shorts(opts, args[0][1:], shortopts, args[1:])

    zwróć opts, args

definiuj gnu_getopt(args, shortopts, longopts = []):
    """getopt(args, options[, long_options]) -> opts, args

    This function works like getopt(), except that GNU style scanning
    mode is used by default. This means that option and non-option
    arguments may be intermixed. The getopt() function stops
    processing options as soon as a non-option argument is
    encountered.

    If the first character of the option string is '+', or if the
    environment variable POSIXLY_CORRECT is set, then option
    processing stops as soon as a non-option argument is encountered.

    """

    opts = []
    prog_args = []
    jeśli jest_instancją(longopts, tekst):
        longopts = [longopts]
    inaczej:
        longopts = lista(longopts)

    return_in_order = Fałsz
    jeśli shortopts.startswith('-'):
        shortopts = shortopts[1:]
        all_options_first = Fałsz
        return_in_order = Prawda
    # Allow options after non-option arguments?
    albo_jeśli shortopts.startswith('+'):
        shortopts = shortopts[1:]
        all_options_first = Prawda
    albo_jeśli os.environ.get("POSIXLY_CORRECT"):
        all_options_first = Prawda
    inaczej:
        all_options_first = Fałsz

    dopóki args:
        jeśli args[0] == '--':
            prog_args += args[1:]
            przerwij

        jeśli args[0][:2] == '--':
            jeśli return_in_order oraz prog_args:
                opts.append((Nic, prog_args))
                prog_args = []
            opts, args = do_longs(opts, args[0][2:], longopts, args[1:])
        albo_jeśli args[0][:1] == '-' oraz args[0] != '-':
            jeśli return_in_order oraz prog_args:
                opts.append((Nic, prog_args))
                prog_args = []
            opts, args = do_shorts(opts, args[0][1:], shortopts, args[1:])
        inaczej:
            jeśli all_options_first:
                prog_args += args
                przerwij
            inaczej:
                prog_args.append(args[0])
                args = args[1:]

    zwróć opts, prog_args

definiuj do_longs(opts, opt, longopts, args):
    spróbuj:
        i = opt.index('=')
    wyjąwszy BłądWartości:
        optarg = Nic
    inaczej:
        opt, optarg = opt[:i], opt[i+1:]

    has_arg, opt = long_has_args(opt, longopts)
    jeśli has_arg:
        jeśli optarg jest Nic oraz has_arg != '?':
            jeśli nie args:
                podnieś GetoptError(_('option --%s requires argument') % opt, opt)
            optarg, args = args[0], args[1:]
    albo_jeśli optarg jest nie Nic:
        podnieś GetoptError(_('option --%s must not have an argument') % opt, opt)
    opts.append(('--' + opt, optarg albo ''))
    zwróć opts, args

# Return:
#   has_arg?
#   full option name
definiuj long_has_args(opt, longopts):
    possibilities = [o dla o wewnątrz longopts jeśli o.startswith(opt)]
    jeśli nie possibilities:
        podnieś GetoptError(_('option --%s not recognized') % opt, opt)
    # Is there an exact match?
    jeśli opt wewnątrz possibilities:
        zwróć Fałsz, opt
    albo_jeśli opt + '=' wewnątrz possibilities:
        zwróć Prawda, opt
    albo_jeśli opt + '=?' wewnątrz possibilities:
        zwróć '?', opt
    # Possibilities must be unique to be accepted
    jeśli długość(possibilities) > 1:
        podnieś GetoptError(
            _("option --%s not a unique prefix; possible options: %s")
            % (opt, ", ".join(possibilities)),
            opt,
        )
    zapewnij długość(possibilities) == 1
    unique_match = possibilities[0]
    jeśli unique_match.endswith('=?'):
        zwróć '?', unique_match[:-2]
    has_arg = unique_match.endswith('=')
    jeśli has_arg:
        unique_match = unique_match[:-1]
    zwróć has_arg, unique_match

definiuj do_shorts(opts, optstring, shortopts, args):
    dopóki optstring != '':
        opt, optstring = optstring[0], optstring[1:]
        has_arg = short_has_arg(opt, shortopts)
        jeśli has_arg:
            jeśli optstring == '' oraz has_arg != '?':
                jeśli nie args:
                    podnieś GetoptError(_('option -%s requires argument') % opt,
                                      opt)
                optstring, args = args[0], args[1:]
            optarg, optstring = optstring, ''
        inaczej:
            optarg = ''
        opts.append(('-' + opt, optarg))
    zwróć opts, args

definiuj short_has_arg(opt, shortopts):
    dla i wewnątrz zakres(długość(shortopts)):
        jeśli opt == shortopts[i] != ':':
            jeśli nie shortopts.startswith(':', i+1):
                zwróć Fałsz
            jeśli shortopts.startswith('::', i+1):
                zwróć '?'
            zwróć Prawda
    podnieś GetoptError(_('option -%s not recognized') % opt, opt)

jeśli __name__ == '__main__':
    importuj sys
    wyświetl(getopt(sys.argv[1:], "a:b", ["alpha=", "beta"]))
