#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the plugin zip from this checkout."""
import ast
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
DIST.mkdir(exist_ok=True)
src = ROOT / "plugin" / "__init__.py"
src_bytes = src.read_bytes()
ast.parse(src_bytes, filename=str(src))
info = zipfile.ZipInfo("__init__.py", (2020, 1, 1, 0, 0, 0))
info.create_system = 3
info.external_attr = 0o100644 << 16
info.compress_type = zipfile.ZIP_DEFLATED
output = DIST / "ImpressoMetadataReader.zip"
with zipfile.ZipFile(output, "w") as archive:
    archive.writestr(info, src_bytes)
with zipfile.ZipFile(output) as archive:
    if (archive.namelist() != ["__init__.py"]
            or archive.testzip() is not None
            or archive.read("__init__.py") != src_bytes):
        raise RuntimeError("Invalid plugin ZIP")
print("Built and verified: dist/ImpressoMetadataReader.zip")
