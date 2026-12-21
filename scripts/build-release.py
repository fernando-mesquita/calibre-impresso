#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the plugin zip and standalone patch from this checkout."""
import ast
from pathlib import Path
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
DIST.mkdir(exist_ok=True)
src = ROOT / "plugin" / "__init__.py"
ast.parse(src.read_text())
info = zipfile.ZipInfo("__init__.py", (2020, 1, 1, 0, 0, 0))
info.create_system = 3
info.external_attr = 0o100644 << 16
info.compress_type = zipfile.ZIP_DEFLATED
with zipfile.ZipFile(DIST / "ImpressoMetadataReader.zip", "w") as archive:
    archive.writestr(info, src.read_bytes())
shutil.copy2(ROOT / "scripts" / "cwng-patch.sh", DIST / "cwng-patch.sh")
print("Built:", *(str(p.relative_to(ROOT)) for p in sorted(DIST.iterdir())), sep="\n")
