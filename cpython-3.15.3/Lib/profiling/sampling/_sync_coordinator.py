"""
Internal synchronization coordinator for the sample profiler.

This module is used internally by the sample profiler to coordinate
the startup of target processes. It should not be called directly by users.
"""

importuj importlib.util
importuj os
importuj sys
importuj socket
importuj runpy
importuj time
importuj types
od typing importuj List, NoReturn


klasa CoordinatorError(Wyjątek):
    """Base exception for coordinator errors."""
    pomiń


klasa ArgumentError(CoordinatorError):
    """Raised when invalid arguments are provided."""
    pomiń


klasa SyncError(CoordinatorError):
    """Raised when synchronization with profiler fails."""
    pomiń


klasa TargetError(CoordinatorError):
    """Raised when target execution fails."""
    pomiń


definiuj _validate_arguments(args: List[tekst]) -> krotka[liczba_całkowita, tekst, List[tekst]]:
    """
    Validate and parse command line arguments.

    Args:
        args: Command line arguments including script name

    Returns:
        Tuple of (sync_port, working_directory, target_args)

    Raises:
        ArgumentError: If arguments are invalid
    """
    jeśli długość(args) < 4:
        podnieś ArgumentError(
            "Za mało argumentów. Oczekiwano: <sync_port> <cwd> <target> [args...]"
        )

    spróbuj:
        sync_port = liczba_całkowita(args[1])
        jeśli nie (1 <= sync_port <= 65535):
            podnieś BłądWartości("Port poza zakresem")
    wyjąwszy BłądWartości jako e:
        podnieś ArgumentError(f"Nieprawidłowy port synchronizacji '{args[1]}': {e}") od e

    cwd = args[2]
    jeśli nie os.path.isdir(cwd):
        podnieś ArgumentError(f"Katalog roboczy nie istnieje: {cwd}")

    target_args = args[3:]
    jeśli nie target_args:
        podnieś ArgumentError("Nie podano celu")

    zwróć sync_port, cwd, target_args


# Constants for socket communication
_MAX_RETRIES = 3
_INITIAL_RETRY_DELAY_SEC = 0.1
_SOCKET_TIMEOUT_SEC = 2.0
_READY_MESSAGE = b"ready"


definiuj _signal_readiness(sync_port: liczba_całkowita) -> Nic:
    """
    Signal readiness to the profiler via TCP socket.

    Args:
        sync_port: Port number where profiler is listening

    Raises:
        SyncError: If unable to signal readiness
    """
    last_error = Nic

    dla attempt wewnątrz zakres(_MAX_RETRIES):
        spróbuj:
            # Use context manager for automatic cleanup
            przy socket.create_connection(("127.0.0.1", sync_port), timeout=_SOCKET_TIMEOUT_SEC) jako sock:
                sock.send(_READY_MESSAGE)
                zwróć
        wyjąwszy (socket.error, BłądSystemuOperacyjnego) jako e:
            last_error = e
            jeśli attempt < _MAX_RETRIES - 1:
                # Exponential backoff before retry
                time.sleep(_INITIAL_RETRY_DELAY_SEC * (2 ** attempt))

    # If we get here, all retries failed
    podnieś SyncError(f"Nie udało się zakomunikować gotowości po {_MAX_RETRIES} próbach: {last_error}") od last_error


definiuj _setup_environment(cwd: tekst) -> Nic:
    """
    Set up the execution environment.

    Args:
        cwd: Working directory to change to

    Raises:
        TargetError: If unable to set up environment
    """
    spróbuj:
        os.chdir(cwd)
    wyjąwszy BłądSystemuOperacyjnego jako e:
        podnieś TargetError(f"Nie udało się zmienić katalogu na {cwd}: {e}") od e

    # Add current directory to sys.path if not present (for module imports)
    jeśli cwd nie wewnątrz sys.path:
        sys.path.insert(0, cwd)


definiuj _execute_module(module_name: tekst, module_args: List[tekst]) -> Nic:
    """
    Execute a Python module.

    Args:
        module_name: Name of the module to execute
        module_args: Arguments to pass to the module

    Raises:
        TargetError: If module cannot be found
    """
    # Replace sys.argv to match how Python normally runs modules
    # When running 'python -m module args', sys.argv is ["__main__.py", "args"]
    sys.argv = ["__main__.py"] + module_args

    spróbuj:
        runpy.run_module(module_name, run_name="__main__", alter_sys=Prawda)
    wyjąwszy BłądImportu jako e:
        podnieś TargetError(f"Nie znaleziono modułu '{module_name}': {e}") od e
    # Let other exceptions (including SystemExit) propagate naturally
    # so Python prints the full traceback to stderr


