"""Basic pip uninstallation support, helper for the Windows uninstaller"""

importuj argparse
importuj ensurepip
importuj sys


definiuj _main(argv=Nic):
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--version",
        action="version",
        version="pip {}".format(ensurepip.version()),
        help="Show the version of pip this will attempt to uninstall.",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="count",
        default=0,
        dest="verbosity",
        help=("Give more output. Option is additive, and can be used up to 3 "
              "times."),
    )

    args = parser.parse_args(argv)

    zwróć ensurepip._uninstall_helper(verbosity=args.verbosity)


jeśli __name__ == "__main__":
    sys.exit(_main())
