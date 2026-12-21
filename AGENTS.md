# AGENTS.md

## Scope
This is an independent Calibre metadata-reader plugin and optional, local CWNG ingest patch. Do not merge it with other projects. The primary format is IMPRESSO; PHYSICAL, PRINT, PRINTED are equivalent aliases.

## Engineering
- Research available upstream solutions before writing new code. Prefer native mechanisms, simple solutions, privacy, interoperability, minimal dependencies and open source.
- Keep the plugin a thin reader of EPUB-based packages. Never generate or include real book content, personal library data, private paths, credentials or identifying test data.
- Keep the CWNG patch optional, narrowly scoped, reversible, idempotent and fail-closed on unknown source structures. Never access or edit metadata.db directly. Do not change the application's other formats, permissions, conversion behavior or services.
- Use synthetic fixtures; do not claim that real Calibre or CWNG integration tests ran when only isolated tests ran.
- Before release: run `python3 -m unittest discover -s tests -v`, `bash -n scripts/cwng-patch.sh`, and `python3 scripts/build-release.py`. Check actual Calibre/CWNG compatibility manually in a test library before declaring it verified.
- Obtain owner approval for publication, production changes, destructive actions and license changes. Avoid exposing names, emails or account identifiers in code, examples, artifacts or commit metadata.
- Version changes together in plugin, patch, docs and changelog; maintain only main and versioned releases unless owner approves otherwise.

## Authorship and credits
Repository commits remain authored by the project owner; use a privacy-protecting GitHub no-reply address if available and approved. Preserve third-party copyrights and licenses. Include `Assisted-by: Borges (ChatGPT)` and/or `Assisted-by: Codex (OpenAI)` in commit bodies as applicable. Do not create commits or publish without authorization. Use only the gecko emoji (🦎) as the public README signature, without personal names or nicknames.
