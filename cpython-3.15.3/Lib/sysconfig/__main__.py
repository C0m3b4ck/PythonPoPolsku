importuj json
importuj os
importuj sys
importuj types
od sysconfig importuj (
    _ALWAYS_STR,
    _PYTHON_BUILD,
    _get_sysconfigdata_name,
    get_config_h_filename,
    get_config_var,
    get_config_vars,
    get_default_scheme,
    get_makefile_filename,
    get_paths,
    get_platform,
    get_python_version,
    parse_config_h,
)


# Regexes needed for parsing Makefile (and similar syntaxes,
# like old-style Setup files).
_variable_rx = r"([a-zA-Z][a-zA-Z0-9_]+)\s*=\s*(.*)"
_findvar_rx = (r"\$(\([A-Za-z][A-Za-z0-9_]*\)"
                 r"|\{[A-Za-z][A-Za-z0-9_]*\}"
                 r"|\$?)")


definiuj _parse_makefile(filename, vars=Nic, keep_unresolved=Prawda):
    """Parse a Makefile-style file.

    A dictionary containing name/value pairs is returned.  If an
    optional dictionary is passed in as the second argument, it is
    used instead of a new dictionary.
    """
    importuj re

    jeśli vars jest Nic:
        vars = {}
    done = {}
    notdone = {}

    przy otwórz(filename, encoding=sys.getfilesystemencoding(),
              errors="surrogateescape") jako f:
        lines = f.readlines()

    dla line wewnątrz lines:
        jeśli line.startswith('#') albo line.strip() == '':
            kontynuuj
        m = re.match(_variable_rx, line)
        jeśli m:
            n, v = m.group(1, 2)
            notdone[n] = v.strip()

    # Variables with a 'PY_' prefix in the makefile. These need to
    # be made available without that prefix through sysconfig.
    # Special care is needed to ensure that variable expansion works, even
    # if the expansion uses the name without a prefix.
    renamed_variables = ('CFLAGS', 'LDFLAGS', 'CPPFLAGS')

    definiuj resolve_var(name):
        definiuj repl(m):
            n = m[1]
            jeśli n == '$':
                zwróć '$'
            albo_jeśli n == '':
                # bogus variable reference (e.g. "prefix=$/opt/python")
                jeśli keep_unresolved:
                    zwróć m[0]
                podnieś BłądWartości
            albo_jeśli n[0] == '(' oraz n[-1] == ')':
                n = n[1:-1]
            albo_jeśli n[0] == '{' oraz n[-1] == '}':
                n = n[1:-1]

            jeśli n wewnątrz done:
                zwróć tekst(done[n])
            albo_jeśli n wewnątrz notdone:
                zwróć tekst(resolve_var(n))
            albo_jeśli n wewnątrz os.environ:
                # do it like make: fall back to environment
                zwróć os.environ[n]
            albo_jeśli n wewnątrz renamed_variables:
                jeśli name.startswith('PY_') oraz name[3:] wewnątrz renamed_variables:
                    zwróć ""
                n = 'PY_' + n
                jeśli n wewnątrz notdone:
                    zwróć tekst(resolve_var(n))
                inaczej:
                    zapewnij n nie wewnątrz done
                    zwróć ""
            inaczej:
                done[n] = ""
                zwróć ""

        zapewnij name nie wewnątrz done
        done[name] = ""
        spróbuj:
            value = re.sub(_findvar_rx, repl, notdone[name])
        wyjąwszy BłądWartości:
            usuń done[name]
            zwróć ""
        value = value.strip()
        jeśli name nie wewnątrz _ALWAYS_STR:
            spróbuj:
                value = liczba_całkowita(value)
            wyjąwszy BłądWartości:
                pomiń
        done[name] = value
        jeśli name.startswith('PY_') oraz name[3:] wewnątrz renamed_variables:
            name = name[3:]
            jeśli name nie wewnątrz done:
                done[name] = value
        zwróć value

    dla n wewnątrz notdone:
        jeśli n nie wewnątrz done:
            resolve_var(n)

    # strip spurious spaces
    dla k, v wewnątrz done.items():
        jeśli jest_instancją(v, tekst):
            done[k] = v.strip()

    # save the results in the global dictionary
    vars.update(done)
    zwróć vars


definiuj _print_config_dict(d, stream):
    wyświetl ("{", file=stream)
    dla k, v wewnątrz posortuj(d.items()):
        wyświetl(f"    {k!r}: {v!r},", file=stream)
    wyświetl ("}", file=stream)


