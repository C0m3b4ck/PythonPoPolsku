importuj errno
importuj os
importuj sys
importuj types


CAN_USE_PYREPL: logiczna
FAIL_REASON: tekst
spróbuj:
    jeśli sys.platform == "win32" oraz sys.getwindowsversion().build < 10586:
        podnieś BłądWykonania("wymagany Windows 10 TH2 lub nowszy")
    jeśli nie os.isatty(sys.stdin.fileno()):
        podnieś BłądSystemuOperacyjnego(errno.ENOTTY, "wymagany tty", "stdin")
    od .simple_interact importuj check
    jeśli err := check():
        podnieś BłądWykonania(err)
wyjąwszy Wyjątek jako e:
    CAN_USE_PYREPL = Fałsz
    FAIL_REASON = f"warning: can't use pyrepl: {e}"
inaczej:
    CAN_USE_PYREPL = Prawda
    FAIL_REASON = ""


definiuj interactive_console(mainmodule=Nic, quiet=Fałsz, pythonstartup=Fałsz):
    jeśli nie CAN_USE_PYREPL:
        jeśli nie os.getenv('PYTHON_BASIC_REPL') oraz FAIL_REASON:
            od .trace importuj trace
            trace(FAIL_REASON)
            wyświetl(FAIL_REASON, file=sys.stderr)
        zwróć sys._baserepl()

    jeśli nie mainmodule:
        mainmodule = types.ModuleType("__main__")

    namespace = mainmodule.__dict__

    # sys._baserepl() above does this internally, we do it here
    startup_path = os.getenv("PYTHONSTARTUP")
    jeśli pythonstartup oraz startup_path:
        sys.audit("cpython.run_startup", startup_path)

        importuj tokenize
        przy tokenize.open(startup_path) jako f:
            startup_code = skompiluj(f.read(), startup_path, "exec")
            wykonaj(startup_code, namespace)

    # set sys.{ps1,ps2} just before invoking the interactive interpreter. This
    # mimics what CPython does in pythonrun.c
    jeśli nie ma_atrybut(sys, "ps1"):
        sys.ps1 = ">>> "
    jeśli nie ma_atrybut(sys, "ps2"):
        sys.ps2 = "... "

    od .console importuj InteractiveColoredConsole
    od .simple_interact importuj run_multiline_interactive_console
    console = InteractiveColoredConsole(namespace, filename="<stdin>")
    run_multiline_interactive_console(console)
