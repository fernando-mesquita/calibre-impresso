# Compatibility and verification

The initial IMPRESSO-only prototype was exercised successfully in a live CWNG v4.1.81 installation: metadata, cover extraction, ingest without conversion and storage as IMPRESSO. No private test data are included in this project.

In release 0.2.0, PHYSICAL was imported successfully through CWNG web upload after appending the custom extensions to Allowed Upload Fileformats; the logs confirmed direct import without conversion and a PHYSICAL checksum. Other formats remain to be confirmed end to end in 0.2.0.

Release 0.2.0 adds three distinct file extensions using the same Calibre reader. The host patch checks the observed v4.1.81 source anchors, not an image-version string. This is not a promise of support for other releases. Unknown source structures, conflicting backups and unexpected prior modifications must stop the patch.

## Manual acceptance test (disposable library recommended)

1. Create or obtain four valid EPUB metadata-only packages using invented titles, author, ISBN (optional), tags and a generated cover. Save each with a different extension and distinct metadata; do not merely retest the same identity.
2. Install the plugin and run `ebook-meta` on each file with a neutral filename. Confirm internal title, authors, tags and extracted cover; a guessed filename is not sufficient.
3. In desktop Calibre or through CWNG's ingest folder, add one file per format. Inspect each entry's displayed format, cover, author, tags and identifier if set.
4. Check that ordinary EPUB imports and configured conversion behave as before. Verify the custom formats are not auto-converted.
5. Re-run patch check/apply, then test revert in a disposable container. Confirm no duplicate changes and that backup conflicts abort.
6. After each CWNG or Calibre upgrade, repeat checks and the acceptance tests before using real records. Watch for upstream support and retire the patch if it becomes unnecessary.

The metadata reader does not write metadata back into the custom file, implement a reader, alter OPDS or suppress download/send buttons. Calibre may display or offer these descriptors as file formats; do not send them to readers as if they contained a book. Distinct aliases are stored as distinct formats, not normalized to IMPRESSO.
