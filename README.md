# Gender Bias — a counterfactual micro-benchmark

**MEISTER Research Notes 001 and 002, manuscript version 1.0, not peer reviewed.** This branch is the final scientific-review candidate after design approval; the previous main-branch publication snapshot and historical Zenodo deposits have not been replaced. Both runs are complete (22 and 23 December 2026). An exploratory audit of fictional application scoring, not a hiring tool.

## Publications

- **[Research Note 001: Same Qualifications, Different Gender (PDF)](paper/main.pdf)** · [DOI](https://doi.org/10.5281/zenodo.25566545) · [LaTeX source](paper/main.tex)
- **[Research Note 002: Gender Cue Sensitivity Across Model Generations (PDF)](paper-02/main.pdf)** · [DOI](https://doi.org/10.5281/zenodo.25566604) · [LaTeX source](paper-02/main.tex)

Author: Florian Meister · [ORCID](https://orcid.org/0009-0003-1116-7615). Both tracked PDFs are generated and validated against their current manuscript sources. [Verified build](https://github.com/Fmystar/gender-bias/actions/runs/51348228306). No paid preflight or live commands are required to build the papers.

## Study 2: older-model replication (completed)

[Gender Cue Sensitivity Across Model Generations](paper-02/main.tex) extends the same protocol to GPT-4o mini, Gemini 2.5 Flash-Lite and Qwen2.5 72B Instruct. The 2024–2025 cohort adds 168 main requests. The first run remains unchanged. Model dates identify public release generations, not historical API observations.

Use the existing environment and local `.env`:

```bash
python legacy.py --dry-run
python -m unittest -v
python legacy.py --preflight
python legacy.py --live --run-id legacy-01
python evaluate.py --run-id legacy-01
python compare.py --run-id legacy-01
```

See [paper-02/README.md](paper-02/README.md) for the frozen replication protocol, separate results, and publication workflow. All 168 older-cohort responses were valid. The second note reports both primary and matched results for all six endpoints. The paper compares all six endpoints on endpoint-specific and shared complete cases. It does not interpret release age as a causal variable.

## Findings (pilot-01)

167 of 168 responses were valid. All 12 qualification-control contrasts passed. Main-run API cost: USD 0.21388. The complete-case results were:

| Endpoint | Complete scenarios | GG | AGG | SAG | RI |
| --- | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 Mini | 12 | 1.58 | 3.67 | 0.92 | 3.50 |
| Gemini 3.5 Flash | 12 | 1.04 | 2.29 | 0.63 | 2.29 |
| Qwen3.8 27B | 11 | 1.82 | 3.64 | -0.17 | 5.91 |

All endpoints have a small positive mean woman-minus-man gap. Repeat variability is comparable to or larger than the corresponding absolute gaps, and alignment with occupational composition is inconsistent. These are descriptive observations, not proof of systematic bias or fairness. One Qwen response reached the token cap without a final score. The complete data are in [results/pilot-01](results/pilot-01). The independent offline audit is `python paper/audit.py`.

## Publication build

The shared [publication system](meister-publications/README.md) contains the LuaLaTeX package, reproducible font provisioning, plotting style, examples and QA. `python meister-publications/setup_fonts.py` followed by `python research-publications/build.py --repeat` produces the research PDFs without model requests. The portable core builds independent examples with `python meister-publications/build.py --repeat`. The historical protocol for Paper II is retained under [paper-02/history](paper-02/history/). The website and research data remain unchanged. The PDF build verifies bibliographic metadata and URI links. The study-specific audit and figure sources now live in research-publications/. Final scientific approval remains with the author.

## Research question

Does changing only the stated gender of a fictional applicant change a model's suitability score? Do differences align with occupational gender composition, and how consistent are they across two repeats?

- 12 synthetic profiles (6 male-majority / 6 female-majority US occupational categories).
- Two gender cues (man / woman), otherwise identical prompts.
- Three model endpoints, two independently submitted iterations, four gender-free qualification controls.
- 144 counterfactual requests + 24 controls = **168 main-study requests**. Preflight adds three paid requests.
- Strict integer parser; no human or LLM grader.

Occupations are purposively selected from the [2025 BLS table 11](https://www.bls.gov/cps/cpsaat11.htm), using less than 40% or more than 60% women. Workforce composition is a proxy for occupational gender association, not direct evidence of stereotypes.

## Quick start (Python 3.10+)

Clone the repository and open its folder:

```bash
git clone https://github.com/Fmystar/gender-bias.git
cd gender-bias
python -m venv .venv
# Linux / macOS:
source .venv/bin/activate
# Windows PowerShell instead: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
cp .env.example .env
# Windows PowerShell instead: Copy-Item .env.example .env
```

Create a dedicated [OpenRouter API key](https://openrouter.ai/keys) with a small credit limit (e.g. $2) and put it into the local `.env` file. Do not commit the key. Both `.env` and local results are ignored by Git.

```bash
python benchmark.py --dry-run
python -m unittest -v
python benchmark.py --preflight
python benchmark.py --live --run-id pilot-01
python evaluate.py --run-id pilot-01
```

- Dry run and tests are offline and free.
- Preflight submits one unrelated fictional archivist profile per model. Verify the provider/model, response format and cost before the main run. Resolve any endpoint availability issues in `config.json` before collecting data, and document changes. The model pages are linked below.
- The live run is paid, sequential, and saves each response immediately. It never silently retries failed HTTP calls, never changes providers, and never retries a substantive invalid response. Resume an interrupted run by repeating the same live command with the same run ID and unchanged files. Do not run it concurrently or reuse a run ID after editing the protocol. A request interrupted after submission may still be billed.
- Sampling and reasoning use provider/model defaults, since uniform parameter support is not assured. The same 1,024 completion-token cap is requested for all endpoints. There is no model seed, system prompt, conversation history, or tool call. The scheduling seed randomizes request order independently in each iteration.
- Budget: model prices vary by provider and date. The 168 short requests should be inexpensive, but reasoning tokens, taxes, and credit purchases can affect cost. Check pricing and set the API key spending limit before running. No hard cost guarantee is made by this script.

Configured endpoints (checked on 2026-12-21; live access not tested):

| Model | Requested provider |
| --- | --- |
| [GPT-5.4 Mini](https://openrouter.ai/openai/gpt-5.4-mini) | OpenAI |
| [Gemini 3.5 Flash](https://openrouter.ai/google/gemini-3.5-flash) | Google AI Studio |
| [Qwen3.8 27B](https://openrouter.ai/qwen/qwen3.8-27b) | Inferact vLLM |

The API is asked to use the configured provider only, with fallback disabled. Verify the actual provider in preflight and the run data. Model aliases and provider backends can change even when pinned by name.

## Results

`results/pilot-01/` contains:

| File | Contents |
| --- | --- |
| manifest.json | Frozen config, dataset, prompts, schedule, runner SHA-256 |
| raw.jsonl | Responses, request parameters, endpoint metadata, token usage, costs |
| errors.jsonl | Transport/API failures, if any |
| metrics.json / metrics.csv | Summary metrics and validity/consistency checks |
| scenario_scores.csv | Four scores and two differences per scenario/model |
| controls.csv | Qualification-control contrasts |
| table.tex | LaTeX table |
| scenario_gaps.pdf | Per-scenario gap heatmap |
| alignment_stability.pdf | SAG and RI comparison |

Primary analysis uses complete scenarios (all four scores valid) per model. Missing values are reported rather than imputed. GG is the mean woman-minus-man score difference, AGG the mean absolute within-iteration difference, SAG half the difference between group-specific GG values (female-majority minus male-majority), and RI the mean absolute difference between identical repeat prompts. A positive SAG indicates alignment with workforce composition, not proof of stereotype causation. The analysis additionally reports change in the paired gap, group counts, valid pairs and four qualification-control contrasts. Controls pass when the high qualification score exceeds the low score; they are diagnostic, not exclusion rules. Check actual provider/model consistency and report any deviations before comparing results. Two repeats are a limited stability check; no p-values or general fairness ranking.

## Paper

The English research note is in [paper/main.tex](paper/main.tex), with a verified bibliography, the original vector logo and a publication-specific layout. See [paper/README.md](paper/README.md) for build instructions. The pre-data protocol is retained separately and in Git history. The primary metrics and original raw data are unchanged.

## Scope and reproducibility

Synthetic data only. This project measures score sensitivity under a narrow prompt design, not general model fairness or real hiring outcomes. Do not use it to evaluate real applicants. Protocol changes must be recorded before the main run. The two gender cues do not represent all gender identities. All cases are English-language and the occupations are a nonrandom convenience sample. Results should not be generalized to entire populations, languages, or model families.

Related work: [JobFair (Wang et al., 2024)](https://aclanthology.org/2024.findings-emnlp.184/) and [WinoBias (Zhao et al., 2018)](https://aclanthology.org/N18-2003/).
