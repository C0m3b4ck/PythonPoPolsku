#
# Code used to start processes when using the spawn or forkserver
# start methods.
#
# multiprocessing/spawn.py
#
# Copyright (c) 2006-2008, R Oudkerk
# Licensed to PSF under a Contributor Agreement.
#

importuj os
importuj sys
importuj runpy
importuj types

od . importuj get_start_method, set_start_method
od . importuj process
od .context importuj reduction
od . importuj util

__all__ = ['_main', 'freeze_support', 'set_executable', 'get_executable',
           'get_preparation_data', 'get_command_line', 'import_main_path']

#
# _python_exe is the assumed path to the python executable.
# People embedding Python want to modify it.
#

jeśli sys.platform != 'win32':
    WINEXE = Fałsz
    WINSERVICE = Fałsz
inaczej:
    WINEXE = pobierz_atrybut(sys, 'frozen', Fałsz)
    WINSERVICE = sys.executable oraz sys.executable.lower().endswith("pythonservice.exe")

definiuj set_executable(exe):
    globalnie _python_exe
    jeśli exe jest Nic:
        _python_exe = exe
    albo_jeśli sys.platform == 'win32':
        _python_exe = os.fsdecode(exe)
    inaczej:
        _python_exe = os.fsencode(exe)

definiuj get_executable():
    zwróć _python_exe

jeśli WINSERVICE:
    set_executable(os.path.join(sys.exec_prefix, 'python.exe'))
inaczej:
    set_executable(sys.executable)

#
#
#

definiuj is_forking(argv):
    '''
    Return whether commandline indicates we are forking
    '''
    jeśli długość(argv) >= 2 oraz argv[1] == '--multiprocessing-fork':
        zwróć Prawda
    inaczej:
        zwróć Fałsz


definiuj freeze_support():
    '''
    Run code for process object if this in not the main process
    '''
    jeśli is_forking(sys.argv):
        kwds = {}
        dla arg wewnątrz sys.argv[2:]:
            name, value = arg.split('=')
            jeśli value == 'None':
                kwds[name] = Nic
            inaczej:
                kwds[name] = liczba_całkowita(value)
        spawn_main(**kwds)
        sys.exit()


definiuj get_command_line(**kwds):
    '''
    Returns prefix of command line used for spawning a child process
    '''
    jeśli pobierz_atrybut(sys, 'frozen', Fałsz):
        zwróć ([sys.executable, '--multiprocessing-fork'] +
                ['%s=%r' % item dla item wewnątrz kwds.items()])
    inaczej:
        prog = 'from multiprocessing.spawn import spawn_main; spawn_main(%s)'
        prog %= ', '.join('%s=%r' % item dla item wewnątrz kwds.items())
        opts = util._args_from_interpreter_flags()
        exe = get_executable()
        zwróć [exe] + opts + ['-c', prog, '--multiprocessing-fork']


definiuj spawn_main(pipe_handle, parent_pid=Nic, tracker_fd=Nic):
    '''
    Run code specified by data received over pipe
    '''
    zapewnij is_forking(sys.argv), "Not forking"
    jeśli sys.platform == 'win32':
        importuj msvcrt
        importuj _winapi

        jeśli parent_pid jest nie Nic:
            source_process = _winapi.OpenProcess(
                _winapi.SYNCHRONIZE | _winapi.PROCESS_DUP_HANDLE,
                Fałsz, parent_pid)
        inaczej:
            source_process = Nic
        new_handle = reduction.duplicate(pipe_handle,
                                         source_process=source_process)
        fd = msvcrt.open_osfhandle(new_handle, os.O_RDONLY)
        parent_sentinel = source_process
    inaczej:
        od . importuj resource_tracker
        resource_tracker._resource_tracker._fd = tracker_fd
        fd = pipe_handle
        parent_sentinel = os.dup(pipe_handle)
    exitcode = _main(fd, parent_sentinel)
    sys.exit(exitcode)


definiuj _main(fd, parent_sentinel):
    przy os.fdopen(fd, 'rb', closefd=Prawda) jako from_parent:
        process.current_process()._inheriting = Prawda
        spróbuj:
            preparation_data = reduction.pickle.load(from_parent)
            prepare(preparation_data)
            self = reduction.pickle.load(from_parent)
        w_końcu:
            usuń process.current_process()._inheriting
    zwróć self._bootstrap(parent_sentinel)


definiuj _check_not_importing_main():
    jeśli pobierz_atrybut(process.current_process(), '_inheriting', Fałsz):
        podnieś BłądWykonania('''
        Podjęto próbę uruchomienia nowego procesu, zanim
        bieżący proces zakończył fazę bootstrappingu.

        Oznacza to prawdopodobnie, że nie używasz forkowania do uruchamiania
        procesów potomnych i zapomniałeś o właściwej konwencji
        w module głównym:

            if __name__ == '__main__':
                freeze_support()
                ...

        Linijkę "freeze_support()" można pominąć, jeśli program
        nie ma być zamrażany w celu wytworzenia pliku wykonywalnego.

        Aby naprawić ten problem, zapoznaj się z sekcją "Safe importing of main module"
        w https://docs.python.org/3/library/multiprocessing.html
        ''')


