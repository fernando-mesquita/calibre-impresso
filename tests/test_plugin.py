# SPDX-License-Identifier: GPL-3.0-or-later
import importlib.util
import io
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]

class PluginTests(unittest.TestCase):
    def test_aliases_delegate_to_epub_reader(self):
        class FakeReader:
            pass

        calls = []
        expected = object()
        def get_metadata(stream, ftype):
            calls.append((stream.tell(), stream.read(), ftype))
            return expected

        modules = {}
        for name in ("calibre", "calibre.customize", "calibre.ebooks",
                     "calibre.ebooks.metadata", "calibre.ebooks.metadata.epub"):
            modules[name] = types.ModuleType(name)
        modules["calibre.customize"].MetadataReaderPlugin = FakeReader
        modules["calibre.ebooks.metadata.epub"].get_metadata = get_metadata
        spec = importlib.util.spec_from_file_location("test_impresso_plugin", ROOT / "plugin/__init__.py")
        module = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, modules):
            spec.loader.exec_module(module)
            plugin = module.ImpressoMetadataReader()
            self.assertEqual(plugin.file_types, {"impresso", "physical", "print", "printed"})
            self.assertEqual(plugin.version, (0, 2, 0))
            for fmt in plugin.file_types:
                stream = io.BytesIO(b"synthetic EPUB bytes")
                stream.seek(5)
                self.assertIs(plugin.get_metadata(stream, fmt), expected)
        self.assertEqual(calls, [(0, b"synthetic EPUB bytes", "epub")] * 4)

    def test_malformed_input_error_not_swallowed(self):
        modules = {name: types.ModuleType(name) for name in
                   ("calibre", "calibre.customize", "calibre.ebooks",
                    "calibre.ebooks.metadata", "calibre.ebooks.metadata.epub")}
        modules["calibre.customize"].MetadataReaderPlugin = object
        def invalid(stream, ftype):
            raise ValueError("invalid package")
        modules["calibre.ebooks.metadata.epub"].get_metadata = invalid
        spec = importlib.util.spec_from_file_location("test_impresso_error", ROOT / "plugin/__init__.py")
        module = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, modules):
            spec.loader.exec_module(module)
            with self.assertRaisesRegex(ValueError, "invalid package"):
                module.ImpressoMetadataReader().get_metadata(io.BytesIO(b"invalid"), "impresso")
