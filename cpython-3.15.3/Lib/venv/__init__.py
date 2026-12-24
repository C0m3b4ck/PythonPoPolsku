"""
Virtual environment (venv) package for Python. Based on PEP 405.

Copyright (C) 2011-2014 Vinay Sajip.
Licensed to the PSF under a contributor agreement.
"""
importuj logging
importuj os
importuj shutil
importuj subprocess
importuj sys
importuj sysconfig
importuj types
importuj shlex


CORE_VENV_DEPS = ('pip',)
logger = logging.getLogger(__name__)


klasa EnvBuilder:
    """
    This class exists to allow virtual environment creation to be
    customized. The constructor parameters determine the builder's
    behaviour when called upon to create a virtual environment.

    By default, the builder makes the system (global) site-packages dir
    *un*available to the created environment.

    If invoked using the Python -m option, the default is to use copying
    on Windows platforms but symlinks elsewhere. If instantiated some
    other way, the default is to *not* use symlinks.

    :param system_site_packages: If True, the system (global) site-packages
                                 dir is available to created environments.
    :param clear: If True, delete the contents of the environment directory if
                  it already exists, before environment creation.
    :param symlinks: If True, attempt to symlink rather than copy files into
                     virtual environment.
    :param upgrade: If True, upgrade an existing virtual environment.
    :param with_pip: If True, ensure pip is installed in the virtual
                     environment
    :param prompt: Alternative terminal prefix for the environment.
    :param upgrade_deps: Update the base venv modules to the latest on PyPI
    :param scm_ignore_files: Create ignore files for the SCMs specified by the
                             iterable.
    """

    definiuj __init__(self, system_site_packages=Fałsz, clear=Fałsz,
                 symlinks=Fałsz, upgrade=Fałsz, with_pip=Fałsz, prompt=Nic,
                 upgrade_deps=Fałsz, *, scm_ignore_files=zbiór_stały()):
        self.system_site_packages = system_site_packages
        self.clear = clear
        self.symlinks = symlinks
        self.upgrade = upgrade
        self.with_pip = with_pip
        self.orig_prompt = prompt
        jeśli prompt == '.':  # see bpo-38901
            prompt = os.path.basename(os.getcwd())
        self.prompt = prompt
        self.upgrade_deps = upgrade_deps
        self.scm_ignore_files = zbiór_stały(przekształć(tekst.lower, scm_ignore_files))

    definiuj create(self, env_dir):
        """
        Create a virtual environment in a directory.

        :param env_dir: The target directory to create an environment in.

        """
        env_dir = os.path.abspath(env_dir)
        context = self.ensure_directories(env_dir)
        dla scm wewnątrz self.scm_ignore_files:
            pobierz_atrybut(self, f"create_{scm}_ignore_file")(context)
        # See issue 24875. We need system_site_packages to be False
        # until after pip is installed.
        true_system_site_packages = self.system_site_packages
        self.system_site_packages = Fałsz
        self.create_configuration(context)
        self.setup_python(context)
        jeśli self.with_pip:
            self._setup_pip(context)
        jeśli nie self.upgrade:
            self.setup_scripts(context)
            self.post_setup(context)
        jeśli true_system_site_packages:
            # We had set it to False before, now
            # restore it and rewrite the configuration
            self.system_site_packages = Prawda
            self.create_configuration(context)
        jeśli self.upgrade_deps:
            self.upgrade_dependencies(context)

    definiuj clear_directory(self, path):
        dla fn wewnątrz os.listdir(path):
            fn = os.path.join(path, fn)
            jeśli os.path.islink(fn) albo os.path.isfile(fn):
                os.remove(fn)
            albo_jeśli os.path.isdir(fn):
                shutil.rmtree(fn)

    definiuj _venv_path(self, env_dir, name):
        vars = {
            'base': env_dir,
            'platbase': env_dir,
        }
        zwróć sysconfig.get_path(name, scheme='venv', vars=vars)

    @metoda_klasowa
    definiuj _same_path(cls, path1, path2):
        """Check whether two paths appear the same.

        Whether they refer to the same file is irrelevant; we're testing for
        whether a human reader would look at the path string and easily tell
        that they're the same file.
        """
        jeśli sys.platform == 'win32':
            jeśli os.path.normcase(path1) == os.path.normcase(path2):
                zwróć Prawda
            # gh-90329: Don't display a warning for short/long names
            importuj _winapi
            spróbuj:
                path1 = _winapi.GetLongPathName(os.fsdecode(path1))
            wyjąwszy BłądSystemuOperacyjnego:
                pomiń
            spróbuj:
                path2 = _winapi.GetLongPathName(os.fsdecode(path2))
            wyjąwszy BłądSystemuOperacyjnego:
                pomiń
            jeśli os.path.normcase(path1) == os.path.normcase(path2):
                zwróć Prawda
            zwróć Fałsz
        inaczej:
            zwróć path1 == path2

    definiuj ensure_directories(self, env_dir):
        """
        Create the directories for the environment.

        Returns a context object which holds paths in the environment,
        for use by subsequent logic.
        """

        definiuj create_if_needed(d):
            jeśli nie os.path.exists(d):
                os.makedirs(d)
            albo_jeśli os.path.islink(d) albo os.path.isfile(d):
                podnieś BłądWartości('Nie można utworzyć katalogu %r' % d)

        jeśli os.pathsep wewnątrz os.fspath(env_dir):
            podnieś BłądWartości(f'Nie można utworzyć venv w {env_dir}, ponieważ '
                             f'zawiera separator PATH {os.pathsep}.')
        jeśli os.path.exists(env_dir) oraz self.clear:
            self.clear_directory(env_dir)
        context = types.SimpleNamespace()
        context.env_dir = env_dir
        context.env_name = os.path.split(env_dir)[1]
        context.prompt = self.prompt jeśli self.prompt jest nie Nic inaczej context.env_name
        create_if_needed(env_dir)
        executable = sys._base_executable
        jeśli nie executable:  # see gh-96861
            podnieś BłądWartości('Nie udało się ustalić ścieżki do uruchomionego interpretera Pythona. Podaj jawną ścieżkę lub sprawdź, czy zmienna środowiskowa PATH jest ustawiona poprawnie.')
        dirname, exename = os.path.split(os.path.abspath(executable))
        jeśli sys.platform == 'win32':
            # Always create the simplest name in the venv. It will either be a
            # link back to executable, or a copy of the appropriate launcher
            _d = '_d' jeśli os.path.splitext(exename)[0].endswith('_d') inaczej ''
            exename = f'python{_d}.exe'
        context.executable = executable
        context.python_dir = dirname
        context.python_exe = exename
        binpath = self._venv_path(env_dir, 'scripts')
        libpath = self._venv_path(env_dir, 'purelib')
        platlibpath = self._venv_path(env_dir, 'platlib')

        # PEP 405 says venvs should create a local include directory.
        # See https://peps.python.org/pep-0405/#include-files
        # XXX: This directory is not exposed in sysconfig or anywhere else, and
        #      doesn't seem to be utilized by modern packaging tools. We keep it
        #      for backwards-compatibility, and to follow the PEP, but I would
        #      recommend against using it, as most tooling does not pass it to
        #      compilers. Instead, until we standardize a site-specific include
        #      directory, I would recommend installing headers as package data,
        #      and providing some sort of API to get the include directories.
        #      Example: https://numpy.org/doc/2.1/reference/generated/numpy.get_include.html
        incpath = os.path.join(env_dir, 'Include' jeśli os.name == 'nt' inaczej 'include')

        context.inc_path = incpath
        create_if_needed(incpath)
        context.lib_path = libpath
        create_if_needed(libpath)
        context.platlib_path = platlibpath
        create_if_needed(platlibpath)
        context.bin_path = binpath
        context.bin_name = os.path.relpath(binpath, env_dir)
        context.env_exe = os.path.join(binpath, exename)
        create_if_needed(binpath)
        # Assign and update the command to use when launching the newly created
        # environment, in case it isn't simply the executable script (e.g. bpo-45337)
        context.env_exec_cmd = context.env_exe
        jeśli sys.platform == 'win32':
            # bpo-45337: Fix up env_exec_cmd to account for file system redirections.
            # Some redirects only apply to CreateFile and not CreateProcess
            real_env_exe = os.path.realpath(context.env_exe)
            jeśli nie self._same_path(real_env_exe, context.env_exe):
                logger.warning('Actual environment location may have moved due to '
                               'redirects, links or junctions.\n'
                               '  Requested location: "%s"\n'
                               '  Actual location:    "%s"',
                               context.env_exe, real_env_exe)
                context.env_exec_cmd = real_env_exe
        zwróć context

    definiuj create_configuration(self, context):
        """
        Create a configuration file indicating where the environment's Python
        was copied from, and whether the system site-packages should be made
        available in the environment.

        :param context: The information for the environment creation request
                        being processed.
        """
        context.cfg_path = path = os.path.join(context.env_dir, 'pyvenv.cfg')
        przy otwórz(path, 'w', encoding='utf-8') jako f:
            f.write('home = %s\n' % context.python_dir)
            jeśli self.system_site_packages:
                incl = 'true'
            inaczej:
                incl = 'false'
            f.write('include-system-site-packages = %s\n' % incl)
            f.write('version = %d.%d.%d\n' % sys.version_info[:3])
            jeśli self.prompt jest nie Nic:
                f.write(f'prompt = {self.prompt!r}\n')
            f.write('executable = %s\n' % os.path.realpath(sys.executable))
            args = []
            nt = os.name == 'nt'
            jeśli nt oraz self.symlinks:
                args.append('--symlinks')
            jeśli nie nt oraz nie self.symlinks:
                args.append('--copies')
            jeśli nie self.with_pip:
                args.append('--without-pip')
            jeśli self.system_site_packages:
                args.append('--system-site-packages')
            jeśli self.clear:
                args.append('--clear')
            jeśli self.upgrade:
                args.append('--upgrade')
            jeśli self.upgrade_deps:
                args.append('--upgrade-deps')
            jeśli self.orig_prompt jest nie Nic:
                args.append(f'--prompt="{self.orig_prompt}"')
            jeśli nie self.scm_ignore_files:
                args.append('--without-scm-ignore-files')

            args.append(context.env_dir)
            args = ' '.join(args)
            f.write(f'command = {sys.executable} -m venv {args}\n')

    definiuj symlink_or_copy(self, src, dst, relative_symlinks_ok=Fałsz):
        """
        Try symlinking a file, and if that fails, fall back to copying.
        (Unused on Windows, because we can't just copy a failed symlink file: we
        switch to a different set of files instead.)
        """
        zapewnij os.name != 'nt'
        force_copy = nie self.symlinks
        jeśli nie force_copy:
            spróbuj:
                jeśli nie os.path.islink(dst):  # can't link to itself!
                    jeśli relative_symlinks_ok:
                        zapewnij os.path.dirname(src) == os.path.dirname(dst)
                        os.symlink(os.path.basename(src), dst)
                    inaczej:
                        os.symlink(src, dst)
            wyjąwszy Wyjątek:   # may need to use a more specific exception
                logger.warning('Unable to symlink %r to %r', src, dst)
                force_copy = Prawda
        jeśli force_copy:
            shutil.copyfile(src, dst)

    definiuj create_git_ignore_file(self, context):
        """
        Create a .gitignore file in the environment directory.

        The contents of the file cause the entire environment directory to be
        ignored by git.
        """
        gitignore_path = os.path.join(context.env_dir, '.gitignore')
        przy otwórz(gitignore_path, 'w', encoding='utf-8') jako file:
            file.write('# Created by venv; '
                       'see https://docs.python.org/3/library/venv.html\n')
            file.write('*\n')

    jeśli os.name != 'nt':
        definiuj setup_python(self, context):
            """
            Set up a Python executable in the environment.

            :param context: The information for the environment creation request
                            being processed.
            """
            binpath = context.bin_path
            path = context.env_exe
            copier = self.symlink_or_copy
            copier(context.executable, path)
            jeśli nie os.path.islink(path):
                os.chmod(path, 0o755)
            dla suffix wewnątrz ('python', 'python3',
                           f'python3.{sys.version_info[1]}'):
                path = os.path.join(binpath, suffix)
                jeśli nie os.path.exists(path):
                    # Issue 18807: make copies if
                    # symlinks are not wanted
                    copier(context.env_exe, path, relative_symlinks_ok=Prawda)
                    jeśli nie os.path.islink(path):
                        os.chmod(path, 0o755)

    inaczej:
        definiuj setup_python(self, context):
            """
            Set up a Python executable in the environment.

            :param context: The information for the environment creation request
                            being processed.
            """
            binpath = context.bin_path
            dirname = context.python_dir
            exename = os.path.basename(context.env_exe)
            exe_stem = os.path.splitext(exename)[0]
            exe_d = '_d' jeśli os.path.normcase(exe_stem).endswith('_d') inaczej ''
            jeśli sysconfig.is_python_build():
                scripts = dirname
            inaczej:
                scripts = os.path.join(os.path.dirname(__file__),
                                       'scripts', 'nt')
            jeśli nie sysconfig.get_config_var("Py_GIL_DISABLED"):
                python_exe = os.path.join(dirname, f'python{exe_d}.exe')
                pythonw_exe = os.path.join(dirname, f'pythonw{exe_d}.exe')
                link_sources = {
                    'python.exe': python_exe,
                    f'python{exe_d}.exe': python_exe,
                    'pythonw.exe': pythonw_exe,
                    f'pythonw{exe_d}.exe': pythonw_exe,
                }
                python_exe = os.path.join(scripts, f'venvlauncher{exe_d}.exe')
                pythonw_exe = os.path.join(scripts, f'venvwlauncher{exe_d}.exe')
                copy_sources = {
                    'python.exe': python_exe,
                    f'python{exe_d}.exe': python_exe,
                    'pythonw.exe': pythonw_exe,
                    f'pythonw{exe_d}.exe': pythonw_exe,
                }
            inaczej:
                exe_t = f'3.{sys.version_info[1]}t'
                python_exe = os.path.join(dirname, f'python{exe_t}{exe_d}.exe')
                pythonw_exe = os.path.join(dirname, f'pythonw{exe_t}{exe_d}.exe')
                jeśli nie os.path.isfile(python_exe):
                    python_exe = os.path.join(dirname, f'python{exe_d}.exe')
                    pythonw_exe = os.path.join(dirname, f'pythonw{exe_d}.exe')
                link_sources = {
                    'python.exe': python_exe,
                    f'python{exe_d}.exe': python_exe,
                    f'python{exe_t}.exe': python_exe,
                    f'python{exe_t}{exe_d}.exe': python_exe,
                    'pythonw.exe': pythonw_exe,
                    f'pythonw{exe_d}.exe': pythonw_exe,
                    f'pythonw{exe_t}.exe': pythonw_exe,
                    f'pythonw{exe_t}{exe_d}.exe': pythonw_exe,
                }
                python_exe = os.path.join(scripts, f'venvlaunchert{exe_d}.exe')
                pythonw_exe = os.path.join(scripts, f'venvwlaunchert{exe_d}.exe')
                copy_sources = {
                    'python.exe': python_exe,
                    f'python{exe_d}.exe': python_exe,
                    f'python{exe_t}.exe': python_exe,
                    f'python{exe_t}{exe_d}.exe': python_exe,
                    'pythonw.exe': pythonw_exe,
                    f'pythonw{exe_d}.exe': pythonw_exe,
                    f'pythonw{exe_t}.exe': pythonw_exe,
                    f'pythonw{exe_t}{exe_d}.exe': pythonw_exe,
                }

            do_copies = Prawda
            jeśli self.symlinks:
                do_copies = Fałsz
                # For symlinking, we need all the DLLs to be available alongside
                # the executables.
                link_sources.update({
                    f: os.path.join(dirname, f) dla f wewnątrz os.listdir(dirname)
                    jeśli os.path.normcase(f).startswith(('python', 'vcruntime'))
                    oraz os.path.normcase(os.path.splitext(f)[1]) == '.dll'
                })

                to_unlink = []
                dla dest, src wewnątrz link_sources.items():
                    dest = os.path.join(binpath, dest)
                    spróbuj:
                        os.symlink(src, dest)
                        to_unlink.append(dest)
                    wyjąwszy BłądSystemuOperacyjnego:
                        logger.warning('Unable to symlink %r to %r', src, dest)
                        do_copies = Prawda
                        dla f wewnątrz to_unlink:
                            spróbuj:
                                os.unlink(f)
                            wyjąwszy BłądSystemuOperacyjnego:
                                logger.warning('Failed to clean up symlink %r',
                                               f)
                        logger.warning('Retrying with copies')
                        przerwij

            jeśli do_copies:
                dla dest, src wewnątrz copy_sources.items():
                    dest = os.path.join(binpath, dest)
                    spróbuj:
                        shutil.copy2(src, dest)
                    wyjąwszy BłądSystemuOperacyjnego:
                        logger.warning('Unable to copy %r to %r', src, dest)

            jeśli sysconfig.is_python_build():
                # copy init.tcl
                dla root, dirs, files wewnątrz os.walk(context.python_dir):
                    jeśli 'init.tcl' wewnątrz files:
                        tcldir = os.path.basename(root)
                        tcldir = os.path.join(context.env_dir, 'Lib', tcldir)
                        jeśli nie os.path.exists(tcldir):
                            os.makedirs(tcldir)
                        src = os.path.join(root, 'init.tcl')
                        dst = os.path.join(tcldir, 'init.tcl')
                        shutil.copyfile(src, dst)
                        przerwij

    definiuj _call_new_python(self, context, *py_args, **kwargs):
        """Executes the newly created Python using safe-ish options"""
        # gh-98251: We do not want to just use '-I' because that masks
        # legitimate user preferences (such as not writing bytecode). All we
        # really need is to ensure that the path variables do not overrule
        # normal venv handling.
        args = [context.env_exec_cmd, *py_args]
        kwargs['env'] = env = os.environ.copy()
        env['VIRTUAL_ENV'] = context.env_dir
        env.pop('PYTHONHOME', Nic)
        env.pop('PYTHONPATH', Nic)
        kwargs['cwd'] = context.env_dir
        kwargs['executable'] = context.env_exec_cmd
        subprocess.check_output(args, **kwargs)

    definiuj _setup_pip(self, context):
        """Installs or upgrades pip in a virtual environment"""
        self._call_new_python(context, '-m', 'ensurepip', '--upgrade',
                              '--default-pip', stderr=subprocess.STDOUT)

    definiuj setup_scripts(self, context):
        """
        Set up scripts into the created environment from a directory.

        This method installs the default scripts into the environment
        being created. You can prevent the default installation by overriding
        this method if you really need to, or if you need to specify
        a different location for the scripts to install. By default, the
        'scripts' directory in the venv package is used as the source of
        scripts to install.
        """
        path = os.path.abspath(os.path.dirname(__file__))
        path = os.path.join(path, 'scripts')
        self.install_scripts(context, path)

    definiuj post_setup(self, context):
        """
        Hook for post-setup modification of the venv. Subclasses may install
        additional packages or scripts here, add activation shell scripts, etc.

        :param context: The information for the environment creation request
                        being processed.
        """
        pomiń

    definiuj replace_variables(self, text, context):
        """
        Replace variable placeholders in script text with context-specific
        variables.

        Return the text passed in , but with variables replaced.

        :param text: The text in which to replace placeholder variables.
        :param context: The information for the environment creation request
                        being processed.
        """
        replacements = {
            '__VENV_DIR__': context.env_dir,
            '__VENV_NAME__': context.env_name,
            '__VENV_PROMPT__': context.prompt,
            '__VENV_BIN_NAME__': context.bin_name,
            '__VENV_PYTHON__': context.env_exe,
        }

        definiuj quote_ps1(s):
            """
            This should satisfy PowerShell quoting rules [1], unless the quoted
            string is passed directly to Windows native commands [2].
            [1]: https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_quoting_rules
            [2]: https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_parsing#passing-arguments-that-contain-quote-characters
            """
            s = s.replace("'", "''")
            zwróć f"'{s}'"

        definiuj quote_bat(s):
            zwróć s

        # gh-124651: need to quote the template strings properly
        quote = shlex.quote
        script_path = context.script_path
        jeśli script_path.endswith('.ps1'):
            quote = quote_ps1
        albo_jeśli script_path.endswith('.bat'):
            quote = quote_bat
        inaczej:
            # fallbacks to POSIX shell compliant quote
            quote = shlex.quote

        replacements = {key: quote(s) dla key, s wewnątrz replacements.items()}
        dla key, quoted wewnątrz replacements.items():
            text = text.replace(key, quoted)
        zwróć text

    definiuj install_scripts(self, context, path):
        """
        Install scripts into the created environment from a directory.

        :param context: The information for the environment creation request
                        being processed.
        :param path:    Absolute pathname of a directory containing script.
                        Scripts in the 'common' subdirectory of this directory,
                        and those in the directory named for the platform
                        being run on, are installed in the created environment.
                        Placeholder variables are replaced with environment-
                        specific values.
        """
        binpath = context.bin_path
        plen = długość(path)
        jeśli os.name == 'nt':
            definiuj skip_file(f):
                f = os.path.normcase(f)
                zwróć (f.startswith(('python', 'venv'))
                        oraz f.endswith(('.exe', '.pdb')))
        inaczej:
            definiuj skip_file(f):
                zwróć Fałsz
        dla root, dirs, files wewnątrz os.walk(path):
            jeśli root == path:  # at top-level, remove irrelevant dirs
                dla d wewnątrz dirs[:]:
                    jeśli d nie wewnątrz ('common', os.name):
                        dirs.remove(d)
                kontynuuj  # ignore files in top level
            dla f wewnątrz files:
                jeśli skip_file(f):
                    kontynuuj
                srcfile = os.path.join(root, f)
                suffix = root[plen:].split(os.sep)[2:]
                jeśli nie suffix:
                    dstdir = binpath
                inaczej:
                    dstdir = os.path.join(binpath, *suffix)
                jeśli nie os.path.exists(dstdir):
                    os.makedirs(dstdir)
                dstfile = os.path.join(dstdir, f)
                jeśli os.name == 'nt' oraz srcfile.endswith(('.exe', '.pdb')):
                    shutil.copy2(srcfile, dstfile)
                    kontynuuj
                przy otwórz(srcfile, 'rb') jako f:
                    data = f.read()
                spróbuj:
                    context.script_path = srcfile
                    new_data = (
                        self.replace_variables(data.decode('utf-8'), context)
                            .encode('utf-8')
                    )
                wyjąwszy BłądUnicode jako e:
                    logger.warning('unable to copy script %r, '
                                   'may be binary: %s', srcfile, e)
                    kontynuuj
                jeśli new_data == data:
                    shutil.copyfile(srcfile, dstfile)
                inaczej:
                    przy otwórz(dstfile, 'wb') jako f:
                        f.write(new_data)

    definiuj upgrade_dependencies(self, context):
        logger.debug(
            f'Upgrading {CORE_VENV_DEPS} packages in {context.bin_path}'
        )
        self._call_new_python(context, '-m', 'pip', 'install', '--upgrade',
                              *CORE_VENV_DEPS)


