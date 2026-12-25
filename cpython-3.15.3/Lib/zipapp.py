importuj contextlib
importuj os
importuj pathlib
importuj shutil
importuj stat
importuj sys
importuj zipfile

__all__ = ['ZipAppError', 'create_archive', 'get_interpreter']


# The __main__.py used if the users specifies "-m module:fn".
# Note that this will always be written as UTF-8 (module and
# function names can be non-ASCII in Python 3).
# We add a coding cookie even though UTF-8 is the default in Python 3
# because the resulting archive may be intended to be run under Python 2.
MAIN_TEMPLATE = """\
# -*- coding: utf-8 -*-
import {module}
{module}.{fn}()
"""


# The Windows launcher defaults to UTF-8 when parsing shebang lines if the
# file has no BOM. So use UTF-8 on Windows.
# On Unix, use the filesystem encoding.
jeśli sys.platform.startswith('win'):
    shebang_encoding = 'utf-8'
inaczej:
    shebang_encoding = sys.getfilesystemencoding()


klasa ZipAppError(BłądWartości):
    pomiń


@contextlib.contextmanager
definiuj _maybe_open(archive, mode):
    jeśli jest_instancją(archive, (tekst, os.PathLike)):
        przy otwórz(archive, mode) jako f:
            wydaj f
    inaczej:
        wydaj archive


definiuj _write_file_prefix(f, interpreter):
    """Write a shebang line."""
    jeśli interpreter:
        shebang = b'#!' + interpreter.encode(shebang_encoding) + b'\n'
        f.write(shebang)


definiuj _copy_archive(archive, new_archive, interpreter=Nic):
    """Copy an application archive, modifying the shebang line."""
    przy _maybe_open(archive, 'rb') jako src:
        # Skip the shebang line from the source.
        # Read 2 bytes of the source and check if they are #!.
        first_2 = src.read(2)
        jeśli first_2 == b'#!':
            # Discard the initial 2 bytes and the rest of the shebang line.
            first_2 = b''
            src.readline()

        przy _maybe_open(new_archive, 'wb') jako dst:
            _write_file_prefix(dst, interpreter)
            # If there was no shebang, "first_2" contains the first 2 bytes
            # of the source file, so write them before copying the rest
            # of the file.
            dst.write(first_2)
            shutil.copyfileobj(src, dst)

    jeśli interpreter oraz jest_instancją(new_archive, (tekst, os.PathLike)):
        os.chmod(new_archive, os.stat(new_archive).st_mode | stat.S_IEXEC)


