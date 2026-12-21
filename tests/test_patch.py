# SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic fixtures reproduce the observed anchors, not upstream source files."""
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / "scripts/cwng-patch.sh").read_text()
ENGINE = SCRIPT.split("<<'PY'\n", 1)[1].split("\nPY\n", 1)[0]
WATCHER = """#!/usr/bin/env bash
SUPPORTED_EXT_REGEX='(epub|mobi|pdf|kfx|kfx-zip)$'
is_supported_ingest_file() {
    [[ "${1,,}" =~ $SUPPORTED_EXT_REGEX ]]
}
event() {
    [[ "${1,,}" =~ $SUPPORTED_EXT_REGEX ]]
}
"""
ANCHOR = "        elif nbp.is_target_format: # File can just be imported\n"
PROCESSOR = """def process(nbp, filepath):
    if True:
        if nbp.input_format == "acsm":
            nbp.ingest_acsm()
""" + ANCHOR + """            nbp.add_book_to_library(filepath)
        else:
            nbp.convert()
"""
LEGACY = (
    '        elif nbp.input_format == "impresso":\n'
    '            print("[ingest-processor]: Importing IMPRESSO without conversion...", flush=True)\n'
    '            nbp.add_book_to_library(filepath)\n'
)
SUFFIX = ".calibre-impresso-0.2.0.bak"

class PatchTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.watcher = self.root / "services/cwa-ingest-service.sh"
        self.watcher.parent.mkdir()
        self.processor = self.root / "ingest_processor.py"
        self.watcher.write_text(WATCHER)
        self.watcher.chmod(0o755)
        self.processor.write_text(PROCESSOR)

    def run_engine(self, action, success=True):
        result = subprocess.run([sys.executable, "-", action, str(self.root)],
                                input=ENGINE, text=True, capture_output=True)
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout)
        return result

    def backups(self):
        return list(self.root.rglob("*" + SUFFIX))

    def test_check_is_read_only(self):
        result = self.run_engine("check")
        self.assertIn("Nothing written", result.stdout)
        self.assertEqual(self.watcher.read_text(), WATCHER)
        self.assertEqual(self.processor.read_text(), PROCESSOR)
        self.assertEqual(self.backups(), [])

    def test_apply_and_alias_matching(self):
        self.run_engine("apply")
        watch = self.watcher.read_text()
        self.assertIn("kfx-zip|[.]impresso|[.]physical|[.]print|[.]printed", watch)
        self.assertEqual(self.watcher.stat().st_mode & 0o777, 0o755)
        for fmt in ("impresso", "physical", "print", "printed"):
            result = subprocess.run(["bash", "-c", 'source "$1"; is_supported_ingest_file "$2"',
                                     "_", str(self.watcher), "example." + fmt.upper()])
            self.assertEqual(result.returncode, 0, fmt)
        for filename in ("blueprint", "file.sprint", "test.unprinted", "test.physical.tmp"):
            result = subprocess.run(["bash", "-c", 'source "$1"; is_supported_ingest_file "$2"',
                                     "_", str(self.watcher), filename])
            self.assertNotEqual(result.returncode, 0, filename)
        self.assertEqual(len(self.backups()), 2)
        namespace = {}
        exec(compile(self.processor.read_text(), "fixture", "exec"), namespace)
        class Processor:
            is_target_format = False
            def __init__(self, fmt):
                self.input_format = fmt
                self.calls = []
            def add_book_to_library(self, path):
                self.calls.append(("import", path))
            def convert(self):
                self.calls.append(("convert",))
            def ingest_acsm(self):
                self.calls.append(("fulfil",))
        for fmt in ("impresso", "physical", "print", "printed", "epub", "acsm"):
            processor = Processor(fmt)
            namespace["process"](processor, "fixture." + fmt)
            expected = [("convert",)] if fmt == "epub" else [("fulfil",)] if fmt == "acsm" else [("import", "fixture." + fmt)]
            self.assertEqual(processor.calls, expected)

    def test_apply_twice_then_check(self):
        self.run_engine("apply")
        before = [p.read_bytes() for p in [self.watcher, self.processor, *self.backups()]]
        result = self.run_engine("apply")
        self.assertIn("0 script(s) changed", result.stdout)
        self.run_engine("check")
        self.assertEqual(before, [p.read_bytes() for p in [self.watcher, self.processor, *self.backups()]])

    def test_revert_and_reapply(self):
        self.run_engine("apply")
        self.run_engine("revert")
        self.assertEqual(self.watcher.read_text(), WATCHER)
        self.assertEqual(self.processor.read_text(), PROCESSOR)
        self.run_engine("apply")
        self.run_engine("revert")

    def test_migrate_legacy_then_restore_legacy(self):
        old_w = WATCHER.replace("|kfx-zip)", "|kfx-zip|impresso)")
        old_p = PROCESSOR.replace(ANCHOR, LEGACY + ANCHOR)
        self.watcher.write_text(old_w)
        self.processor.write_text(old_p)
        self.run_engine("apply")
        self.assertNotIn(LEGACY, self.processor.read_text())
        self.assertNotIn("|impresso|", self.watcher.read_text())
        self.run_engine("revert")
        self.assertEqual(self.watcher.read_text(), old_w)
        self.assertEqual(self.processor.read_text(), old_p)

    def test_unknown_processor_keeps_watcher_unmodified(self):
        self.processor.write_text(PROCESSOR.replace(ANCHOR, '        elif nbp.is_target_format:\n'))
        self.run_engine("apply", success=False)
        self.assertEqual(self.watcher.read_text(), WATCHER)
        self.assertEqual(self.backups(), [])

    def test_unknown_watcher_keeps_processor_unmodified(self):
        self.watcher.write_text(WATCHER.replace("SUPPORTED_EXT_REGEX", "FORMATS"))
        self.run_engine("apply", success=False)
        self.assertEqual(self.processor.read_text(), PROCESSOR)
        self.assertEqual(self.backups(), [])

    def test_revert_refuses_modified_script(self):
        self.run_engine("apply")
        self.watcher.write_text(self.watcher.read_text() + "\n# local change\n")
        before = self.processor.read_bytes()
        self.run_engine("revert", success=False)
        self.assertEqual(self.processor.read_bytes(), before)

    def test_missing_backup_refuses_apply_and_revert(self):
        self.run_engine("apply")
        Path(str(self.processor) + SUFFIX).unlink()
        self.run_engine("apply", success=False)
        self.run_engine("revert", success=False)

    def test_conflicting_backup_refuses_patch(self):
        self.run_engine("apply")
        self.watcher.write_text(self.watcher.read_text() + "\n# edited\n")
        before = self.processor.read_bytes()
        self.run_engine("apply", success=False)
        self.assertEqual(self.processor.read_bytes(), before)

    def test_syntax_error_does_not_write(self):
        self.processor.write_text(PROCESSOR + "\ninvalid ! syntax\n")
        self.run_engine("apply", success=False)
        self.assertEqual(self.watcher.read_text(), WATCHER)
        self.assertEqual(self.backups(), [])
