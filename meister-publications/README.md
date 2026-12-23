# MEISTER Scientific Publication System 1.0.0

Portable publication system used for the two research notes. The private website and its design repository remain out of scope. Copy this directory into a research project, keep the canonical assets and local build dependencies, and use the example as a starting point. The package is shared by both papers.

## Build

Requirements: Python 3.10+, Matplotlib, CairoSVG, fonttools, LuaLaTeX/latexmk, BibTeX, TeX Live latex-extra, luatex, fonts-recommended, publishers, science (siunitx), Latin Modern, Poppler. Install requirements from requirements-publications.txt. From this directory:

```bash
python setup_fonts.py
python build.py --example-only
```

From the research repository root:

```bash
python meister-publications/setup_fonts.py
python meister-publications/build.py
```

Official Inter 4.1, Source Serif 4.005 and IBM Plex Mono 2.5.0 desktop TTF release archives are pinned by URL and SHA-256. The script retains original OFL notices and per-file hashes locally. It fails on missing, unexpected or modified files. Font binaries are ignored and are not included in distributed source bundles. The PDF embeds subsets as part of the document. No network is needed for subsequent builds. The explicit review fallback is `python build.py --fallback`; it is not the canonical font set. For independent documents set MeisterRoot and add this directory to TEXINPUTS (the script handles both).

`templates/paper.tex` is the general template. `examples/reference.tex` contains clearly labeled illustrative values, a numbered formula, table, code, figure and references. Use the same package and metadata keys for Research Note, Research Protocol, Working Paper and Technical Report. Omit twocolumn for a one-column document.

## Reproducibility

The research build reads the two frozen runs, independently checks raw responses and request identities, recreates plot and table assets under the review package, and compiles the documents. It never calls model APIs. Exact metric values are computed as rational numbers and rounded half-up only in display files. The original analysis output remains untouched. See [qa/REVIEW.md](qa/REVIEW.md) and [qa/CHANGES.md](qa/CHANGES.md) for verified build and change record. The two tracked manuscript PDFs are now synchronized with the verified sources. Run `python meister-publications/audit.py` from the research repository to reproduce the audit.

The build is read-only with respect to the website and research data. All generated files go to `build/` or the two manuscript PDF paths when explicitly copied. The local build never publishes. GitHub Actions validates metadata and synchronizes the two tracked PDFs. No PDF/A or accessibility conformance is claimed.

After design approval only, copy this directory (excluding generated build and local fonts) to the central MEISTER repository and add the reference described in SKILL.md to meister-editorial/SKILL.md. Do not copy raw research data into the portable design module.

## Publication identifiers

Set `number`, `version`, `status`, `doi` and `orcid` in `MeisterSetup` only when applicable. DOI and ORCID are optional, linked in the title block and stored as dedicated PDF information fields. A manuscript with version 1.0 and status `Not peer reviewed` displays `Version 1.0 · Not peer reviewed`. The full PDF title includes the subtitle. The PDF subject is assembled as MEISTER, publication type, optional supplied number, version and review status. The package does not assign identifiers or certify author/peer review.