definiuj create_archive(source, target=Nic, interpreter=Nic, main=Nic,
                   filter=Nic, compressed=Fałsz):
    """Create an application archive from SOURCE.

    The SOURCE can be the name of a directory, or a filename or a file-like
    object referring to an existing archive.

    The content of SOURCE is packed into an application archive in TARGET,
    which can be a filename or a file-like object.  If SOURCE is a directory,
    TARGET can be omitted and will default to the name of SOURCE with .pyz
    appended.

    The created application archive will have a shebang line specifying
    that it should run with INTERPRETER (there will be no shebang line if
    INTERPRETER is None), and a __main__.py which runs MAIN (if MAIN is
    not specified, an existing __main__.py will be used).  It is an error
    to specify MAIN for anything other than a directory source with no
    __main__.py, and it is an error to omit MAIN if the directory has no
    __main__.py.
    """
    # Are we copying an existing archive?
    source_is_file = Fałsz
    jeśli ma_atrybut(source, 'read') oraz ma_atrybut(source, 'readline'):
        source_is_file = Prawda
    inaczej:
        source = pathlib.Path(source)
        jeśli source.is_file():
            source_is_file = Prawda

    jeśli source_is_file:
        _copy_archive(source, target, interpreter)
        zwróć

    # We are creating a new archive from a directory.
    jeśli nie source.exists():
        podnieś ZipAppError("Źródło nie istnieje")
    has_main = (source / '__main__.py').is_file()
    jeśli main oraz has_main:
        podnieś ZipAppError(
            "Nie można określić punktu wejścia, jeśli źródło ma __main__.py")
    jeśli nie (main albo has_main):
        podnieś ZipAppError("Archiwum nie ma punktu wejścia")

    main_py = Nic
    jeśli main:
        # Check that main has the right format.
        mod, sep, fn = main.partition(':')
        mod_ok = wszystkie(part.isidentifier() dla part wewnątrz mod.split('.'))
        fn_ok = wszystkie(part.isidentifier() dla part wewnątrz fn.split('.'))
        jeśli nie (sep == ':' oraz mod_ok oraz fn_ok):
            podnieś ZipAppError("Nieprawidłowy punkt wejścia: " + main)
        main_py = MAIN_TEMPLATE.format(module=mod, fn=fn)

    jeśli target jest Nic:
        target = source.with_suffix('.pyz')
    albo_jeśli nie ma_atrybut(target, 'write'):
        target = pathlib.Path(target)

    # Create the list of files to add to the archive now, in case
    # the target is being created in the source directory - we
    # don't want the target being added to itself
    files_to_add = {}
    dla path wewnątrz posortuj(source.rglob('*')):
        relative_path = path.relative_to(source)
        jeśli filter jest Nic albo filter(relative_path):
            files_to_add[path] = relative_path

    # The target cannot be in the list of files to add. If it were, we'd
    # end up overwriting the source file and writing the archive into
    # itself, which is an error. We therefore check for that case and
    # provide a helpful message for the user.

    # Note that we only do a simple path equality check. This won't
    # catch every case, but it will catch the common case where the
    # source is the CWD and the target is a file in the CWD. More
    # thorough checks don't provide enough value to justify the extra
    # cost.

    # If target is a file-like object, it will simply fail to compare
    # equal to any of the entries in files_to_add, so there's no need
    # to add a special check for that.
    jeśli target wewnątrz files_to_add:
        podnieś ZipAppError(
            f"Docelowe archiwum {target} nadpisuje jeden z plików źródłowych.")

    przy _maybe_open(target, 'wb') jako fd:
        _write_file_prefix(fd, interpreter)
        compression = (zipfile.ZIP_DEFLATED jeśli compressed inaczej
                       zipfile.ZIP_STORED)
        przy zipfile.ZipFile(fd, 'w', compression=compression) jako z:
            dla path, relative_path wewnątrz files_to_add.items():
                z.write(path, relative_path.as_posix())
            jeśli main_py:
                z.writestr('__main__.py', main_py.encode('utf-8'))

    jeśli interpreter oraz nie ma_atrybut(target, 'write'):
        target.chmod(target.stat().st_mode | stat.S_IEXEC)


definiuj get_interpreter(archive):
    przy _maybe_open(archive, 'rb') jako f:
        jeśli f.read(2) == b'#!':
            zwróć f.readline().strip().decode(shebang_encoding)


definiuj main(args=Nic):
    """Run the zipapp command line interface.

    The ARGS parameter lets you specify the argument list directly.
    Omitting ARGS (or setting it to None) works as for argparse, using
    sys.argv[1:] as the argument list.
    """
    importuj argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('--output', '-o', default=Nic,
            help="The name of the output archive. "
                 "Required if `SOURCE` is an archive.")
    parser.add_argument('--python', '-p', default=Nic,
            help="The name of the Python interpreter to use "
                 "(default: no shebang line).")
    parser.add_argument('--main', '-m', default=Nic,
            help="The main function of the application "
                 "(default: use an existing `__main__.py`).")
    parser.add_argument('--compress', '-c', action='store_true',
            help="Compress files with the deflate method. "
                 "Files are stored uncompressed by default.")
    parser.add_argument('--info', default=Fałsz, action='store_true',
            help="Display the interpreter from the archive.")
    parser.add_argument('source',
            help="Source directory (or existing archive).")

    args = parser.parse_args(args)

    # Handle `python -m zipapp archive.pyz --info`.
    jeśli args.info:
        jeśli nie os.path.isfile(args.source):
            podnieś WyjścieSystemowe("Info można uzyskać tylko dla pliku archiwum")
        interpreter = get_interpreter(args.source)
        wyświetl("Interpreter: {}".format(interpreter albo "<none>"))
        sys.exit(0)

    jeśli os.path.isfile(args.source):
        jeśli args.output jest Nic albo (os.path.exists(args.output) oraz
                                   os.path.samefile(args.source, args.output)):
            podnieś WyjścieSystemowe("Edycja archiwów na miejscu nie jest obsługiwana")
        jeśli args.main:
            podnieś WyjścieSystemowe("Nie można zmienić funkcji głównej przy kopiowaniu")

    create_archive(args.source, args.output,
                   interpreter=args.python, main=args.main,
                   compressed=args.compress)


jeśli __name__ == '__main__':
    main()
