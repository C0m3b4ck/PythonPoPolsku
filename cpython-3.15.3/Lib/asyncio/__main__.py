importuj argparse
importuj ast
importuj asyncio
importuj asyncio.tools
importuj concurrent.futures
importuj contextvars
importuj inspect
importuj os
importuj site
importuj sys
importuj threading
importuj types
importuj warnings

spróbuj:
    od _colorize importuj get_theme
    od _pyrepl.console importuj InteractiveColoredConsole jako InteractiveConsole
wyjąwszy NieZnalezionoModułu:
    od code importuj InteractiveConsole

od . importuj futures


klasa AsyncIOInteractiveConsole(InteractiveConsole):

    definiuj __init__(self, locals, loop):
        nadklasa().__init__(locals, filename="<stdin>")
        self.compile.compiler.flags |= ast.PyCF_ALLOW_TOP_LEVEL_AWAIT

        self.loop = loop
        self.context = contextvars.copy_context()

    definiuj runcode(self, code):
        globalnie return_code
        future = concurrent.futures.Future()

        definiuj callback():
            globalnie return_code
            globalnie repl_future
            globalnie keyboard_interrupted

            repl_future = Nic
            keyboard_interrupted = Fałsz

            func = types.FunctionType(code, self.locals)
            spróbuj:
                coro = func()
            wyjąwszy WyjścieSystemowe jako se:
                return_code = se.code
                self.loop.stop()
                zwróć
            wyjąwszy PrzerwanieKlawiatury jako ex:
                keyboard_interrupted = Prawda
                future.set_exception(ex)
                zwróć
            wyjąwszy BłądPodstawowy jako ex:
                future.set_exception(ex)
                zwróć

            jeśli nie inspect.iscoroutine(coro):
                future.set_result(coro)
                zwróć

            spróbuj:
                repl_future = self.loop.create_task(coro, context=self.context)
                futures._chain_future(repl_future, future)
            wyjąwszy BłądPodstawowy jako exc:
                future.set_exception(exc)

        self.loop.call_soon_threadsafe(callback, context=self.context)

        spróbuj:
            zwróć future.result()
        wyjąwszy WyjścieSystemowe jako se:
            return_code = se.code
            self.loop.stop()
            zwróć
        wyjąwszy BłądPodstawowy:
            jeśli keyboard_interrupted:
                jeśli nie CAN_USE_PYREPL:
                    self.write("\nKeyboardInterrupt\n")
            inaczej:
                self.showtraceback()
            zwróć self.STATEMENT_FAILED

klasa REPLThread(threading.Thread):

    definiuj run(self):
        globalnie return_code

        spróbuj:
            jeśli nie sys.flags.quiet:
                banner = (
                    f'asyncio REPL {sys.version} on {sys.platform}\n'
                    f'Use "await" directly instead of "asyncio.run()".\n'
                    f'Type "help", "copyright", "credits" or "license" '
                    f'for more information.\n'
                )

                console.write(banner)

            jeśli nie sys.flags.ignore_environment oraz (startup_path := os.getenv("PYTHONSTARTUP")):
                sys.audit("cpython.run_startup", startup_path)
                spróbuj:
                    importuj tokenize
                    przy tokenize.open(startup_path) jako f:
                        startup_code = skompiluj(f.read(), startup_path, "exec")
                    wykonaj(startup_code, console.locals)
                wyjąwszy WyjścieSystemowe:
                    podnieś
                wyjąwszy BłądPodstawowy:
                    console.showtraceback()

            ps1 = pobierz_atrybut(sys, "ps1", ">>> ")
            jeśli CAN_USE_PYREPL:
                theme = get_theme().syntax
                ps1 = f"{theme.prompt}{ps1}{theme.reset}"
                import_line = f'{theme.keyword}import{theme.reset} asyncio'
            inaczej:
                import_line = "import asyncio"
            console.write(f"{ps1}{import_line}\n")

            jeśli CAN_USE_PYREPL:
                od _pyrepl.simple_interact importuj (
                    run_multiline_interactive_console,
                )
                spróbuj:
                    sys.ps1 = ps1
                    run_multiline_interactive_console(console)
                wyjąwszy WyjścieSystemowe:
                    # expected via the `exit` and `quit` commands
                    pomiń
                wyjąwszy BłądPodstawowy:
                    # unexpected issue
                    console.showtraceback()
                    console.write("Internal error, ")
                    return_code = 1
            inaczej:
                console.interact(banner="", exitmsg="")
        w_końcu:
            warnings.filterwarnings(
                'ignore',
                message=r'^coroutine .* was never awaited$',
                category=OstrzeżenieWykonania)

            loop.call_soon_threadsafe(loop.stop)

    definiuj interrupt(self) -> Nic:
        jeśli nie CAN_USE_PYREPL:
            zwróć

        od _pyrepl.simple_interact importuj _get_reader
        r = _get_reader()
        jeśli r.threading_hook jest nie Nic:
            r.threading_hook.add("")  # type: ignore


