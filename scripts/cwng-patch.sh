#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Assisted-by: Borges (ChatGPT)
set -euo pipefail

usage() {
    cat <<'HELP'
Usage: cwng-patch.sh [check|apply|revert] [--container NAME] [--restart]
  check   Inspect compatibility without modifying files (default).
  apply   Back up and patch compatible scripts.
  revert  Restore only the verified pre-patch backups.
  --container NAME  Podman container name (default: cwng).
  --restart         Restart after successful apply/revert (opt-in).
HELP
}

action=check
container=cwng
restart=false
if [[ ${1:-} =~ ^(check|apply|revert)$ ]]; then
    action=$1; shift
fi
while (( $# )); do
    case "$1" in
        --container)
            if (( $# < 2 )) || [[ -z "$2" || "$2" == -* ]]; then
                echo "Missing or invalid container name" >&2; exit 2
            fi
            container=$2; shift 2 ;;
        --restart) restart=true; shift ;;
        -h|--help) usage; exit 0 ;;
        *) usage >&2; exit 2 ;;
    esac
done
if [[ "$action" == check && "$restart" == true ]]; then
    echo "--restart requires apply or revert" >&2; exit 2
fi
if [[ ! "$container" =~ ^[a-zA-Z0-9][a-zA-Z0-9_.-]*$ ]]; then
    echo "Invalid container name" >&2; exit 2
fi

# Root is used only inside the existing container, for its application scripts.
# No host sudo, database access, or volume ownership changes.
podman exec -i --user 0 "$container" python3 - "$action" /app/calibre-web-automated/scripts <<'PY'
from pathlib import Path
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile

FORMATS = ("impresso", "physical", "print", "printed")
BACKUP_SUFFIX = ".calibre-impresso-0.2.0.bak"
WATCH_MARK = "# calibre-impresso: custom ingest extensions (0.2.0)\n"
PROC_BEGIN = "        # BEGIN calibre-impresso 0.2.0\n"
PROC_END = "        # END calibre-impresso 0.2.0\n"
ANCHOR = "        elif nbp.is_target_format: # File can just be imported\n"
LEGACY = (
    '        elif nbp.input_format == "impresso":\n'
    '            print("[ingest-processor]: Importing IMPRESSO without conversion...", flush=True)\n'
    '            nbp.add_book_to_library(filepath)\n'
)
BLOCK = (
    PROC_BEGIN
    + '        elif nbp.input_format in {"impresso", "physical", "print", "printed"}:\n'
    + '            print(f"[ingest-processor]: Importing {nbp.input_format.upper()} without conversion...", flush=True)\n'
    + '            nbp.add_book_to_library(filepath)\n'
    + PROC_END
)
WATCH_RE = re.compile(r"^SUPPORTED_EXT_REGEX='\(([^'\n]+)\)\$'\n", re.M)

def fail(message):
    raise RuntimeError(message)

def patch_watcher(source):
    matches = list(WATCH_RE.finditer(source))
    if len(matches) != 1:
        fail("Unknown watcher extension-list structure; review the CWNG version.")
    match = matches[0]
    existing = match.group(1).split("|")
    exact = {"[.]" + fmt for fmt in FORMATS}
    if any(not re.fullmatch(r"[a-z0-9][a-z0-9_.-]*", x) and x not in exact for x in existing):
        fail("Unexpected extension syntax; refusing to rewrite it.")
    # Validate the observed entry point and its use, not just a coincidental string.
    if "is_supported_ingest_file()" not in source or source.count("SUPPORTED_EXT_REGEX") < 3:
        fail("Unknown watcher filtering structure.")
    # Match a real extension, not arbitrary suffixes such as "blueprint".
    desired = [x for x in existing if x not in FORMATS and x not in exact]
    desired.extend("[.]" + fmt for fmt in FORMATS)
    if WATCH_MARK in source:
        if source.count(WATCH_MARK) != 1 or not source[:match.start()].endswith(WATCH_MARK) or existing != desired:
            fail("Modified or incomplete calibre-impresso watcher patch.")
        return source
    if "calibre-impresso: custom ingest extensions" in source:
        fail("Unknown watcher patch version.")
    if existing == desired:
        return source
    replacement = WATCH_MARK + "SUPPORTED_EXT_REGEX='(" + "|".join(desired) + ")$'\n"
    return source[:match.start()] + replacement + source[match.end():]

