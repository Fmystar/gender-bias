# Final integration / scientific-review candidate

23 December 2026. The owner communicated design approval following the MEISTER Design-Chat review. The manuscripts are version 1.0, not peer reviewed, and prepared for final author scientific approval. No new release or Zenodo upload was made.

- Build input: `ee2309f491865574b7b04c5fb5a71e9555d7166f`; tracked PDF build commit: `1803db210d004daed46200d4ba190dba27067a80`.
- [Build 16](https://github.com/Fmystar/gender-bias/actions/runs/51348228306), [artifact](https://github.com/Fmystar/gender-bias/actions/runs/51348228306/artifacts/17669935520), [offline tests 44](https://github.com/Fmystar/gender-bias/actions/runs/51348228191): passed.
- Original research main: `87008b81926d017a7c6c01ee4e373fa913d7af39`. Frozen data, protocols, original runners and results unchanged. The moved audit is byte-identical. Paper 01 was shortened by 164 whitespace-delimited source tokens with no additions/removals of numeric tokens. Methods, caveats, metrics and sources retained. Paper 02 changed only the generated-asset paths. Original manuscript snapshots are in Git history.
- Private central integration: MEISTER Scientific Publication System 1.0.0, Editorial 1.1.0, Design 1.0.0, Writing 1.0.0, Studio 1.1.0. Private commit `30ba8d6fd627d8d9cb3f306b1f44940402fbac71`; website and infrastructure unchanged. No model requests.
- Official pinned fonts Inter 4.1, Source Serif 4.005, IBM Plex Mono 2.5.0; Latin Modern Math from TeX Live. LuaHBTeX 1.22.0 / TeX Live 2025, latexmk 4.87, Matplotlib 3.10.8, NumPy 2.2.6, CairoSVG 2.8.2. No fallback.
- Isolated package-only build without paper, results or study adapter: English two-column (1 page), English one-column (2 pages), German two-column (1 page), explicit independent document build (1 page). Clean repeat text and render checks passed. German decimal comma, automatic German labels and PDF Lang de-DE confirmed; English Lang en confirmed.

| File | Pages (prior -> current) | Binary / text / render repeat |
|---|---:|---|
| Paper 01 | 5 -> 4 | identical |
| Paper 02 | 5 -> 5 | identical |
| English two-column reference | 2 -> 1 | passed |
| English single-column reference | 2 -> 2 | passed |
| German reference | new -> 1 | passed |

All 13 distinct pages visually inspected in the final color renders. The new Paper 01 and two-column reference have no almost-empty trailing page. Single-column reference retains a second page with the figure and bibliography. No font-size reduction or typography change. PDF metadata (title incl. subtitle, author, research-note number, version, status, keywords, DOI, ORCID), links and language checked. All font checks passed. Final logs: Paper 01 10 Underfull hbox warnings, Paper 02 1; English two-column reference 1; other examples none. No Overfull boxes or unresolved references/missing glyph warnings reported. No clipping seen. Physical print, accessibility/PDF-A and cross-platform equivalence not certified.

SHA-256:
- Paper 01: `f3371c807a99a8a2738db1db3ad6ec0373f7f51b92aad4e868c24520983fe144`
- Paper 02: `6314254385707d5671b92ce5f44d9522c198c7971f5c6ee97e32505d285f9e9b`

DOI/ORCID link destinations verified in the PDFs; external resolution and Zenodo deposit/version state not independently verified. Do not silently overwrite a previously published record. The previous main branch remains unchanged until author approval.
