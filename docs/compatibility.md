# Compatibility and verification

## Calibre

Release 0.3.0 fixes the incompatibility with Calibre 7.x: the EPUB reader is called with only the stream. The source signatures in [7.6.0](https://github.com/kovidgoyal/calibre/blob/v7.6.0/src/calibre/ebooks/metadata/epub.py), [7.26.0](https://github.com/kovidgoyal/calibre/blob/v7.26.0/src/calibre/ebooks/metadata/epub.py), [8.0.0](https://github.com/kovidgoyal/calibre/blob/v8.0.0/src/calibre/ebooks/metadata/epub.py) and [9.21.0](https://github.com/kovidgoyal/calibre/blob/v9.21.0/src/calibre/ebooks/metadata/epub.py) confirm that the single-argument call is valid, enables cover extraction by default and rewinds the stream internally.

Regression tests simulate both API signatures for all four extensions and ensure that parsing errors are not swallowed. The corrected call addresses the reported failure on Calibre 7.6, but these tests do not exercise a real Calibre runtime. Standalone Calibre runtime acceptance of the packaged v0.3.0, including Calibre 7.x, remains pending.

## CWNG

The standalone local ingest patch was retired in release 0.3.0. CWNG v4.1.92 added native support for extra file extensions, imported without conversion. See the [upstream maintainer's confirmation](https://github.com/new-usemame/Calibre-Web-NextGen/issues/3246#issuecomment-7938328430) and [v4.1.92 ingest configuration source](https://github.com/new-usemame/Calibre-Web-NextGen/blob/v4.1.92/cps/services/ingest_extra_formats.py). The maintainer reported successful title and cover extraction and preservation of the PHYSICAL format with the earlier plugin and example files. This is independent upstream evidence, not a runtime test of v0.3.0.

Live test of v0.3.0 on CWNG v4.1.93 (2026-12-23): the project owner installed the plugin and imported a test descriptor with a neutral filename. The resulting entry showed the embedded title, author, illustrative cover, description and tag; the Files panel showed IMPRESSO, not EPUB. This verifies the primary format in that installation. PHYSICAL, PRINT, and PRINTED have not yet been re-tested end to end with v0.3.0.

Use the native Extra File Extensions setting and install the Calibre plugin. For browser uploads, configure Allowed Upload Fileformats separately. Older CWNG builds without native support are outside the v0.3.0 automatic-ingest workflow.

Historical validation: the initial IMPRESSO-only prototype was exercised in CWNG v4.1.81 (cover, metadata, direct ingest, IMPRESSO storage). Release 0.2.0 also successfully imported PHYSICAL using its old patch and web-upload configuration. These results do not establish native ingest compatibility for all four formats.

## Manual acceptance test (disposable library recommended)

1. Install the built v0.3.0 plugin in a test Calibre installation. Create four valid EPUB metadata-only packages using invented, distinct titles, authors, tags, and generated covers. Save one with each supported extension.
2. Run `ebook-meta` on each with a neutral filename. Confirm the internal title, authors, tags and extracted cover, rather than the filename fallback. Repeat in Calibre 7.x and a current Calibre version.
3. In desktop Calibre, import all four and verify the actual stored formats, metadata and covers. Test ordinary EPUB import as a control.
4. On a clean supported CWNG installation, configure the four extra file extensions, enable user plugins and install v0.3.0. Use the monitored folder to import all four, even with automatic conversion enabled, and confirm they retain their respective extensions with correct metadata and covers.
5. If web upload is used, separately test it after configuring Allowed Upload Fileformats. Keep file validation enabled. Check logs for failures or unwanted conversions.
6. Repeat the relevant checks after each CWNG or Calibre upgrade. Do not use production records for initial acceptance.

The metadata reader does not write metadata back into the custom file, implement a reader, alter OPDS or suppress download/send buttons. Calibre may display or offer these descriptors as file formats; do not send them to readers as if they contained a book. Distinct aliases are stored as distinct formats, not normalized to IMPRESSO.
