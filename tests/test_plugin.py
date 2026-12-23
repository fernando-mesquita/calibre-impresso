# SPDX-License-Identifier: GPL-3.0-or-later
import importlib.util
import io
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
FORMATS = {"impresso", "physical", "print", "printed"}


def mock_calibre(reader):
    modules = {name: types.ModuleType(name) for name in
               ("calibre", "calibre.customize", "calibre.ebooks",
                "calibre.ebooks.metadata", "calibre.ebooks.metadata.epub")}
    modules["calibre.customize"].MetadataReaderPlugin = object
    modules["calibre.ebooks.metadata.epub"].get_metadata = reader
    return patch.dict(sys.modules, modules)


def load_plugin():
    spec = importlib.util.spec_from_file_location("test_impresso_plugin", ROOT / "plugin/__init__.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.ImpressoMetadataReader()


class PluginTests(unittest.TestCase):
    def assert_delegation(self, reader, calls, expected):
        with mock_calibre(reader):
            plugin = load_plugin()
            self.assertEqual(plugin.file_types, FORMATS)
            for fmt in sorted(FORMATS):
                with self.subTest(format=fmt):
                    stream = io.BytesIO(b"synthetic EPUB bytes")
                    stream.seek(5)
                    self.assertIs(plugin.get_metadata(stream, fmt), expected)
        # The native reader, not the plugin, rewinds the stream and defaults
        # to extracting the cover and parsing EPUB metadata.
        self.assertEqual(calls, [(5, b"synthetic EPUB bytes", True, "epub")] * 4)

    def test_calibre_7_reader(self):
        calls = []
        expected = object()

        # Calibre 7.x has no ftype keyword.
        def get_metadata(stream, extract_cover=True):
            position = stream.tell()
            stream.seek(0)
            calls.append((position, stream.read(), extract_cover, "epub"))
            return expected

        self.assert_delegation(get_metadata, calls, expected)

    def test_calibre_8_and_later_reader(self):
        calls = []
        expected = object()

        def get_metadata(stream, extract_cover=True, ftype="epub"):
            position = stream.tell()
            stream.seek(0)
            calls.append((position, stream.read(), extract_cover, ftype))
            return expected

        self.assert_delegation(get_metadata, calls, expected)

    def test_version(self):
        with mock_calibre(lambda stream: None):
            self.assertEqual(load_plugin().version, (0, 3, 0))

    def test_malformed_input_error_not_swallowed(self):
        def invalid_legacy(stream, extract_cover=True):
            raise ValueError("invalid package")

        def invalid_current(stream, extract_cover=True, ftype="epub"):
            raise ValueError("invalid package")

        for reader in (invalid_legacy, invalid_current):
            with self.subTest(reader=reader.__name__), mock_calibre(reader):
                with self.assertRaisesRegex(ValueError, "invalid package"):
                    load_plugin().get_metadata(io.BytesIO(b"invalid"), "impresso")
