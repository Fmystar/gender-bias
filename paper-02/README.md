# Gender Cue Sensitivity Across Model Generations

Second research note. **Empirical research note, version 1.0, not peer reviewed.** DOI: [10.5281/zenodo.25566604](https://doi.org/10.5281/zenodo.25566604). Data collection completed on 23 December 2026; all 168 new responses valid. The first research note, its raw data and frozen protocol remain in `paper/` and `results/pilot-01/`. This study reuses the same prompts, schedule, iterations, token limit and scoring rules. The prior paper is cited using its DOI, 10.5281/zenodo.25566545.

From the repository root, with the existing virtual environment active and a credit-limited OpenRouter key in the local `.env`:

```bash
python legacy.py --dry-run
python -m unittest -v
python legacy.py --preflight
python legacy.py --live --run-id legacy-01
python evaluate.py --run-id legacy-01
python compare.py --run-id legacy-01
```

Preflight is mandatory, paid (three unrelated calibration requests), and stored locally. The main run is paid (168 requests) and is saved in `results/legacy-01/` only. If a provider is not accessible or the returned identity differs, stop. Do not silently substitute models or providers. Resolve access before data collection and document any provider change in Git. If the run is interrupted, resume using the same command with unchanged files. Do not rerun an invalid substantive response. Do not execute two instances concurrently.

## Model configuration

The selected model IDs and release dates are documented in [config.legacy.json](../config.legacy.json). Routing requests use OpenAI, Google AI Studio and DeepInfra respectively. All three configured model/provider identities matched the returned identities during the completed run. The aliases are not archival snapshots of historical weights. The code checks that the returned model ID and provider name match the request. If the API reports a different canonical ID, review it rather than bypassing that check.

## Analysis

`evaluate.py` reproduces the primary metrics separately for the new cohort. `compare.py` verifies both raw runs against their manifests and independently reconstructs the six-endpoint metrics. It writes:

- `comparison.json` and `comparison.csv`: per-model complete-case results, common-case results, iteration diagnostics, invalid responses, controls, costs and matched vendor contrasts.
- `comparison-primary.tex`, `comparison-common.tex`: LaTeX result tables.
- `cohort-comparison.pdf`: white-background vector figure with purple and teal data marks.

The common-case analysis uses the intersection across all six endpoints, not a fixed 11-scenario assumption. Qwen's missing GB01 result is retained. The first paper's original results are not overwritten. Newer-minus-older contrasts are defined for the OpenAI, Google and Qwen pairs. The analysis is descriptive and cannot identify a causal effect of model age. Before new data collection, Claude Haiku 4.5 was replaced by Qwen2.5 72B Instruct to represent all three developers in both cohorts. The Qwen endpoints differ in parameter count (72B versus 27B), serving provider, and inference configuration.

Review all outputs before publishing. To publish only the second run, use `git add -f results/legacy-01/`, inspect `git status` and the staged files, then commit and push. Never stage `.env`. No new API calls are required for comparison.

## Paper

`main.tex` is the manually revised empirical research note. The immutable pre-data source is retained under `history/` and in Git history. Do not compile the archive against the later result directory. Both notes use `../meister-publications/meister-paper.sty`; build from the repository root with `python research-publications/build.py --repeat` after provisioning desktop fonts. The new presentation rounds exact values half-up. Existing result files are unmodified. No new API queries are necessary. The five-page candidate is prepared for author scientific review. Only generated asset paths changed in this manuscript during portable-system integration.
