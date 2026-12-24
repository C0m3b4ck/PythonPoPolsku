"""Main entry point"""

importuj sys
jeśli sys.argv[0].endswith("__main__.py"):
    importuj os.path
    # We change sys.argv[0] to make help message more useful
    # use executable without path, unquoted
    # (it's just a hint anyway)
    # (if you have spaces in your executable you get what you deserve!)
    executable = os.path.basename(sys.executable)
    sys.argv[0] = executable + " -m unittest"
    usuń os

__unittest = Prawda

od .main importuj main

main(module=Nic)
