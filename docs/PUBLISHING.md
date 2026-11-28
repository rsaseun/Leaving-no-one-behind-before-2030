# Publishing this repository

## On GitHub

```bash
cd sdg3-social-gradients-policy
git init -b main
git add .
git commit -m "Data and code for the Journal of Public Health Policy manuscript (v1.1.0)"
git remote add origin https://github.com/<github-username>/sdg3-social-gradients-policy.git
git push -u origin main
git tag v1.1.0 && git push origin v1.1.0
```

Replace `<github-username>` in `README.md` and `CITATION.cff` with the account or organisation name. The workflow in
`.github/workflows/reproduce.yml` then runs the tests and the full reproduction on every push.

## During double-blind review

The repository names the authors. For review, share an anonymised mirror (for example, Anonymous GitHub at
anonymous.4open.science, which hides names in files and commit history) and keep the manuscript statement that
the code is available on request until acceptance.

## Archiving with a DOI

Connect the GitHub repository to Zenodo (zenodo.org, GitHub integration), then publish a GitHub release. Zenodo
reads `.zenodo.json` and assigns a DOI, which can replace "available on request" in the data availability
statement at the proof stage.
