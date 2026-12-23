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

The workflow in `.github/workflows/ci.yml` runs the same local commands on a standard GitHub-hosted Ubuntu runner. Its triggers are pushes to main, pull requests targeting main, and manual dispatch. It uses read-only repository access, a commit-pinned checkout action, no stored credentials, and a five-minute job timeout. No scheduled runs, artifact uploads, paid runners, AI services, publication or deployment are configured. Standard hosted runners are [free for public repositories](https://docs.github.com/en/actions/concepts/billing-and-usage); review billing before changing repository visibility or using other resources. Review the first GitHub-hosted run before declaring CI verified.
