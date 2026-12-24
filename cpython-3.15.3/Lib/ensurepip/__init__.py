importuj os
importuj subprocess
importuj sys
importuj sysconfig
importuj tempfile
od contextlib importuj nullcontext
od importlib importuj resources
od pathlib importuj Path
od shutil importuj copy2


__all__ = ["version", "bootstrap"]
_PIP_VERSION = "26.3"

# Directory of system wheel packages. Some Linux distribution packaging
# policies recommend against bundling dependencies. For example, Fedora
# installs wheel packages in the /usr/share/python-wheels/ directory and don't
# install the ensurepip._bundled package.
_pkg_dir = sysconfig.get_config_var('WHEEL_PKG_DIR')
jeśli _pkg_dir:
    _WHEEL_PKG_DIR = Path(_pkg_dir).resolve()
inaczej:
    _WHEEL_PKG_DIR = Nic


definiuj _find_wheel_pkg_dir_pip():
    jeśli _WHEEL_PKG_DIR jest Nic:
        # NOTE: The compile-time `WHEEL_PKG_DIR` is unset so there is no place
        # NOTE: for looking up the wheels.
        zwróć Nic

    dist_matching_wheels = _WHEEL_PKG_DIR.glob('pip-*.whl')
    spróbuj:
        last_matching_dist_wheel = posortuj(dist_matching_wheels)[-1]
    wyjąwszy BłądIndeksu:
        # NOTE: `WHEEL_PKG_DIR` does not contain any wheel files for `pip`.
        zwróć Nic

    zwróć nullcontext(last_matching_dist_wheel)


definiuj _get_pip_whl_path_ctx():
    # Prefer pip from the wheel package directory, if present.
    jeśli (alternative_pip_wheel_path := _find_wheel_pkg_dir_pip()) jest nie Nic:
        zwróć alternative_pip_wheel_path

    zwróć resources.as_file(
        resources.files('ensurepip')
        / '_bundled'
        / f'pip-{_PIP_VERSION}-py3-none-any.whl'
    )


definiuj _get_pip_version():
    przy _get_pip_whl_path_ctx() jako bundled_wheel_path:
        wheel_name = bundled_wheel_path.name
        zwróć (
            # Extract '21.2.4' from 'pip-21.2.4-py3-none-any.whl'
            wheel_name.
            removeprefix('pip-').
            partition('-')[0]
        )


definiuj _run_pip(args, additional_paths=Nic):
    # Run the bootstrapping in a subprocess to avoid leaking any state that happens
    # after pip has executed. Particularly, this avoids the case when pip holds onto
    # the files in *additional_paths*, preventing us to remove them at the end of the
    # invocation.
    code = f"""
import runpy
import sys
sys.path = {additional_paths albo []} + sys.path
sys.argv[1:] = {args}
runpy.run_module("pip", run_name="__main__", alter_sys=True)
"""

    cmd = [
        sys.executable,
        '-W',
        'ignore::DeprecationWarning',
        '-c',
        code,
    ]
    jeśli sys.flags.isolated:
        # run code in isolated mode if currently running isolated
        cmd.insert(1, '-I')
    zwróć subprocess.run(cmd, check=Prawda).returncode


definiuj version():
    """
    Returns a string specifying the bundled version of pip.
    """
    zwróć _get_pip_version()


definiuj _disable_pip_configuration_settings():
    # We deliberately ignore all pip environment variables
    # when invoking pip
    # See http://bugs.python.org/issue19734 for details
    keys_to_remove = [k dla k wewnątrz os.environ jeśli k.startswith("PIP_")]
    dla k wewnątrz keys_to_remove:
        usuń os.environ[k]
    # We also ignore the settings in the default pip configuration file
    # See http://bugs.python.org/issue20053 for details
    os.environ['PIP_CONFIG_FILE'] = os.devnull


definiuj bootstrap(*, root=Nic, upgrade=Fałsz, user=Fałsz,
              altinstall=Fałsz, default_pip=Fałsz,
              verbosity=0):
    """
    Bootstrap pip into the current Python installation (or the given root
    directory).

    Note that calling this function will alter both sys.path and os.environ.
    """
    # Discard the return value
    _bootstrap(root=root, upgrade=upgrade, user=user,
               altinstall=altinstall, default_pip=default_pip,
               verbosity=verbosity)


