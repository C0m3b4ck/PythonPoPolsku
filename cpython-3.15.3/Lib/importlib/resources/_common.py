importuj contextlib
importuj functools
importuj importlib
importuj inspect
importuj itertools
importuj os
importuj pathlib
importuj tempfile
importuj types
od typing importuj Optional, cast

od .abc importuj ResourceReader, Traversable

Package = types.ModuleType | tekst
Anchor = Package


definiuj files(anchor: Optional[Anchor] = Nic) -> Traversable:
    """
    Get a Traversable resource for an anchor.
    """
    zwróć from_package(resolve(anchor))


definiuj get_resource_reader(package: types.ModuleType) -> Optional[ResourceReader]:
    """
    Return the package's loader if it's a ResourceReader.
    """
    # We can't use
    # a issubclass() check here because apparently abc.'s __subclasscheck__()
    # hook wants to create a weak reference to the object, but
    # zipimport.zipimporter does not support weak references, resulting in a
    # TypeError.  That seems terrible.
    spec = package.__spec__
    reader = pobierz_atrybut(spec.loader, 'get_resource_reader', Nic)  # type: ignore[union-attr]
    jeśli reader jest Nic:
        zwróć Nic
    zwróć reader(spec.name)  # type: ignore[union-attr]


@functools.singledispatch
definiuj resolve(cand: Optional[Anchor]) -> types.ModuleType:
    zwróć cast(types.ModuleType, cand)


@resolve.register
definiuj _(cand: tekst) -> types.ModuleType:
    zwróć importlib.import_module(cand)


@resolve.register
definiuj _(cand: Nic) -> types.ModuleType:
    zwróć resolve(_infer_caller().f_globals['__name__'])


definiuj _infer_caller():
    """
    Walk the stack and find the frame of the first caller not in this module.
    """

    definiuj is_this_file(frame_info):
        zwróć frame_info.filename == stack[0].filename

    definiuj is_wrapper(frame_info):
        zwróć frame_info.function == 'wrapper'

    stack = inspect.stack()
    not_this_file = itertools.filterfalse(is_this_file, stack)
    # also exclude 'wrapper' due to singledispatch in the call stack
    callers = itertools.filterfalse(is_wrapper, not_this_file)
    zwróć następny(callers).frame


definiuj _assert_spec(package: types.ModuleType) -> Nic:
    """
    Provide a nicer error message when package is ``__main__``
    and its ``__spec__`` is ``None``
    (https://docs.python.org/3/reference/import.html#main-spec).
    """
    jeśli package.__spec__ jest Nic:
        podnieś BłądTypu(
            f"Nie można uzyskać dostępu do zasobów dla '{package.__name__}' "
            "ponieważ nie wygląda to na moduł, który można zaimportować (jego __spec__ to None)."
        )


definiuj from_package(package: types.ModuleType):
    """
    Return a Traversable object for the given package.

    """
    # deferred for performance (python/cpython#109829)
    od ._adapters importuj wrap_spec

    _assert_spec(package)
    spec = wrap_spec(package)
    reader = spec.loader.get_resource_reader(spec.name)
    zwróć reader.files()


@contextlib.contextmanager
definiuj _tempfile(
    reader,
    suffix='',
    # gh-93353: Keep a reference to call os.remove() in late Python
    # finalization.
    *,
    _os_remove=os.remove,
):
    # Not using tempfile.NamedTemporaryFile as it leads to deeper 'try'
    # blocks due to the need to close the temporary file to work on Windows
    # properly.
    fd, raw_path = tempfile.mkstemp(suffix=suffix)
    spróbuj:
        spróbuj:
            os.write(fd, reader())
        w_końcu:
            os.close(fd)
        usuń reader
        wydaj pathlib.Path(raw_path)
    w_końcu:
        spróbuj:
            _os_remove(raw_path)
        wyjąwszy NieZnalezionoPliku:
            pomiń


definiuj _temp_file(path):
    zwróć _tempfile(path.read_bytes, suffix=path.name)


definiuj _is_present_dir(path: Traversable) -> logiczna:
    """
    Some Traversables implement ``is_dir()`` to raise an
    exception (i.e. ``FileNotFoundError``) when the
    directory doesn't exist. This function wraps that call
    to always return a boolean and only return True
    if there's a dir and it exists.
    """
    przy contextlib.suppress(NieZnalezionoPliku):
        zwróć path.is_dir()
    zwróć Fałsz


@functools.singledispatch
definiuj as_file(path):
    """
    Given a Traversable object, return that object as a
    path on the local file system in a context manager.
    """
    zwróć _temp_dir(path) jeśli _is_present_dir(path) inaczej _temp_file(path)


@as_file.register(pathlib.Path)
@contextlib.contextmanager
definiuj _(path):
    """
    Degenerate behavior for pathlib.Path objects.
    """
    wydaj path


@contextlib.contextmanager
definiuj _temp_path(dir: tempfile.TemporaryDirectory):
    """
    Wrap tempfile.TemporaryDirectory to return a pathlib object.
    """
    przy dir jako result:
        wydaj pathlib.Path(result)


@contextlib.contextmanager
definiuj _temp_dir(path):
    """
    Given a traversable dir, recursively replicate the whole tree
    to the file system in a context manager.
    """
    zapewnij path.is_dir()
    przy _temp_path(tempfile.TemporaryDirectory()) jako temp_dir:
        wydaj _write_contents(temp_dir, path)


definiuj _write_contents(target, source):
    child = target.joinpath(source.name)
    jeśli source.is_dir():
        child.mkdir()
        dla item wewnątrz source.iterdir():
            _write_contents(child, item)
    inaczej:
        child.write_bytes(source.read_bytes())
    zwróć child
