# SPDX-License-Identifier: GPL-3.0-or-later
import importlib.util
import io
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import create_autospec, patch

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


def native_reader(stream, extract_cover=True, ftype="epub"):
    """Signature of the current Calibre reader; no simulated parsing."""


class PluginTests(unittest.TestCase):
    def test_version(self):
        with mock_calibre(create_autospec(native_reader)):
            self.assertEqual(load_plugin().version, (0, 3, 1))

    def test_registered_formats(self):
        with mock_calibre(create_autospec(native_reader)):
            self.assertEqual(load_plugin().file_types, FORMATS)

    def test_delegates_unchanged_stream(self):
        for fmt in sorted(FORMATS):
            with self.subTest(format=fmt):
                expected = object()
                reader = create_autospec(native_reader, return_value=expected)
                with mock_calibre(reader):
                    plugin = load_plugin()
                    stream = io.BytesIO(b"synthetic EPUB bytes")
                    stream.seek(5)
                    self.assertIs(plugin.get_metadata(stream, type=fmt), expected)
                    reader.assert_called_once_with(stream)
                    self.assertIs(reader.call_args.args[0], stream)
                    # The plugin must not pre-read or rewind the original stream.
                    self.assertEqual(stream.tell(), 5)
                    self.assertEqual(stream.getvalue(), b"synthetic EPUB bytes")

    def test_malformed_input_error_not_swallowed(self):
        for fmt in sorted(FORMATS):
            with self.subTest(format=fmt):
                error = ValueError("invalid package")
                reader = create_autospec(native_reader, side_effect=error)
                with mock_calibre(reader):
                    stream = io.BytesIO(b"invalid")
                    with self.assertRaises(ValueError) as raised:
                        load_plugin().get_metadata(stream, fmt)
                    self.assertIs(raised.exception, error)
                    reader.assert_called_once_with(stream)
