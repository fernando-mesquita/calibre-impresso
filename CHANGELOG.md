# Changelog

## 0.3.0 — 2026-12-23 (release candidate)
- Fix Calibre 7.x compatibility by calling the native EPUB metadata reader without the newer `ftype` keyword; rely on the native reader to rewind the stream.
- Test both legacy and current reader signatures for all four formats and verify error propagation.
- Retire the standalone CWNG ingest patch and its tests. CWNG v4.1.92 introduced the native Extra File Extensions setting ([upstream issue #3246](https://github.com/new-usemame/Calibre-Web-NextGen/issues/3246)).
- Ship only the Calibre plugin ZIP; update installation, migration and compatibility documentation. The IMPRESSO format specification and four extensions are unchanged.
- Live acceptance on CWNG v4.1.93: IMPRESSO imported with correct title, author, cover, description and tag from embedded metadata and retained the original format. The other three extensions and standalone Calibre 7.x runtime tests remain pending.

## 0.2.0 — 2026-12-21 (release candidate)
- Preserve IMPRESSO as the primary extension; add PHYSICAL, PRINT and PRINTED aliases.
- Provide a standalone CWNG patch with explicit check/apply/revert modes, compatibility checks, backups, syntax validation and optional restart.
- Recognize the exact earlier one-format experimental CWNG patch for migration. Reverting restores the state immediately before this release, including the earlier experimental patch if it was present.
- Add a reproducible plugin build, synthetic regression tests, bilingual documentation, format specification and three metadata-only examples with original illustrative covers.
- Remove identifying or personal data from the plugin and fixtures.
- Document optional web upload configuration; PHYSICAL successfully imported through the CWNG UI on v0.2.0. The remaining formats still need end-to-end verification in this release.

## 0.1.0 — experimental
- Initial IMPRESSO metadata reader delegates to the native EPUB reader.
- A single-format ingest experiment succeeded in CWNG 4.1.81.
