# Review changes and comparison

Base research commit: b457de32f07c5ef39d36f9f409c098411e532011.
Design reference: private MEISTER main/dd7d330d46dd025a317bab7cda347f0d78e7f9a5. The public package contains only the requested derivative rules and approved logo already present in the research repository. The website and its infrastructure were not changed.

| Element | Prior research layout | Version 1.0.0 |
|---|---|---|
| Page | A4 white, 10 pt, tight leading, 18 mm margins | A4 white, 11 pt class, 1.08 leading, 19 mm horizontal margins, 8 mm gutter |
| Type | Charter, Helvetica, Computer Modern, mixed figure fonts | Inter, Source Serif 4, IBM Plex Mono, Latin Modern Math |
| Heading | Per-manuscript title block | Shared metadata and title block |
| Tables | Right-aligned numbers, Python binary floating-point formatting | Booktabs/siunitx, exact rational values, half-up display rounding |
| Figures | TikZ paired gaps / separate Matplotlib summary | Shared Matplotlib style and raw-data-derived vector figures, 8.5–10 pt labels, cohort hatch |
| Status | Paper 02 still pre-data while including result files | Explicit Research Note with independently reviewed results; historical protocol retained separately |
| Brand | Horizontal SVG and print PDF | Canonical SVG from approved design ref, same geometry, local generated print derivative |
| Reproducibility | Per-paper builds | Explicit font provisioning, offline build, logs, input verification and review artifacts |

The exact Gemini 3.5 Flash primary SAG is 5/8 = 0.625. The historical table formatted it as 0.62 (Python round-to-even). The first paper displayed 0.63. New presentation uses half-up 0.63 consistently. No old result file is edited. All raw data, manifests and existing runners remain unchanged.

Paper 01 retains its scientific text apart from presentation, the scope clarification that no additional requests were made as part of pilot-01, and replacing figure/table source with verified derived assets. Paper 02 is manually rewritten as a completed empirical analysis of the already collected observations. Its historical pre-data source is retained verbatim; source and PDF metadata identify the new note as a design review draft. Date denotes manuscript date, not a claim of publication. No new model requests.
