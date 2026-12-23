# SPDX-License-Identifier: GPL-3.0-or-later
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]


class BuildTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "plugin").mkdir()
        (self.root / "scripts").mkdir()
        self.src = self.root / "plugin" / "__init__.py"
        self.source = (ROOT / "plugin" / "__init__.py").read_bytes()
        self.src.write_bytes(self.source)
        self.script = self.root / "scripts" / "build-release.py"
        shutil.copyfile(ROOT / "scripts" / "build-release.py", self.script)
        self.output = self.root / "dist" / "ImpressoMetadataReader.zip"

    def build(self, *, check=True):
        # Exercise the original encoding failure on POSIX even if the host
        # normally uses UTF-8. The source must be parsed and packaged as bytes.
        env = {**os.environ, "LC_ALL": "C", "PYTHONUTF8": "0",
               "PYTHONCOERCECLOCALE": "0"}
        return subprocess.run(
            [sys.executable, str(self.script)], cwd=self.root, env=env,
            capture_output=True, timeout=30, check=check,
        )

    def assert_valid_zip(self, expected):
        with zipfile.ZipFile(self.output) as archive:
            self.assertEqual(archive.namelist(), ["__init__.py"])
            self.assertIsNone(archive.testzip())
            self.assertEqual(archive.read("__init__.py"), expected)

    def test_zip_structure_integrity_and_reproducibility(self):
        self.build()
        self.assert_valid_zip(self.source)
        first = self.output.read_bytes()
        self.build()
        self.assertEqual(self.output.read_bytes(), first)

    def test_utf8_source_under_non_utf8_locale(self):
        source = self.source + "\n# edição física\n".encode("utf-8")
        self.src.write_bytes(source)
        self.build()
        self.assert_valid_zip(source)

    def test_invalid_source_is_not_packaged(self):
        self.src.write_bytes(b"def broken(:\n")
        result = self.build(check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b"SyntaxError", result.stderr)
        self.assertFalse(self.output.exists())