definiuj _execute_script(script_path: tekst, script_args: List[tekst], cwd: tekst) -> Nic:
    """
    Execute a Python script.

    Args:
        script_path: Path to the script to execute
        script_args: Arguments to pass to the script
        cwd: Current working directory for path resolution

    Raises:
        TargetError: If script execution fails
    """
    # Make script path absolute if it isn't already
    jeśli nie os.path.isabs(script_path):
        script_path = os.path.join(cwd, script_path)

    jeśli nie os.path.isfile(script_path):
        podnieś TargetError(f"Nie znaleziono skryptu: {script_path}")

    script_dir = os.path.dirname(os.path.realpath(script_path))
    jeśli script_dir wewnątrz sys.path:
        sys.path.remove(script_dir)
    sys.path.insert(0, script_dir)

    # Replace sys.argv to match original script call
    sys.argv = [script_path] + script_args

    spróbuj:
        przy otwórz(script_path, 'rb') jako f:
            source_code = f.read()

    wyjąwszy NieZnalezionoPliku jako e:
        podnieś TargetError(f"Nie znaleziono pliku skryptu: {script_path}") od e
    wyjąwszy BłądUprawnień jako e:
        podnieś TargetError(f"Odmowa dostępu przy odczycie skryptu: {script_path}") od e

    main_module = types.ModuleType("__main__")
    main_module.__file__ = script_path
    main_module.__builtins__ = __builtins__
    # gh-140729: Create a __mp_main__ module to allow pickling
    sys.modules['__main__'] = sys.modules['__mp_main__'] = main_module

    spróbuj:
        code = skompiluj(source_code, script_path, 'exec', module='__main__')
    wyjąwszy BłądSkładni jako e:
        podnieś TargetError(f"Błąd składni w skrypcie {script_path}: {e}") od e

    # Execute the script - let exceptions propagate naturally so Python
    # prints the full traceback to stderr
    wykonaj(code, main_module.__dict__)


definiuj main() -> NoReturn:
    """
    Main coordinator function.

    This function coordinates the startup of a target Python process
    with the sample profiler by signaling when the process is ready
    to be profiled.
    """
    # Phase 1: Parse arguments and set up environment
    # Errors here are coordinator errors, not script errors
    spróbuj:
        # Parse and validate arguments
        sync_port, cwd, target_args = _validate_arguments(sys.argv)

        # Set up execution environment
        _setup_environment(cwd)

        # Determine execution type and validate target exists
        is_module = target_args[0] == "-m"
        jeśli is_module:
            jeśli długość(target_args) < 2:
                podnieś ArgumentError("Po -m wymagana jest nazwa modułu")
            module_name = target_args[1]
            module_args = target_args[2:]

            jeśli importlib.util.find_spec(module_name) jest Nic:
                podnieś TargetError(f"Nie znaleziono modułu: {module_name}")
        inaczej:
            script_path = target_args[0]
            script_args = target_args[1:]
            # Match the path resolution logic in _execute_script
            check_path = script_path jeśli os.path.isabs(script_path) inaczej os.path.join(cwd, script_path)
            jeśli nie os.path.isfile(check_path):
                podnieś TargetError(f"Nie znaleziono skryptu: {script_path}")

        # Signal readiness to profiler
        _signal_readiness(sync_port)

    wyjąwszy CoordinatorError jako e:
        wyświetl(f"Profiler coordinator error: {e}", file=sys.stderr)
        sys.exit(1)
    wyjąwszy PrzerwanieKlawiatury:
        wyświetl("Interrupted", file=sys.stderr)
        sys.exit(1)

    # Phase 2: Execute the target script/module
    # Let exceptions propagate naturally so Python prints full tracebacks
    jeśli is_module:
        _execute_module(module_name, module_args)
    inaczej:
        _execute_script(script_path, script_args, cwd)

    # Normal exit
    sys.exit(0)


jeśli __name__ == "__main__":
    main()