def patch_processor(source):
    if source.count(ANCHOR) != 1:
        fail("Unknown processor direct-import branch; review the CWNG version.")
    if source.count(BLOCK) == 1 and BLOCK + ANCHOR in source:
        if source.count(PROC_BEGIN) != 1 or source.count(PROC_END) != 1 or LEGACY in source:
            fail("Duplicate or conflicting processor patch.")
        return source
    if "BEGIN calibre-impresso" in source or "END calibre-impresso" in source:
        fail("Unknown or modified processor patch.")
    if source.count(LEGACY) == 1 and LEGACY + ANCHOR in source:
        return source.replace(LEGACY + ANCHOR, BLOCK + ANCHOR, 1)
    if 'nbp.input_format == "impresso"' in source or LEGACY in source:
        fail("Unrecognized existing IMPRESSO customization.")
    return source.replace(ANCHOR, BLOCK + ANCHOR, 1)

def read_script(path):
    if path.is_symlink() or not path.is_file():
        fail(f"Not a regular script: {path}")
    return path.read_bytes().decode("utf-8")

def validate(path, content):
    if path.suffix == ".sh":
        subprocess.run(["bash", "-n"], input=content, text=True, check=True)
    else:
        compile(content, str(path), "exec")

def atomic_write(path, content):
    original = path.stat()
    fd, temp = tempfile.mkstemp(prefix="." + path.name + ".", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            if (os.fstat(stream.fileno()).st_uid, os.fstat(stream.fileno()).st_gid) != (original.st_uid, original.st_gid):
                os.fchown(stream.fileno(), original.st_uid, original.st_gid)
            os.fchmod(stream.fileno(), stat.S_IMODE(original.st_mode))
            stream.write(content.encode("utf-8"))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)

def main(action, root):
    scripts = [
        (root / "services/cwa-ingest-service.sh", patch_watcher, WATCH_MARK),
        (root / "ingest_processor.py", patch_processor, PROC_BEGIN),
    ]
    changes = []
    for path, transform, marker in scripts:
        before = read_script(path)
        backup = Path(str(path) + BACKUP_SUFFIX)
        if backup.exists() and (backup.is_symlink() or not backup.is_file()):
            fail(f"Invalid backup: {backup}")
        if action == "revert":
            if not backup.exists():
                if marker in before:
                    fail(f"Missing backup for patched script: {path.name}")
                print(f"{path.name}: no release backup; left unchanged")
                continue
            after = read_script(backup)
            if before != after and transform(after) != before:
                fail(f"{path.name}: changed since patch; refusing to overwrite.")
        else:
            after = transform(before)
            if backup.exists():
                baseline = read_script(backup)
                if before not in (baseline, transform(baseline)) or transform(baseline) != after:
                    fail(f"{path.name}: backup conflicts with current source.")
            elif marker in before:
                fail(f"Missing backup for patched script: {path.name}")
        validate(path, before)
        validate(path, after)
        if before != after:
            changes.append((path, before, after, backup))
        print(f"{path.name}: {'change required' if before != after else 'unchanged'}")
    if action == "check":
        print(f"Compatible: {len(changes)} script(s) would change. Nothing written.")
        return
    # Create all backups before changing either script.
    if action == "apply":
        for path, before, after, backup in changes:
            if not backup.exists():
                # Exclusive creation protects a pre-existing backup from replacement.
                with backup.open("xb") as stream:
                    stream.write(before.encode("utf-8"))
                shutil.copystat(path, backup)
            elif read_script(backup) != before:
                fail(f"Backup changed: {backup}")
    modified = []
    try:
        for path, before, after, backup in changes:
            if read_script(path) != before:
                fail(f"{path.name} changed during patching.")
            atomic_write(path, after)
            modified.append((path, before))
    except Exception:
        for path, before in reversed(modified):
            atomic_write(path, before)
        raise
    print(f"OK: {action}; {len(changes)} script(s) changed; syntax validated.")
    if changes:
        print("Restart CWNG to load the changes.")

try:
    main(sys.argv[1], Path(sys.argv[2]))
except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError, SyntaxError) as exc:
    print(f"ERROR: {exc}", file=sys.stderr)
    sys.exit(1)
PY

if [[ "$restart" == true ]]; then
    podman restart "$container"
fi