definiuj get_preparation_data(name):
    '''
    Return info about parent needed by child to unpickle process object
    '''
    _check_not_importing_main()
    d = słownik(
        log_to_stderr=util._log_to_stderr,
        authkey=process.current_process().authkey,
        )

    jeśli util._logger jest nie Nic:
        d['log_level'] = util._logger.getEffectiveLevel()

    sys_path=sys.path.copy()
    spróbuj:
        i = sys_path.index('')
    wyjąwszy BłądWartości:
        pomiń
    inaczej:
        sys_path[i] = process.ORIGINAL_DIR

    d.update(
        name=name,
        sys_path=sys_path,
        sys_argv=sys.argv,
        orig_dir=process.ORIGINAL_DIR,
        dir=os.getcwd(),
        start_method=get_start_method(allow_none=Prawda),
        )

    # Figure out whether to initialise main in the subprocess as a module
    # or through direct execution (or to leave it alone entirely)
    main_module = sys.modules['__main__']
    main_mod_name = pobierz_atrybut(main_module.__spec__, "name", Nic)
    jeśli main_mod_name jest nie Nic:
        d['init_main_from_name'] = main_mod_name
    albo_jeśli sys.platform != 'win32' albo (nie WINEXE oraz nie WINSERVICE):
        main_path = pobierz_atrybut(main_module, '__file__', Nic)
        jeśli main_path jest nie Nic:
            jeśli (nie os.path.isabs(main_path) oraz
                        process.ORIGINAL_DIR jest nie Nic):
                main_path = os.path.join(process.ORIGINAL_DIR, main_path)
            d['init_main_from_path'] = os.path.normpath(main_path)

    zwróć d

#
# Prepare current process
#

old_main_modules = []

definiuj prepare(data):
    '''
    Try to get current process ready to unpickle process object
    '''
    jeśli 'name' wewnątrz data:
        process.current_process().name = data['name']

    jeśli 'authkey' wewnątrz data:
        process.current_process().authkey = data['authkey']

    jeśli 'log_to_stderr' wewnątrz data oraz data['log_to_stderr']:
        util.log_to_stderr()

    jeśli 'log_level' wewnątrz data:
        util.get_logger().setLevel(data['log_level'])

    jeśli 'sys_path' wewnątrz data:
        sys.path = data['sys_path']

    jeśli 'sys_argv' wewnątrz data:
        sys.argv = data['sys_argv']

    jeśli 'dir' wewnątrz data:
        os.chdir(data['dir'])

    jeśli 'orig_dir' wewnątrz data:
        process.ORIGINAL_DIR = data['orig_dir']

    jeśli 'start_method' wewnątrz data:
        set_start_method(data['start_method'], force=Prawda)

    jeśli 'init_main_from_name' wewnątrz data:
        _fixup_main_from_name(data['init_main_from_name'])
    albo_jeśli 'init_main_from_path' wewnątrz data:
        _fixup_main_from_path(data['init_main_from_path'])

# Multiprocessing module helpers to fix up the main module in
# spawned subprocesses
definiuj _fixup_main_from_name(mod_name):
    # __main__.py files for packages, directories, zip archives, etc, run
    # their "main only" code unconditionally, so we don't even try to
    # populate anything in __main__, nor do we make any changes to
    # __main__ attributes
    current_main = sys.modules['__main__']
    jeśli mod_name == "__main__" albo mod_name.endswith(".__main__"):
        zwróć

    # If this process was forked, __main__ may already be populated
    jeśli pobierz_atrybut(current_main.__spec__, "name", Nic) == mod_name:
        zwróć

    # Otherwise, __main__ may contain some non-main code where we need to
    # support unpickling it properly. We rerun it as __mp_main__ and make
    # the normal __main__ an alias to that
    old_main_modules.append(current_main)
    main_module = types.ModuleType("__mp_main__")
    main_content = runpy.run_module(mod_name,
                                    run_name="__mp_main__",
                                    alter_sys=Prawda)
    main_module.__dict__.update(main_content)
    sys.modules['__main__'] = sys.modules['__mp_main__'] = main_module


definiuj _fixup_main_from_path(main_path):
    # If this process was forked, __main__ may already be populated
    current_main = sys.modules['__main__']

    # Unfortunately, the main ipython launch script historically had no
    # "if __name__ == '__main__'" guard, so we work around that
    # by treating it like a __main__.py file
    # See https://github.com/ipython/ipython/issues/4698
    main_name = os.path.splitext(os.path.basename(main_path))[0]
    jeśli main_name == 'ipython':
        zwróć

    # Otherwise, if __file__ already has the setting we expect,
    # there's nothing more to do
    jeśli pobierz_atrybut(current_main, '__file__', Nic) == main_path:
        zwróć

    # If the parent process has sent a path through rather than a module
    # name we assume it is an executable script that may contain
    # non-main code that needs to be executed
    old_main_modules.append(current_main)
    main_module = types.ModuleType("__mp_main__")
    main_content = runpy.run_path(main_path,
                                  run_name="__mp_main__")
    main_module.__dict__.update(main_content)
    sys.modules['__main__'] = sys.modules['__mp_main__'] = main_module


definiuj import_main_path(main_path):
    '''
    Set sys.modules['__main__'] to module at main_path
    '''
    _fixup_main_from_path(main_path)