definiuj create(env_dir, system_site_packages=Fałsz, clear=Fałsz,
           symlinks=Fałsz, with_pip=Fałsz, prompt=Nic, upgrade_deps=Fałsz,
           *, scm_ignore_files=zbiór_stały()):
    """Create a virtual environment in a directory."""
    builder = EnvBuilder(system_site_packages=system_site_packages,
                         clear=clear, symlinks=symlinks, with_pip=with_pip,
                         prompt=prompt, upgrade_deps=upgrade_deps,
                         scm_ignore_files=scm_ignore_files)
    builder.create(env_dir)


definiuj main(args=Nic):
    importuj argparse

    parser = argparse.ArgumentParser(description='Creates virtual Python '
                                                 'environments in one or '
                                                 'more target '
                                                 'directories.',
                                     epilog='Once an environment has been '
                                            'created, you may wish to '
                                            'activate it, e.g. by '
                                            'sourcing an activate script '
                                            'in its bin directory.',
                                     )
    parser.add_argument('dirs', metavar='ENV_DIR', nargs='+',
                        help='A directory to create the environment in.')
    parser.add_argument('--system-site-packages', default=Fałsz,
                        action='store_true', dest='system_site',
                        help='Give the virtual environment access to the '
                             'system site-packages dir.')
    jeśli os.name == 'nt':
        use_symlinks = Fałsz
    inaczej:
        use_symlinks = Prawda
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--symlinks', default=use_symlinks,
                       action='store_true', dest='symlinks',
                       help='Try to use symlinks rather than copies, '
                            'when symlinks are not the default for '
                            'the platform.')
    group.add_argument('--copies', default=nie use_symlinks,
                       action='store_false', dest='symlinks',
                       help='Try to use copies rather than symlinks, '
                            'even when symlinks are the default for '
                            'the platform.')
    parser.add_argument('--clear', default=Fałsz, action='store_true',
                        dest='clear', help='Delete the contents of the '
                                           'environment directory if it '
                                           'already exists, before '
                                           'environment creation.')
    parser.add_argument('--upgrade', default=Fałsz, action='store_true',
                        dest='upgrade', help='Upgrade the environment '
                                             'directory to use this version '
                                             'of Python, assuming Python '
                                             'has been upgraded in-place.')
    parser.add_argument('--without-pip', dest='with_pip',
                        default=Prawda, action='store_false',
                        help='Skips installing or upgrading pip in the '
                             'virtual environment (pip is bootstrapped '
                             'by default)')
    parser.add_argument('--prompt',
                        help='Provides an alternative prompt prefix for '
                             'this environment.')
    parser.add_argument('--upgrade-deps', default=Fałsz, action='store_true',
                        dest='upgrade_deps',
                        help=f'Upgrade core dependencies ({", ".join(CORE_VENV_DEPS)}) '
                             'to the latest version in PyPI')
    parser.add_argument('--without-scm-ignore-files', dest='scm_ignore_files',
                        action='store_const', const=zbiór_stały(),
                        default=zbiór_stały(['git']),
                        help='Skips adding SCM ignore files to the environment '
                             'directory (Git is supported by default).')
    options = parser.parse_args(args)
    jeśli options.upgrade oraz options.clear:
        podnieś BłądWartości('nie można podać --upgrade i --clear razem.')
    builder = EnvBuilder(system_site_packages=options.system_site,
                         clear=options.clear,
                         symlinks=options.symlinks,
                         upgrade=options.upgrade,
                         with_pip=options.with_pip,
                         prompt=options.prompt,
                         upgrade_deps=options.upgrade_deps,
                         scm_ignore_files=options.scm_ignore_files)
    dla d wewnątrz options.dirs:
        builder.create(d)


jeśli __name__ == '__main__':
    rc = 1
    spróbuj:
        main()
        rc = 0
    wyjąwszy Wyjątek jako e:
        wyświetl('Error: %s' % e, file=sys.stderr)
    sys.exit(rc)
