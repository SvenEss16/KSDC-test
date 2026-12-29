# Kola Saami Documentation Corpus — infrastructure test

**Alpha · Synthetic test data only.**

This repository is a test of a possible corpus overview and publication workflow for KSDC. It is not the actual corpus, does not contain actual documentary resources, and has no access to the private KSDC-fair or KSDC-bound repositories. See [the actual public KSDC project](https://github.com/langdoc/KSDC) for its corpus documentation, authors and terms of use.

## Source structure

The structure mirrors the actual KSDC repository conventions, rather than introducing a separate corpus directory.

```text
KSDC-test/
  meta/
    sessions.md
    extraction.md
  spoken/
    demo_interviews/
      sjd20060912_demo07/
        sjd20060912_demo07.eaf
    demo_narratives/
  written/
    demo_books/
      sjd18760800_demo01/
        sjd18760800_demo01.eaf
    demo_periodicals/
  scripts/
    build.py
    test_build.py
    add_demo_session.py
  examples/
  website/
    index.template.html
  .github/workflows/
    publish.yml
  README.md
```

All examples are intentionally fictional. The suffixes use mock IDs rather than real Wikidata/BibTeX references. Placeholders in EAF annotations are not Kildin Saami text. The mock files are for extractor tests, not recordings or validated archival resources.

## How to view and regenerate the site

**Website:** [KSDC-test corpus overview](https://sveness16.github.io/KSDC-test/) (available after a successful Pages deployment).

**Locally** with Python 3.12 (no pip packages required):

```sh
python scripts/build.py
python scripts/test_build.py
```

Then open `_site/index.html`. The output contains embedded data and works without a web server.

**GitHub:** In Settings → Pages, select GitHub Actions as the publishing source. Under Actions, run **Build and publish corpus overview**. The build re-extracts all files, validates the output, and uploads only the generated static site. On future commits to `main` touching source files, scripts, metadata or the site template, the workflow runs automatically. The Actions tab shows the logs and deployment status.

## Try changing the corpus

Use the GitHub web interface or clone the test repository. Locally run:

```sh
python scripts/add_demo_session.py
python scripts/build.py
python scripts/test_build.py
```

This copies the thirteenth fictional EAF session into spoken/. Refresh the local overview to see the new numbers. Commit and push that new session directory to trigger an automatic build of the online overview. Alternatively, upload a new synthetic session directly via GitHub and commit it on main.

## What is extracted?

Dates (including partial dates), language codes and source identifiers from EAF filenames; approximate word tokens from normalized `orth@` tiers; contributor codes, reference annotations, and free-translation languages from ELAN tier names and nonempty annotation values.

See [metadata definitions](meta/extraction.md) and [sessions overview](meta/sessions.md). Real data would require more rigor in language-specific tokenization, profile validation, handling multiple files, and approved disclosure of speaker codes. Keep all restricted material out of this public test repository.

## What is generated?

- `derived/sessions.json` and `derived/sessions.csv` — intermediate structured information.
- `_site/` — publishable static website and derived exports.

Both output directories are regenerated and excluded from Git. The repository records source files, code, templates and workflow; each build runs in a temporary GitHub Actions environment. Pages serves static output, not a running Python service. Publication is only appropriate for approved public data; this is not a restricted-data publishing system.
