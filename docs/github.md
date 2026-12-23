# GitHub release workflow

calibre-impresso is a small independent project with a single main branch, one release asset and no hosted service. Publication and commits require the owner's explicit approval.

1. Review the source and license, run tests and build the plugin:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/build-release.py
```

2. Complete the [manual acceptance tests](compatibility.md). Until verified, describe the version as a release candidate.
3. In the existing Git checkout, review the diff (including removed legacy patch files). Preserve the project's history and use the owner's approved Git author identity and privacy-protecting no-reply email. Never commit personal library content, credentials or private container configuration.
4. After owner approval, commit the reviewed version changes together. Include `Assisted-by: Borges (ChatGPT)` and/or `Assisted-by: Codex (OpenAI)` in the commit body as applicable; retain prior credits and licenses.
5. Only after authorization, push to the existing repository and create a versioned release. Attach only `dist/ImpressoMetadataReader.zip`. No standalone CWNG patch is distributed beginning with v0.3.0. Keep older releases and history intact.
