# Quality assurance / Review report
Date: 23 December 2026. Design review only, no publication approval.

## Verified build
- Build input commit: `675ead6201cff713a604258d809f4eee24c8be8d`.
- [Publication review build #13](https://github.com/Fmystar/gender-bias/actions/runs/51326471983), success. [Build artifact](https://github.com/Fmystar/gender-bias/actions/runs/51326471983/artifacts/17660097687).
- [Offline checks #41](https://github.com/Fmystar/gender-bias/actions/runs/51326471881), success: unit tests, both dry runs and both result audits.
- Main compared with base `b457de32f07c5ef39d36f9f409c098411e532011`: identical. Private design repository was read at the requested commit; no writes to it. No model calls, no deployment, release or merge. Frozen data, original runners and original protocol unchanged.
- LuaHBTeX 1.22.0 / TeX Live 2025, latexmk 4.87, Matplotlib 3.10.8, NumPy 2.2.6, CairoSVG 2.8.2. The font setup verified pinned official archives Inter 4.1, Source Serif 4.005 and IBM Plex Mono 2.5.0. Original licenses retained locally by setup. Latin Modern Math is provided by TeX Live. No fallback used. No font files distributed.
- During development, missing siunitx (TeX Live science), and a Lua font cache problem with different relative paths, were corrected. The build uses the same absolute font root and the default writable cache. Final floats were moved near the results section.

## Actual PDF checks
| File | Pages | Two clean builds: binary/text/render identical | Final Underfull hbox | Overfull / missing glyph / undefined reference |
|---|---:|---|---:|---|
| MEISTER-Paper-01.pdf | 5 | Pass | 6 | None reported |
| MEISTER-Paper-02.pdf | 5 | Pass | 1 | None reported |
| MEISTER-Reference.pdf | 2 | Pass | 1 | None reported |
| MEISTER-Reference-Single-Column.pdf | 2 | Pass | 0 | None reported |

All 14 pages rendered in color and grayscale and visually reviewed. Both long titles break between words. First-page hierarchy and repeated headers/footers, A4 white layout, numbering, tables, equations, figure captions, foot of pages and references checked. The final placement groups both comparison tables and figure on Paper 02 page 3, and puts the paired-gap plot on Paper 01 page 3. Text extraction and page-boundary checks found no text outside the page boxes. Font reports show Inter, Source Serif 4, IBM Plex Mono and Latin Modern Math; all used fonts embedded as subsets with Unicode mapping, no Type 3 fonts. Typical body spans measure approximately 10.8–11.0 PDF points; class base 11 pt, titles 25 pt, references and captions nominal 9 pt. Charts use embedded Inter TrueType and vector marks, with labels nominal 8–10 pt at their final print width. Source SVGs retain text.

Link annotations counted by local PDF inspection: Paper 01 22, Paper 02 27, reference two-column 9, single-column 8 (includes internal links). Bibliographic entries and numbering inspected. ACL JobFair, WinoBias, CheckList, BLS occupation table and OpenAI/Google/Qwen release pages reached. Wilson and Caliskan DOI metadata verified through DBLP (https://dblp1.uni-trier.de/rec/conf/aies/WilsonC24.html); the publisher redirected to an anti-bot access-denied page, so automated publisher retrieval was not possible. Internal links and annotations present; future reachability of external URLs cannot be guaranteed.

## Scientific checks
Independent exact rational audit verified 336 scheduled requests, 335 valid responses, 24 positive qualification-control contrasts, 11 common complete scenarios, model/provider identities, matching schedules, and all stored metric values. The one HTTP 429 attempt is separate from the 168 successful replication responses. Raw historical tables were not overwritten. New display rounding is half-up: 5/8 = 0.625 -> 0.63 for Gemini 3.5 Flash primary SAG. Both papers are marked Research Note / Design review draft; Paper 02's original pre-data source and bibliography are archived byte-for-byte, and the empirical manuscript was manually rewritten. No claims of causal model-age effects or general fairness.

## Remaining review points
Paper 01's final page contains only the end of the references and is sparse; the two-column reference example also has a short final page. These are visible review points rather than concealed by reducing the font or margins. Underfull warnings above remain, principally in narrow columns; no clipping/overflow observed in the rendered pages. Paper 02 now has a more balanced last page. Grayscale legibility checked visually, not a formal color-vision-deficiency test or physical print proof. The explicit fallback is documented but not compiled or visually approved in this run. Reproducibility is demonstrated within the same pinned build environment, not claimed across all operating systems or future TeX versions. PDF/A and accessibility were not certified; PDFs are untagged. PDF tool version extraction for pdfinfo was unavailable, but its actual info, links and font/text checks ran successfully.

The CI artifact and supplied source archive contain the new PDFs, generated tables, PDF/SVG figures, data audit, font locks, metadata, logs and before/after PDF snapshots. The local delivery also includes a side-by-side comparison of actual first pages and this report. Historical PDF files tracked in the review branch remain the base snapshots; use the verified artifact/new source bundle for the review. The branch does not publish binaries automatically.

## Bibliographic metadata and tracked PDF update

The later [build 15](https://github.com/Fmystar/gender-bias/actions/runs/51345725863) passed the independent data audit, two reproducibility builds, and explicit checks for the full titles, author, research-note numbers 001/002, version 1.0, review status, keywords, DOI and ORCID custom PDF fields, visible identifiers and URI annotations. It committed the regenerated PDFs to the review branch. Paper 02 links to the DOI of Paper 01. The previous base snapshots are preserved in Git history. DOI and ORCID link targets were verified within the PDFs, not independently resolved at the external services.

## Superseding integration review (23 December 2026)

The preceding sections record the historical review state. Design approval has since been given by the owner; paper-specific scientific approval remains pending. The short fifth page of Paper 01 and short second page of the two-column reference have been eliminated without typography reduction. Current status and build evidence are in [INTEGRATION.md](INTEGRATION.md).
