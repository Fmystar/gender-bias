# Study-specific publication adapter

This directory contains only the frozen Gender-Bias study audit, figures/tables and build adapter. It is not part of the portable MEISTER publication system. The former mixed implementation is preserved in commit 87008b81926d017a7c6c01ee4e373fa913d7af39. Raw data and original benchmark runners remain untouched.

From the research root:
```bash
python meister-publications/setup_fonts.py
python research-publications/audit.py
python research-publications/build.py --repeat
```
Outputs: `research-publications/build/figures/`, `meister-publications/build/pdf/` and automated QA under `meister-publications/build/qa/`. No model requests. The two manuscripts refer to the adapter's generated assets, not any hidden shared research dependency.

Design approval: MEISTER Scientific Publication System 1.0.0, 23 December 2026. Author scientific approval remains pending. See [final integration QA](qa/INTEGRATION.md). Historical publications are not overwritten on main or Zenodo.
