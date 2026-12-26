# calibre-impresso

A Calibre metadata-reader plugin for cataloguing physical books using small EPUB-based descriptor files containing bibliographic metadata and optionally a cover, rather than the actual book text.

[Português](README.md)

See the [IMPRESSO format specification](FORMAT.md) and [three example descriptors](example-books/).

## Formats

IMPRESSO (`.impresso`, Portuguese for “printed”) is the primary format. PHYSICAL (`.physical`), PRINT (`.print`) and PRINTED (`.printed`) are equivalent aliases, stored as distinct formats in Calibre. All four use the standard EPUB metadata and cover reader. Use valid EPUB structures, with metadata and an optional notice page; do not treat a descriptor as a readable copy of a book.

## Desktop Calibre

Build or download `ImpressoMetadataReader.zip` from an approved release, then use Preferences → Plugins → Load plugin from file. Restart if prompted. Test with a disposable library.

## CWNG (Podman)

CWNG **v4.1.92** introduced native support for ingesting custom file extensions without conversion ([upstream issue #3246](https://github.com/new-usemame/Calibre-Web-NextGen/issues/3246)). Starting with calibre-impresso v0.3.0, this project ships only the Calibre plugin, not an ingest patch. Older CWNG versions without that setting are not covered by the v0.3.0 automatic-ingest workflow.

1. Enable `CWA_CALIBRE_USER_PLUGINS=true` on container creation, retaining existing settings and volumes. Install the ZIP as the user that writes to the Calibre configuration (see [Portuguese installation commands](README.md#cwng-podman)). Back up your configuration and library, and use a disposable test library.
2. In NextGen settings, find **NextGen Auto-Ingest – Extra File Extensions** and append these values to the existing comma-separated list: `impresso, physical, print, printed`. Save. The configured extensions are imported as-is, not converted. The plugin is still needed to read the embedded metadata and cover.
3. **Optional: web upload.** In Admin → Edit Basic Configuration → Feature Configuration, append the same extensions to **Allowed Upload Fileformats**, preserving existing formats. Never disable file type/content validation.
4. Test all four formats and check metadata, cover, stored format and ordinary EPUB import using the [acceptance checklist](docs/compatibility.md).

### Migrating from v0.2.0

Installing the new ZIP updates the plugin, not the CWNG scripts. If you previously applied a local ingest patch, migrate to a clean official CWNG v4.1.92 or later image. Review and preserve the entire container configuration and persistent volumes, including the Calibre plugin directory, before recreating it; the previous writable layer and script backups will not survive removal. Do not reapply the older patch. If your installation already runs a clean, supported CWNG image, update the plugin and set the extra extensions. No database edit is needed. Historical releases remain documented; v0.3.0 does not provide patch application or reversal tools.

## Source and tests

Python 3.10 or later is required to build and test, with no third-party Python packages. Maintenance focuses on current Calibre and CWNG releases, preserving incidental compatibility without legacy-specific workarounds.

```bash
python3 -m unittest discover -s tests -v
python3 scripts/build-release.py
```

The single release asset is `dist/ImpressoMetadataReader.zip`. The build verifies the ZIP structure, integrity and exact source bytes. Local tests exercise the native reader contract, stream delegation, error propagation, UTF-8 source handling and reproducibility in the same environment. They are not runtime integration tests. See [compatibility and acceptance tests](docs/compatibility.md).

The continuous integration (CI) workflow runs tests and verifies the build on pushes and pull requests targeting main, or by manual dispatch. It does not publish releases, deploy code, upload artifacts, or use AI services. A [separate weekly upstream audit](docs/github.md#weekly-upstream-audit) flags changes to official Calibre or CWNG source files or incomplete checks, without executing upstream code or automatically updating or publishing the plugin. It does not replace integration tests.

## Metadata and export

The plugin is deliberately a metadata reader only. The Calibre library database is authoritative for edited metadata; the original descriptor is not rewritten by this plugin. It does not implement a reading interface, a metadata writer, or modifications to OPDS/download controls. Embedding edits into a web-downloaded copy depends on write support in Calibre/CWNG and has not been verified for the four custom extensions. Back up the library database and files, not just the descriptor.

## License

GPL-3.0-or-later; see [LICENSE](LICENSE). Independent project using Calibre's native plugin API. Not affiliated with [Calibre](https://github.com/kovidgoyal/calibre) or [Calibre-Web NextGen](https://github.com/new-usemame/Calibre-Web-NextGen).

For publication, see the [GitHub preparation guide](docs/github.md).

🦎
