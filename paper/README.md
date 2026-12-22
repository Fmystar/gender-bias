# Same Qualifications, Different Gender

A counterfactual audit of gender cues in language model scoring. Florian Meister, 22 December 2026.

The three-page English research note is in `main.tex`. The paper uses an A4 two-column MEISTER publication layout with Charter body text, numerical IEEE references and a vector logo. The shared `meister-style.tex` specifies a pure white page, monochrome typography, color only in figures, a single author website link and the MEISTER lockup on every page. The second paper in `../paper-02/` reuses it. `assets/meister-logo-horizontal.pdf` is a vector conversion of the supplied SVG in the publication ink color (#191a1c).

## Build

A TeX Live installation with Charter, Helvetica, TikZ, IEEEtran.bst and the packages listed in main.tex is required.

```bash
cd paper
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

The bibliography can also be generated using pdflatex, bibtex (or bibtex8), then pdflatex twice.

## Evidence

The paper reports the completed pilot-01 run; the raw data and frozen manifest are in [../results/pilot-01](../results/pilot-01). No new API calls are needed to reproduce the analysis.

The initial protocol is retained in `protocol-v1.tex` with its original bibliography in `protocol-v1-references.bib`. The frozen run manifest and the original pre-run Git history are authoritative for the protocol; the final paper adds clearly identified post-run sensitivity analyses. Run `python paper/audit.py` from the repository root to verify the raw responses independently and reproduce the supplemental calculations.

This is an exploratory independent research note, not a peer-reviewed publication or an operational hiring tool. The AI-assisted draft is subject to author review.