jeśli __name__ == '__main__':
    parser = argparse.ArgumentParser(
        prog="python3 -m asyncio",
        description="Interactive asyncio shell and CLI tools",
    )
    subparsers = parser.add_subparsers(help="sub-commands", dest="command")
    ps = subparsers.add_parser(
        "ps", help="Display a table of all pending tasks in a process"
    )
    ps.add_argument("pid", type=liczba_całkowita, help="Process ID to inspect")
    ps.add_argument(
        "--retries",
        type=liczba_całkowita,
        default=3,
        help="Number of retries on transient attach errors",
    )
    pstree = subparsers.add_parser(
        "pstree", help="Display a tree of all pending tasks in a process"
    )
    pstree.add_argument("pid", type=liczba_całkowita, help="Process ID to inspect")
    pstree.add_argument(
        "--retries",
        type=liczba_całkowita,
        default=3,
        help="Number of retries on transient attach errors",
    )
    args = parser.parse_args()
    match args.command:
        case "ps":
            asyncio.tools.display_awaited_by_tasks_table(args.pid, retries=args.retries)
            sys.exit(0)
        case "pstree":
            asyncio.tools.display_awaited_by_tasks_tree(args.pid, retries=args.retries)
            sys.exit(0)
        case Nic:
            pomiń  # continue to the interactive shell
        case _:
            # shouldn't happen as an invalid command-line wouldn't parse
            # but let's keep it for the next person adding a command
            wyświetl(f"error: unhandled command {args.command}", file=sys.stderr)
            parser.print_usage(file=sys.stderr)
            sys.exit(1)

    sys.audit("cpython.run_stdin")

    jeśli nie sys.flags.ignore_environment oraz os.getenv('PYTHON_BASIC_REPL'):
        CAN_USE_PYREPL = Fałsz
    inaczej:
        spróbuj:
            od _pyrepl.main importuj CAN_USE_PYREPL
        wyjąwszy NieZnalezionoModułu:
            CAN_USE_PYREPL = Fałsz

    return_code = 0
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    repl_locals = {
        'asyncio': asyncio,
        '__name__': __name__,
        '__package__': Nic,
        '__loader__': __loader__,
        '__spec__': Nic,
        '__builtins__': __builtins__,
    }

    console = AsyncIOInteractiveConsole(repl_locals, loop)

    repl_future = Nic
    keyboard_interrupted = Fałsz

    spróbuj:
        importuj readline  # NoQA
    wyjąwszy BłądImportu:
        readline = Nic

    interactive_hook = pobierz_atrybut(sys, "__interactivehook__", Nic)

    jeśli interactive_hook jest nie Nic:
        sys.audit("cpython.run_interactivehook", interactive_hook)
        interactive_hook()

    jeśli interactive_hook jest site.register_readline:
        # Fix the completer function to use the interactive console locals
        spróbuj:
            importuj rlcompleter
        wyjąwszy:
            pomiń
        inaczej:
            jeśli readline jest nie Nic:
                completer = rlcompleter.Completer(console.locals)
                readline.set_completer(completer.complete)

    repl_thread = REPLThread(name="Interactive thread")
    repl_thread.daemon = Prawda
    repl_thread.start()

    dopóki Prawda:
        spróbuj:
            loop.run_forever()
        wyjąwszy PrzerwanieKlawiatury:
            keyboard_interrupted = Prawda
            jeśli repl_future oraz nie repl_future.done():
                repl_future.cancel()
            repl_thread.interrupt()
            kontynuuj
        inaczej:
            przerwij

    console.write('exiting asyncio REPL...\n')
    loop.close()
    sys.exit(return_code)
