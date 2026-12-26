# AGENTS.md

## Scope
This is an independent Calibre metadata-reader plugin. Do not merge it with other projects. The primary format is IMPRESSO; PHYSICAL, PRINT, PRINTED are equivalent aliases.

## Engineering
- Research available upstream solutions before writing new code. Prefer native mechanisms, simple solutions, privacy, interoperability, minimal dependencies and open source.
- Keep the plugin a thin reader of EPUB-based packages. Never generate or include real book content, personal library data, private paths, credentials or identifying test data.
- Prioritize current Calibre and CWNG versions. Preserve incidental compatibility with older releases, but do not add legacy-specific branches, workarounds, or extensive version matrices without owner approval.
- The library database remains authoritative for edited metadata. Do not implement a metadata writer or modify the original descriptor as part of the reader; validate web-export behavior separately before claiming that updated metadata is embedded in downloaded custom formats.
- Use CWNG's native extra-ingest-extension setting (available since v4.1.92); do not ship or reintroduce a local CWNG patch. Never access or edit metadata.db directly. Do not change the application's other formats, permissions, conversion behavior or services.
- Use synthetic fixtures; do not claim that real Calibre or CWNG integration tests ran when only isolated tests ran.
- Before release: run `python3 -m unittest discover -s tests -v` and `python3 scripts/build-release.py`. Check actual Calibre/CWNG compatibility manually in a test library before declaring it verified.
- Keep the existing CI workflow limited to offline unit tests and local ZIP build/verification on standard hosted runners, triggered by pushes/PRs to main or manual runs.
- A single separate weekly upstream audit workflow (also manually dispatchable) may query official public Calibre and CWNG stable releases and inspect relevant upstream source changes in read-only mode. Scope it to the metadata-reader API, native extra-file-extension ingest/upload, format preservation, and related metadata/cover or conversion behavior. Compare against explicitly reviewed, versioned references; do not execute downloaded upstream code, reintroduce the retired CWNG patch, or use real books, accounts, credentials, production services or private infrastructure.
- Upstream monitoring is a change-detection aid, not a real integration test. A new release alone is informational; potentially relevant changes or an incomplete check require investigation and may fail the audit to trigger native GitHub notifications. Do not automatically update references, modify code, create issues or PRs, publish or deploy. Validate the audit before retiring any overlapping notification; preserve independent analytical reviews and other projects' monitoring.
- For all GitHub Actions use free standard hosted runners, read-only repository permissions, commit-pinned action dependencies, bounded execution time and no paid artifacts, AI APIs, production credentials or automatic publication/deployment. Obtain separate owner approval for workflow implementation/publication and repository configuration changes.
- Obtain owner approval for publication, production changes, destructive actions and license changes. Avoid exposing names, emails or account identifiers in code, examples, artifacts or commit metadata.
- Version changes together in plugin, docs and changelog; maintain only main and versioned releases unless owner approves otherwise.

## Authorship and credits
Repository commits remain authored by the project owner; use a privacy-protecting GitHub no-reply address if available and approved. Preserve third-party copyrights and licenses. Include `Assisted-by: Borges (ChatGPT)` and/or `Assisted-by: Codex (OpenAI)` in commit bodies as applicable. Do not create commits or publish without authorization. Use only the gecko emoji (🦎) as the public README signature, without personal names or nicknames.
