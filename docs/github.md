# Prepare a GitHub repository

The proposed repository name is `calibre-impresso`. This is a small independent project with a single main branch, two release assets and no hosted service. Publication requires the owner's explicit approval.

1. Review the source and license, run tests and complete the [manual acceptance test](compatibility.md). Start private if desired.
2. Create an empty GitHub repository. Do not add a second license or README if uploading the existing project.
3. Configure Git's author identity for this repository if needed, using a non-identifying display name and the GitHub-provided no-reply email that you choose in account settings. GitHub still associates public activity with its account; review profile, commit identity and email privacy before publishing. Never commit passwords, tokens, personal library data or container configuration.
4. From the extracted project directory:

```bash
git init -b main
git add .
git diff --cached --stat
git diff --cached
git commit -m "Prepare calibre-impresso v0.2.0" -m "Assisted-by: Borges (ChatGPT)"
```

5. Add the actual remote URL provided by GitHub and push only after review. This is a release candidate until all four formats are tested in a real installation.
6. After approval, create a versioned release and attach the generated `dist/ImpressoMetadataReader.zip` and `dist/cwng-patch.sh` together. Keep the source, tests, documentation and version changes in the repository.
