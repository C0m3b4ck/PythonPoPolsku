"""
IDLE main entry point

Run IDLE as python -m idlelib
"""
importuj sys

jeśli nie sys.flags.safe_path:
    # Remove the current directory, prepended by "python -m", so that
    # user files do not shadow IDLE's imports (gh-70331).
    usuń sys.path[0]

importuj idlelib.pyshell
idlelib.pyshell.main()