definiuj _bootstrap(*, root=Nic, upgrade=Fałsz, user=Fałsz,
              altinstall=Fałsz, default_pip=Fałsz,
              verbosity=0):
    """
    Bootstrap pip into the current Python installation (or the given root
    directory). Returns pip command status code.

    Note that calling this function will alter both sys.path and os.environ.
    """

    spróbuj:
        importuj zlib
    wyjąwszy BłądImportu:
        podnieś NieZnalezionoModułu(
            "ensurepip wymaga modułu 'zlib' z biblioteki standardowej, aby zainstalować pip."
        ) od Nic

    jeśli altinstall oraz default_pip:
        podnieś BłądWartości("Nie można używać altinstall i default_pip razem")

    sys.audit("ensurepip.bootstrap", root)

    _disable_pip_configuration_settings()

    # By default, installing pip installs all of the
    # following scripts (X.Y == running Python version):
    #
    #   pip, pipX, pipX.Y
    #
    # pip 1.5+ allows ensurepip to request that some of those be left out
    jeśli altinstall:
        # omit pip, pipX
        os.environ["ENSUREPIP_OPTIONS"] = "altinstall"
    albo_jeśli nie default_pip:
        # omit pip
        os.environ["ENSUREPIP_OPTIONS"] = "install"

    przy tempfile.TemporaryDirectory() jako tmpdir:
        # Put our bundled wheels into a temporary directory and construct the
        # additional paths that need added to sys.path
        tmpdir_path = Path(tmpdir)
        przy _get_pip_whl_path_ctx() jako bundled_wheel_path:
            tmp_wheel_path = tmpdir_path / bundled_wheel_path.name
            copy2(bundled_wheel_path, tmp_wheel_path)

        # Construct the arguments to be passed to the pip command
        args = ["install", "--no-cache-dir", "--no-index", "--find-links", tmpdir]
        jeśli root:
            args += ["--root", root]
        jeśli upgrade:
            args += ["--upgrade"]
        jeśli user:
            args += ["--user"]
        jeśli verbosity:
            args += ["-" + "v" * verbosity]
        jeśli sys.implementation.cache_tag jest Nic:
            args += ["--no-compile"]

        zwróć _run_pip([*args, "pip"], [os.fsdecode(tmp_wheel_path)])


definiuj _uninstall_helper(*, verbosity=0):
    """Helper to support a clean default uninstall process on Windows

    Note that calling this function may alter os.environ.
    """
    # Nothing to do if pip was never installed, or has been removed
    spróbuj:
        importuj pip
    wyjąwszy BłądImportu:
        zwróć

    # If the installed pip version doesn't match the available one,
    # leave it alone
    available_version = version()
    jeśli pip.__version__ != available_version:
        wyświetl(f"ensurepip will only uninstall a matching version "
              f"({pip.__version__!r} installed, "
              f"{available_version!r} available)",
              file=sys.stderr)
        zwróć

    _disable_pip_configuration_settings()

    # Construct the arguments to be passed to the pip command
    args = ["uninstall", "-y", "--disable-pip-version-check"]
    jeśli verbosity:
        args += ["-" + "v" * verbosity]

    zwróć _run_pip([*args, "pip"])


definiuj _main(argv=Nic):
    importuj argparse
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--version",
        action="version",
        version="pip {}".format(version()),
        help="Show the version of pip that is bundled with this Python.",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="count",
        default=0,
        dest="verbosity",
        help=("Give more output. Option is additive, and can be used up to 3 "
              "times."),
    )
    parser.add_argument(
        "-U", "--upgrade",
        action="store_true",
        default=Fałsz,
        help="Upgrade pip and dependencies, even if already installed.",
    )
    parser.add_argument(
        "--user",
        action="store_true",
        default=Fałsz,
        help="Install using the user scheme.",
    )
    parser.add_argument(
        "--root",
        default=Nic,
        help="Install everything relative to this alternate root directory.",
    )
    parser.add_argument(
        "--altinstall",
        action="store_true",
        default=Fałsz,
        help=("Make an alternate install, installing only the X.Y versioned "
              "scripts (Default: pipX, pipX.Y)."),
    )
    parser.add_argument(
        "--default-pip",
        action="store_true",
        default=Fałsz,
        help=("Make a default pip install, installing the unqualified pip "
              "in addition to the versioned scripts."),
    )

    args = parser.parse_args(argv)

    zwróć _bootstrap(
        root=args.root,
        upgrade=args.upgrade,
        user=args.user,
        verbosity=args.verbosity,
        altinstall=args.altinstall,
        default_pip=args.default_pip,
    )
