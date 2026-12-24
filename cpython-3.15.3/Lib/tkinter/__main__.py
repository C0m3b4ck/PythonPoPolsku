"""Main entry point"""

importuj sys
jeśli sys.argv[0].endswith("__main__.py"):
    sys.argv[0] = "python -m tkinter"
od . importuj _test jako main
main()
