# calibre-impresso

A Calibre metadata-reader plugin for cataloguing physical books using small EPUB-based descriptor files containing bibliographic metadata and optionally a cover, rather than the actual book text.

[Português](README.md)

See the [IMPRESSO format specification](FORMAT.md) and [three example descriptors](example-books/).

## Formats

IMPRESSO (`.impresso`, Portuguese for “printed”) is the primary format. PHYSICAL (`.physical`), PRINT (`.print`) and PRINTED (`.printed`) are equivalent aliases, stored as distinct formats in Calibre. All four use the standard EPUB metadata and cover reader. Use valid EPUB structures, with metadata and an optional notice page; do not treat a descriptor as a readable copy of a book.

## Desktop Calibre

Build or download `ImpressoMetadataReader.zip` from an approved release, then use Preferences → Plugins → Load plugin from file. Restart if prompted. Test with a disposable library.

## CWNG (Podman)

CWNG's automatic ingest additionally needs the optional local patch until native extensibility is available. Enable `CWA_CALIBRE_USER_PLUGINS=true` on container creation, retaining existing settings and volumes. Install the ZIP with the same user that owns the Calibre configuration (see [Portuguese installation commands](README.md#cwng-podman)). Use the correct configured user: under rootless Podman keep-id, this is often the container default, not `abc`.

```bash
chmod +x cwng-patch.sh
./cwng-patch.sh check --container cwng
./cwng-patch.sh apply --container cwng --restart
```

**Optional: web upload.** In Admin → Edit Basic Configuration → Feature Configuration, find **Allowed Upload Fileformats**. Append `,impresso,physical,print,printed` to the existing comma-separated list, preserving the other formats. Save and use the Upload Books button. Do not disable file content validation. Web upload uses the same ingest pipeline and still requires the plugin and patch. See [example books](example-books/).

The check is read-only. The apply step backs up and validates both application scripts before modifying them. No database or volume ownership changes are performed. The patch only bypasses conversion for the supported custom formats. By default it does not restart the container.

After recreating or upgrading the container, check compatibility first. Stop on incompatibility; upstream may have introduced a better solution. The plugin is persistent if the Calibre config volume is retained. Revert restores verified pre-0.2.0 patch backups:

```bash
./cwng-patch.sh revert --container cwng --restart
```

A previous one-extension experimental patch, if present, is restored by revert. Backups are in the container writable layer and do not survive container removal. Reverting does not remove imported records. To remove the plugin, use Calibre's plugin manager.

## Source and tests

```bash
python3 -m unittest discover -s tests -v
bash -n scripts/cwng-patch.sh
python3 scripts/build-release.py
```

The two release artifacts are in `dist/`. Local tests use synthetic fixtures and a mock Calibre API. The initial one-format prototype worked on CWNG 4.1.81; PHYSICAL has now been imported successfully through web upload in release 0.2.0; remaining formats still require end-to-end verification. See [compatibility and acceptance tests](docs/compatibility.md).

The plugin only reads metadata; it does not implement a reader, writer, or modifications to OPDS/download controls. Additional metadata edits may not be embedded back into the descriptor.

## License

GPL-3.0-or-later; see [LICENSE](LICENSE). Independent project using Calibre's native plugin API. Not affiliated with [Calibre](https://github.com/kovidgoyal/calibre) or [Calibre-Web NextGen](https://github.com/new-usemame/Calibre-Web-NextGen).

For publication, see the [GitHub preparation guide](docs/github.md).

🦎
