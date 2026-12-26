# GitHub release workflow

calibre-impresso is a small independent project with a single main branch, one release asset and no hosted service. Publication and commits require the owner's explicit approval.

1. Review the source and license, run tests and build the plugin:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/build-release.py
```

2. Review the [manual acceptance tests](compatibility.md). Prioritize current releases; describe a version as a candidate until reviewed and the owner approves its publication. Explicitly record outstanding or unexecuted runtime tests; a stable publication is not a claim of universal compatibility.
3. In the existing Git checkout, review the diff. Preserve the project's history and use the owner's approved Git author identity and privacy-protecting no-reply email. Never commit personal library content, credentials or private container configuration.
4. After owner approval, commit the reviewed version changes together. Include `Assisted-by: Borges (ChatGPT)` and/or `Assisted-by: Codex (OpenAI)` in the commit body as applicable; retain prior credits and licenses.
5. Only after authorization, push to the existing repository and create a versioned release. Attach only `dist/ImpressoMetadataReader.zip`. No standalone CWNG patch is distributed beginning with v0.3.0. Keep older releases and history intact.

## Continuous integration

The workflow in `.github/workflows/ci.yml` runs the same local commands on a standard GitHub-hosted Ubuntu runner. Its triggers are pushes to main, pull requests targeting main, and manual dispatch. It uses read-only repository access, a commit-pinned checkout action, no stored credentials, and a five-minute job timeout. This CI workflow has no scheduled runs, artifact uploads, paid runners, AI services, publication or deployment. Standard hosted runners are [free for public repositories](https://docs.github.com/en/actions/concepts/billing-and-usage); review billing before changing repository visibility or using other resources. Review the first GitHub-hosted run before declaring CI verified.

## Weekly upstream audit

[Weekly upstream audit](../.github/workflows/weekly-audit.yml) is independent of CI. It runs every Monday at 08:47 UTC, or by manual dispatch, on a standard Ubuntu runner, with read-only access, a five-minute timeout and no checkout or third-party actions. It uses GitHub's public releases and contents APIs through the runner's GitHub CLI and ephemeral read-only token; it does not download and execute upstream code or require production credentials.

The checked-in baseline, reviewed at source level on 2026-12-26, monitors 15 files across Calibre v9.21.0 and CWNG v4.1.97. Calibre covers plugin registration, metadata reader delegation and EPUB cover handling/writer support; CWNG covers native extra-format ingest, user plugins, conversion, web upload and export. Whole-file SHA comparisons can flag unrelated edits and do not detect all possible upstream changes. CWNG v4.1.97 retains the direct extra-format import path; changes since v4.1.93 include Calibre-generated cover options and export cover sidecar handling. Neither the newer CWNG runtime nor embedding edited metadata into custom-format downloads is established by this source review.

A different stable release alone is informational. A changed or missing file, an invalid response or an incomplete API check fails the job, so GitHub's native Actions notifications can signal review. Inspect the logs and upstream diff; update references only after reviewing the changes and receiving owner approval. Repeat relevant disposable-library acceptance tests when needed. No automatic issue, PR, baseline update, release or deployment is created. The audit does not replace security/release subscriptions, the quarterly technical review or runtime acceptance.

The initial manual [audit run](https://github.com/fernando-mesquita/calibre-impresso/actions/runs/51911237601) completed successfully, checking all 15 files; the existing CI run also passed. The shell logic was separately checked with simulated matching files, a new release with unchanged files, changed files, missing files, invalid responses and a release lookup error. These checks establish the expected detection behavior, not runtime integration or actual email delivery.
