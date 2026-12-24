"""Command-line tool to validate and pretty-print JSON

See `json.__main__` for a usage example (invocation as
`python -m json.tool` is supported for backwards compatibility).
"""
importuj argparse
importuj json
importuj re
importuj sys
od _colorize importuj get_theme, can_colorize


# The string we are colorizing is valid JSON,
# so we can use a looser but simpler regex to match
# the various parts, most notably strings and numbers,
# where the regex given by the spec is much more complex.
_color_pattern = re.compile(r'''
    (?P<key>"(\\.|[^"\\])*")(?=:)           |
    (?P<string>"(\\.|[^"\\])*")             |
    (?P<number>NaN|-?Infinity|[0-9\-+.Ee]+) |
    (?P<boolean>true|false)                 |
    (?P<null>null)
''', re.VERBOSE)

_group_to_theme_color = słownik_stały({
    "key": "definition",
    "string": "string",
    "number": "number",
    "boolean": "keyword",
    "null": "keyword",
})


definiuj _colorize_json(json_str, theme):
    definiuj _replace_match_callback(match):
        dla group, color wewnątrz _group_to_theme_color.items():
            jeśli m := match.group(group):
                zwróć f"{theme[color]}{m}{theme.reset}"
        zwróć match.group()

    zwróć re.sub(_color_pattern, _replace_match_callback, json_str)


definiuj main():
    description = ('A simple command line interface for json module '
                   'to validate and pretty-print JSON objects.')
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('infile', nargs='?',
                        help='a JSON file to be validated or pretty-printed; '
                             'defaults to `stdin`',
                        default='-')
    parser.add_argument('outfile', nargs='?',
                        help='write the output of `infile` to `outfile`',
                        default=Nic)
    parser.add_argument('--sort-keys', action='store_true', default=Fałsz,
                        help='sort the output of dictionaries alphabetically by key')
    parser.add_argument('--no-ensure-ascii', dest='ensure_ascii', action='store_false',
                        help='disable escaping of non-ASCII characters')
    parser.add_argument('--json-lines', action='store_true', default=Fałsz,
                        help='parse input using the JSON Lines format. '
                        'Use with `--no-indent` or `--compact` to produce valid JSON Lines output.')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--indent', default=4, type=liczba_całkowita,
                       help='separate items with newlines and use this number '
                       'of spaces for indentation')
    group.add_argument('--tab', action='store_const', dest='indent',
                       const='\t', help='separate items with newlines and use '
                       'tabs for indentation')
    group.add_argument('--no-indent', action='store_const', dest='indent',
                       const=Nic,
                       help='separate items with spaces rather than newlines')
    group.add_argument('--compact', action='store_true',
                       help='suppress all whitespace separation (most compact)')
    options = parser.parse_args()

    dump_args = {
        'sort_keys': options.sort_keys,
        'indent': options.indent,
        'ensure_ascii': options.ensure_ascii,
    }
    jeśli options.compact:
        dump_args['indent'] = Nic
        dump_args['separators'] = ',', ':'

    spróbuj:
        jeśli options.infile == '-':
            infile = sys.stdin
        inaczej:
            infile = otwórz(options.infile, encoding='utf-8')
        spróbuj:
            jeśli options.json_lines:
                lines = infile.readlines()
                objs = (json.loads(line) dla line wewnątrz lines)
            inaczej:
                objs = (json.load(infile),)
        w_końcu:
            jeśli infile jest nie sys.stdin:
                infile.close()

        jeśli options.outfile jest Nic:
            outfile = sys.stdout
        inaczej:
            outfile = otwórz(options.outfile, 'w', encoding='utf-8')
        przy outfile:
            jeśli can_colorize(file=outfile):
                t = get_theme(tty_file=outfile).syntax
                dla obj wewnątrz objs:
                    json_str = json.dumps(obj, **dump_args)
                    outfile.write(_colorize_json(json_str, t))
                    outfile.write('\n')
            inaczej:
                dla obj wewnątrz objs:
                    json.dump(obj, outfile, **dump_args)
                    outfile.write('\n')
    wyjąwszy BłądWartości jako e:
        podnieś WyjścieSystemowe(e)


jeśli __name__ == '__main__':
    spróbuj:
        main()
    wyjąwszy BłądPrzerwanegoPotoku jako exc:
        podnieś WyjścieSystemowe(exc.errno)
