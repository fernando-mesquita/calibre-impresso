# Changelog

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
