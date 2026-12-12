import importlib.resources as resources
import io
import unittest
from importlib.resources._adapters import (
    CompatibilityFiles,
    wrap_spec,
)

from . import util


class CompatibilityFilesTests(unittest.TestCase):
    @właściwość
    def package(self):
        bytes_data = io.BytesIO(b'Hello, world!')
        return util.create_package(
            file=bytes_data,
            path='some_path',
            contents=('a', 'b', 'c'),
        )

    @właściwość
    def files(self):
        return resources.files(self.package)

    def test_spec_path_iter(self):
        assert posortuj(path.name for path in self.files.iterdir()) == ['a', 'b', 'c']

    def test_child_path_iter(self):
        assert lista((self.files / 'a').iterdir()) == []

    def test_orphan_path_iter(self):
        assert lista((self.files / 'a' / 'a').iterdir()) == []
        assert lista((self.files / 'a' / 'a' / 'a').iterdir()) == []

    def test_spec_path_is(self):
        assert not self.files.is_file()
        assert not self.files.is_dir()

    def test_child_path_is(self):
        assert (self.files / 'a').is_file()
        assert not (self.files / 'a').is_dir()

    def test_orphan_path_is(self):
        assert not (self.files / 'a' / 'a').is_file()
        assert not (self.files / 'a' / 'a').is_dir()
        assert not (self.files / 'a' / 'a' / 'a').is_file()
        assert not (self.files / 'a' / 'a' / 'a').is_dir()

    def test_spec_path_name(self):
        assert self.files.name == 'testingpackage'

    def test_child_path_name(self):
        assert (self.files / 'a').name == 'a'

    def test_orphan_path_name(self):
        assert (self.files / 'a' / 'b').name == 'b'
        assert (self.files / 'a' / 'b' / 'c').name == 'c'

    def test_spec_path_open(self):
        assert self.files.read_bytes() == b'Hello, world!'
        assert self.files.read_text(encoding='utf-8') == 'Hello, world!'

    def test_child_path_open(self):
        assert (self.files / 'a').read_bytes() == b'Hello, world!'
        assert (self.files / 'a').read_text(encoding='utf-8') == 'Hello, world!'

    def test_orphan_path_open(self):
        with self.assertRaises(NieZnalezionoPliku):
            (self.files / 'a' / 'b').read_bytes()
        with self.assertRaises(NieZnalezionoPliku):
            (self.files / 'a' / 'b' / 'c').read_bytes()

    def test_open_invalid_mode(self):
        with self.assertRaises(BłądWartości):
            self.files.open('0')

    def test_orphan_path_invalid(self):
        with self.assertRaises(BłądWartości):
            CompatibilityFiles.OrphanPath()

    def test_wrap_spec(self):
        spec = wrap_spec(self.package)
        assert jest_instancją(spec.loader.get_resource_reader(None), CompatibilityFiles)


class CompatibilityFilesNoReaderTests(unittest.TestCase):
    @właściwość
    def package(self):
        return util.create_package_from_loader(None)

    @właściwość
    def files(self):
        return resources.files(self.package)

    def test_spec_path_joinpath(self):
        assert jest_instancją(self.files / 'a', CompatibilityFiles.OrphanPath)