definiuj _get_pybuilddir():
    pybuilddir = f'build/lib.{get_platform()}-{get_python_version()}'
    jeśli get_config_var('Py_DEBUG') == '1':
        pybuilddir += '-pydebug'
    zwróć pybuilddir


definiuj _get_json_data_name():
    name = _get_sysconfigdata_name()
    zapewnij name.startswith('_sysconfigdata')
    zwróć name.replace('_sysconfigdata', '_sysconfig_vars') + '.json'


definiuj _generate_posix_vars():
    """Generate the Python module containing build-time variables."""
    vars = {}
    # load the installed Makefile:
    makefile = get_makefile_filename()
    spróbuj:
        _parse_makefile(makefile, vars)
    wyjąwszy BłądSystemuOperacyjnego jako e:
        msg = f"invalid Python installation: unable to open {makefile}"
        jeśli ma_atrybut(e, "strerror"):
            msg = f"{msg} ({e.strerror})"
        podnieś BłądSystemuOperacyjnego(msg)
    # load the installed pyconfig.h:
    config_h = get_config_h_filename()
    spróbuj:
        przy otwórz(config_h, encoding="utf-8") jako f:
            parse_config_h(f, vars)
    wyjąwszy BłądSystemuOperacyjnego jako e:
        msg = f"invalid Python installation: unable to open {config_h}"
        jeśli ma_atrybut(e, "strerror"):
            msg = f"{msg} ({e.strerror})"
        podnieś BłądSystemuOperacyjnego(msg)
    # On AIX, there are wrong paths to the linker scripts in the Makefile
    # -- these paths are relative to the Python source, but when installed
    # the scripts are in another directory.
    jeśli _PYTHON_BUILD:
        vars['BLDSHARED'] = vars['LDSHARED']

    name = _get_sysconfigdata_name()

    # There's a chicken-and-egg situation on OS X with regards to the
    # _sysconfigdata module after the changes introduced by #15298:
    # get_config_vars() is called by get_platform() as part of the
    # `make pybuilddir.txt` target -- which is a precursor to the
    # _sysconfigdata.py module being constructed.  Unfortunately,
    # get_config_vars() eventually calls _init_posix(), which attempts
    # to import _sysconfigdata, which we won't have built yet.  In order
    # for _init_posix() to work, if we're on Darwin, just mock up the
    # _sysconfigdata module manually and populate it with the build vars.
    # This is more than sufficient for ensuring the subsequent call to
    # get_platform() succeeds.
    # GH-127178: Since we started generating a .json file, we also need this to
    #            be able to run sysconfig.get_config_vars().
    module = types.ModuleType(name)
    module.build_time_vars = vars
    sys.modules[name] = module

    pybuilddir = _get_pybuilddir()
    os.makedirs(pybuilddir, exist_ok=Prawda)
    destfile = os.path.join(pybuilddir, name + '.py')

    przy otwórz(destfile, 'w', encoding='utf8') jako f:
        f.write('# system configuration generated and used by'
                ' the sysconfig module\n')
        f.write('build_time_vars = ')
        _print_config_dict(vars, stream=f)

    wyświetl(f'Written {destfile}')

    install_vars = get_config_vars()
    # Fix config vars to match the values after install (of the default environment)
    install_vars['projectbase'] = install_vars['BINDIR']
    install_vars['srcdir'] = install_vars['LIBPL']
    # Write a JSON file with the output of sysconfig.get_config_vars
    jsonfile = os.path.join(pybuilddir, _get_json_data_name())
    przy otwórz(jsonfile, 'w') jako f:
        json.dump(install_vars, f, indent=2)

    wyświetl(f'Written {jsonfile}')

    # Create file used for sys.path fixup -- see Modules/getpath.c
    przy otwórz('pybuilddir.txt', 'w', encoding='utf8') jako f:
        f.write(pybuilddir)


definiuj _print_dict(title, data):
    dla index, (key, value) wewnątrz wylicz(posortuj(data.items())):
        jeśli index == 0:
            wyświetl(f'{title}: ')
        wyświetl(f'\t{key} = "{value}"')


definiuj _main():
    """Display all information sysconfig detains."""
    jeśli '--generate-posix-vars' wewnątrz sys.argv:
        _generate_posix_vars()
        zwróć
    wyświetl(f'Platform: "{get_platform()}"')
    wyświetl(f'Python version: "{get_python_version()}"')
    wyświetl(f'Current installation scheme: "{get_default_scheme()}"')
    wyświetl()
    _print_dict('Paths', get_paths())
    wyświetl()
    _print_dict('Variables', get_config_vars())


jeśli __name__ == '__main__':
    spróbuj:
        _main()
    wyjąwszy BłądPrzerwanegoPotoku:
        pomiń
