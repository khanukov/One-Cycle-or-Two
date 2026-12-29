# Reproduction and release

This repository contains the manuscript by Dmitry Khanukov, its LaTeX source and submission archive, and twenty-four finite Python suites with reference logs.

## Local checks

Use Python 3.10+ with assertions enabled. The reference logs were produced with CPython 3.12.16. The default test command uses only the standard library. The two separate quantum suites require NumPy (tested with 2.3.5). For the document build, install pdfLaTeX, Latin Modern, the AMS packages, microtype, hyperref, graphicx, xcolor, pdfinfo and pdftotext. On Ubuntu the dependencies can be installed with the following commands.

~~~sh
sudo apt-get update
sudo apt-get install make python3 texlive-latex-base texlive-latex-recommended texlive-fonts-recommended lmodern poppler-utils
make verify
~~~

| Target | What it checks |
|---|---|
| make check | SHA-256 manifest, source ZIP, metadata consistency, bibliography keys and local README links |
| make test | Sixteen current, one auxiliary and five historical suites compared to the tracked logs. See [coverage](checks/COVERAGE.md). |
| make paper | Three passes of pdfLaTeX for each variant in a temporary directory, author metadata and agreement of the body text |
| make verify | All three steps above, also run by GitHub Actions |
| make quantum | Optional floating-point checks of quantum inequalities against the reference log, run separately from CI |

The named paper is [paper/One-Cycle-or-Two.pdf](paper/One-Cycle-or-Two.pdf). The build reads [the source archive](paper/One-Cycle-or-Two-arXiv.zip) and [the review wrapper](paper/blind.tex). It writes build/main.pdf and build/blind.pdf. The review copy omits the byline and author metadata. Citations and repository links may still identify the author.

The reference build uses SOURCE_DATE_EPOCH=1798502400 and TeX Live 2025/dev on Debian. Different TeX installations can change line breaks, page counts and binary PDF hashes. The checksum manifest covers the committed files. Recompiled PDFs are tested separately.

## Local formal checks

Install Lean 4.19.0 through Elan and run the following from the repository root.

~~~sh
elan toolchain install "$(cat lean/lean-toolchain)"
make lean
~~~

The local checks need only the Lean standard library. The workflow runs them separately from **make verify**. It prints the axiom dependencies and fails on a compilation error or a placeholder proof. See [the coverage map](checks/COVERAGE.md) for the scope. To run the optional numerical checks, install NumPy and use **make quantum**.

## Release v1.0.0

The [release notes](RELEASE_NOTES.md) describe this version. The verification workflow checks pushes to main and pull requests. A maintainer can request a draft by choosing the draft input on a manual run on main or ending a push commit message on main with [draft v1.0.0]. The draft job runs only after successful verification. It targets the verified commit on main and attaches One-Cycle-or-Two.pdf, One-Cycle-or-Two-arXiv.zip, cite-this-work.bib and SHA256SUMS. The release checksum file covers the three attached documents. The repository manifest covers all tracked inputs except itself.

A new draft request updates an existing draft only when its assets and notes match the previous target commit. The script stops on a published release or unexpected manual edits. It downloads the resulting files and compares them byte for byte. Publishing is a separate maintainer action.

## Zenodo records

[Software v1.0.0](https://doi.org/10.5281/zenodo.25761199) archives the tagged repository under MIT. The root [.zenodo.json](.zenodo.json) describes GitHub software releases. The release assets and their checksums remain fixed.

For the separate preprint, use a new Zenodo upload with the [named release PDF](https://github.com/khanukov/One-Cycle-or-Two/releases/download/v1.0.0/One-Cycle-or-Two.pdf) as its only file. The [form fields](metadata/Zenodo-preprint.txt) and [deposit metadata](metadata/Zenodo-preprint.json) describe the same submission under CC BY 4.0. Request a new DOI. Under Related works, select **Is supplemented by** and enter the software DOI with resource type **Software**.

Once Zenodo publishes the preprint, use its DOI in the preferred citation in [CITATION.cff](CITATION.cff), the manuscript [BibTeX entry](paper/cite-this-work.bib) and the README. Keep the archive DOI on the software citation.
