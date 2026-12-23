# Compatibility and verification

## Calibre

Release 0.3.0 fixes the incompatibility with Calibre 7.x: the EPUB reader is called with only the stream. The source signatures in [7.6.0](https://github.com/kovidgoyal/calibre/blob/v7.6.0/src/calibre/ebooks/metadata/epub.py), [7.26.0](https://github.com/kovidgoyal/calibre/blob/v7.26.0/src/calibre/ebooks/metadata/epub.py), [8.0.0](https://github.com/kovidgoyal/calibre/blob/v8.0.0/src/calibre/ebooks/metadata/epub.py) and [9.21.0](https://github.com/kovidgoyal/calibre/blob/v9.21.0/src/calibre/ebooks/metadata/epub.py) confirm that the single-argument call is valid, enables cover extraction by default and rewinds the stream internally.

In the v0.3.1 source, the reader implementation is unchanged apart from its version number. Unit tests exercise the current reader signature, require delegation with exactly the original stream and no extra arguments, and cover error propagation for all four extensions. This preserves the single-argument call without a legacy-specific implementation. Tests do not exercise a real Calibre runtime. The packaged v0.3.1 passed CWNG live acceptance (see below); standalone Calibre runtime acceptance remains untested. Prioritize the current Calibre version rather than a matrix of older releases. The earlier standalone v0.3.0 runtime checks were not completed.

## CWNG

The standalone local ingest patch was retired in release 0.3.0. CWNG v4.1.92 added native support for extra file extensions, imported without conversion. See the [upstream maintainer's confirmation](https://github.com/new-usemame/Calibre-Web-NextGen/issues/3246#issuecomment-7938328430) and [v4.1.92 ingest configuration source](https://github.com/new-usemame/Calibre-Web-NextGen/blob/v4.1.92/cps/services/ingest_extra_formats.py). The maintainer reported successful title and cover extraction and preservation of the PHYSICAL format with the earlier plugin and example files. This is independent upstream evidence, not a runtime test of v0.3.0.

Live test of v0.3.0 on CWNG v4.1.93 (2026-12-23): the project owner installed the plugin and imported a test descriptor with a neutral filename. The resulting entry showed the embedded title, author, illustrative cover, description and tag; the Files panel showed IMPRESSO, not EPUB. This verifies the primary format in that installation. PHYSICAL, PRINT, and PRINTED have not yet been re-tested end to end with v0.3.0.

Live test of v0.3.1 on CWNG (2026-12-23): four separate synthetic descriptors, one per supported extension, were ingested. The resulting library view showed all four embedded titles, authors and covers. The owner subsequently reported success on the remaining checks (original formats, tags/descriptions and export). No exported file bytes, original-file hashes or per-alias export results were independently inspected. This supports release acceptance without establishing universal metadata-write or export compatibility.

Use the native Extra File Extensions setting and install the Calibre plugin. For browser uploads, configure Allowed Upload Fileformats separately. Older CWNG builds without native support are outside the v0.3.0 automatic-ingest workflow.

Historical validation: the initial IMPRESSO-only prototype was exercised in CWNG v4.1.81 (cover, metadata, direct ingest, IMPRESSO storage). Release 0.2.0 also successfully imported PHYSICAL using its old patch and web-upload configuration. These results do not establish native ingest compatibility for all four formats.

## Manual acceptance test (disposable library recommended)

1. Install the built v0.3.1 plugin in a current test Calibre installation. Create four valid EPUB metadata-only packages using invented, distinct titles, authors, tags, and generated covers. Save one with each supported extension.
2. Run `ebook-meta` on each with a neutral filename. Confirm the internal title, authors, tags and extracted cover, rather than the filename fallback.
3. In desktop Calibre, import all four and verify the actual stored formats, metadata and covers. Test ordinary EPUB import as a control.
4. On a clean supported CWNG installation, configure the four extra file extensions, enable user plugins and install v0.3.1. Use the monitored folder to import all four, even with automatic conversion enabled, and confirm they retain their respective extensions with correct metadata and covers.
5. If web upload is used, separately test it after configuring Allowed Upload Fileformats. Keep file validation enabled. Check logs for failures or unwanted conversions.
6. On a disposable CWNG library with metadata embedding on download enabled, change a descriptor's title, author, tags and cover in the web UI. Verify that the library shows those edits. Download a copy, inspect its embedded metadata and cover using the installed plugin and `ebook-meta` (use a neutral filename), and compare the original library descriptor's SHA-256 before and after the operation without editing that file. Record whether the updated metadata and original file are preserved, and repeat for the other custom extensions if needed. A successfully downloaded file or an accurate download filename is not evidence of embedded metadata.
7. Repeat relevant checks on current CWNG or Calibre upgrades when compatibility may be affected. Do not use production records for initial acceptance.

The metadata reader does not write metadata back into the custom file, implement a reading interface, alter OPDS or suppress download/send buttons. This is a deliberate scope decision: the library database is authoritative for edits, and the original descriptor must not be rewritten by this plugin. CWNG's [download export in v4.1.93](https://github.com/new-usemame/Calibre-Web-NextGen/blob/v4.1.93/cps/embed_helper.py) uses Calibre's export; Calibre's [built-in EPUB metadata writer in v9.21.0](https://github.com/kovidgoyal/calibre/blob/v9.21.0/src/calibre/customize/builtins.py) registers EPUB and KEPUB, not these aliases. Thus embedding edits in downloaded custom descriptors is unverified and should not be relied on without the acceptance test. Back up the complete library, including its database.

Calibre may display or offer these descriptors as file formats; do not send them to readers as if they contained a book. Distinct aliases are stored as distinct formats, not normalized to IMPRESSO.
