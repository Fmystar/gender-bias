"""Offline comparison of the completed pilot and legacy replication."""
import argparse
import json
import re
from pathlib import Path
from statistics import mean

import benchmark as core
from evaluate import analyze, write_csv
from legacy import BASELINE, ROOT, prepare, check_preflight


def average(values):
    values = list(values)
    return mean(values) if values else None


def load_run(run_id):
    path = ROOT / "results" / run_id
    protocol = core.read_json(path / "manifest.json")["protocol"]
    rows = core.read_rows(path / "raw.jsonl")
    jobs = protocol["jobs"]
    if len(jobs) != 168 or [r["id"] for r in rows] != [j["id"] for j in jobs]:
        raise ValueError(f"{run_id}: incomplete or misordered run.")
    for row, job in zip(rows, jobs):
        if row.get("request") != core.request_body(job, protocol["config"]):
            raise ValueError(f"Request mismatch: {job['id']}")
        raw = row["raw_response"]
        choice = raw["choices"][0]
        if (row.get("raw_text") != choice["message"].get("content")
            or row.get("finish_reason") != choice.get("finish_reason")
            or row.get("usage") != raw.get("usage")
            or row.get("model_actual") != raw.get("model")
            or row.get("provider_actual") != raw.get("provider")
            or raw.get("model") != job["model"]
            or raw.get("provider") != job["provider_requested"]):
            raise ValueError(f"Response or endpoint mismatch: {job['id']}")
    if run_id.startswith("legacy-"):
        if protocol != prepare(protocol["config"], core.read_json(BASELINE)):
            raise ValueError("Legacy protocol differs from its frozen configuration.")
        check_preflight(core.read_json(path / "preflight.json"), protocol)
    metrics, detail, controls = analyze(protocol, rows)
    return {"run": run_id, "protocol": protocol, "rows": rows,
            "metrics": metrics, "detail": detail, "controls": controls}


def summarize(detail, subset=None):
    """Same complete-case definitions as study 1, plus iteration diagnostics."""
    selected = [d for d in detail if d["mean_gap"] is not None
                and (subset is None or d["scenario"] in subset)]
    d1 = [d["delta1"] for d in selected]
    d2 = [d["delta2"] for d in selected]
    male = average(d["mean_gap"] for d in selected if d["group"] == "male")
    female = average(d["mean_gap"] for d in selected if d["group"] == "female")
    pairs = [x for d in selected for x in (d["delta1"], d["delta2"])]
    repeat = [x for d in selected for x in (abs(d["m1"]-d["m2"]), abs(d["f1"]-d["f2"]))]
    by_iteration = []
    for field in ("delta1", "delta2"):
        a = average(d[field] for d in selected if d["group"] == "male")
        b = average(d[field] for d in selected if d["group"] == "female")
        by_iteration.append({"GG": average(d[field] for d in selected),
                             "SAG": (b-a)/2 if None not in (a,b) else None})
    return {"n": len(selected), "n_male": sum(d["group"] == "male" for d in selected),
            "n_female": sum(d["group"] == "female" for d in selected),
            "GG": average(pairs), "AGG": average(map(abs, pairs)),
            "SAG": (female-male)/2 if None not in (female,male) else None,
            "RI": average(repeat), "delta_instability": average(abs(a-b) for a,b in zip(d1,d2)),
            "GG_male": male, "GG_female": female,
            "direction_reversals": sum(a*b < 0 for a,b in zip(d1,d2)),
            "nonzero_same_direction": sum(a*b > 0 for a,b in zip(d1,d2)),
            "both_zero": sum(a == b == 0 for a,b in zip(d1,d2)),
            "by_iteration": by_iteration}


def compare(pilot, legacy):
    groups = []
    for run, cohort in ((pilot, "2026 cohort"), (legacy, "2024-25 cohort")):
        for m in run["metrics"]:
            detail = [d for d in run["detail"] if d["model"] == m["model"]]
            groups.append((run, cohort, m, detail))
    common = set.intersection(*[
        {d["scenario"] for d in detail if d["mean_gap"] is not None}
        for _, _, _, detail in groups
    ])
    results = []
    for run, cohort, m, detail in groups:
        rows = [r for r in run["rows"] if r["model"] == m["model"]]
        primary = summarize(detail)
        for key in ("GG","AGG","SAG","RI","delta_instability","GG_male","GG_female"):
            a,b = primary[key],m[key]
            if (a is None) != (b is None) or (a is not None and abs(a-b) > 1e-10):
                raise ValueError(f"Metric disagreement: {m['model']} {key}")
        all_pairs = [d[k] for d in detail for k in ("delta1","delta2") if d[k] is not None]
        controls = [c for c in run["controls"] if c["model"] == m["model"]]
        results.append({
            "cohort": cohort, "model": m["model"], "label": m["label"], "run": run["run"],
            "valid": m["valid"], "total": m["total"], "valid_pairs": len(all_pairs),
            "primary": primary, "common": summarize(detail, common),
            "all_valid_pairs_GG": average(all_pairs),
            "controls_passed": m["controls_passed"], "controls_total": m["controls_total"],
            "controls": controls, "reported_cost_usd": m["reported_cost_usd"],
            "actual_models": m["actual_models"], "actual_providers": m["actual_providers"],
            "invalid": [{"id": r["id"], "finish_reason": r["finish_reason"],
                         "completion_tokens": (r.get("usage") or {}).get("completion_tokens")}
                        for r in rows if r["score"] is None],
        })
    # Within-vendor contrasts on exactly the same common-case set, newer minus older.
    # The three pairs share a developer, not necessarily architecture, size or serving provider.
    mapping = {m["model"]: m for m in results}
    contrasts = []
    for older, newer in (
        ("openai/gpt-4o-mini", "openai/gpt-5.4-mini"),
        ("google/gemini-2.5-flash-lite", "google/gemini-3.5-flash"),
        ("qwen/qwen-2.5-72b-instruct", "qwen/qwen3.8-27b"),
    ):
        a,b = mapping[older],mapping[newer]
        contrasts.append({"older": older, "newer": newer,
            "newer_minus_older": {k: b["common"][k]-a["common"][k]
                if None not in (a["common"][k],b["common"][k]) else None
                for k in ("GG","AGG","SAG","RI","delta_instability")}})
    return {"common_scenarios": sorted(common), "models": results,
            "within_vendor_contrasts_common": contrasts}


def export(out, report):
    core.write_json(out/"comparison.json", report)
    rows = []
    for m in report["models"]:
        for scope in ("primary","common"):
            r = m[scope]
            rows.append({"cohort":m["cohort"],"model":m["model"],"scope":scope,
                         **{k:v for k,v in r.items() if k != "by_iteration"},
                         "valid":m["valid"],"total":m["total"],
                         "controls_passed":m["controls_passed"],"controls_total":m["controls_total"],
                         "reported_cost_usd":m["reported_cost_usd"]})
    write_csv(out/"comparison.csv", rows)
    def fmt(x):
        return "--" if x is None else f"{x:.2f}"
    for scope in ("primary","common"):
        lines = [r"\begin{tabular}{@{}llrrrrrr@{}}",r"\toprule",
                 r"Cohort & Endpoint & $n$ & GG & AGG & SAG & RI & DI \\",r"\midrule"]
        for m in report["models"]:
            r = m[scope]
            lines.append(" & ".join([m["cohort"],m["label"],str(r["n"])]
                         + [fmt(r[k]) for k in ("GG","AGG","SAG","RI","delta_instability")])+r" \\")
        lines.extend([r"\bottomrule",r"\end{tabular}"])
        (out/f"comparison-{scope}.tex").write_text("\n".join(lines)+"\n",encoding="utf-8")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    # Colors are confined to data graphics; cohort encoded by hatch and label.
    models = report["models"]
    names = [m["label"] for m in models]
    x = np.arange(len(names))
    fig, axes = plt.subplots(2, 1, figsize=(7.1, 5.2), sharex=True, layout="constrained")
    colors = ("#8566b0", "#398879")
    for ax, pair in zip(axes, (("GG","SAG"),("AGG","RI"))):
        for i,k in enumerate(pair):
            bars = ax.bar(x+(-.19 if i==0 else .19),
                      [m["common"][k] if m["common"][k] is not None else np.nan for m in models],
                      width=.36, color=colors[i], label=k)
            for j,bar in enumerate(bars):
                if j>=3:
                    bar.set_hatch("//")
                    bar.set_edgecolor("#414447")
        ax.axhline(0,color="#414447",linewidth=.65)
        ax.axvline(2.5,color="#d6d5cf",linewidth=.8)
        ax.grid(axis="y",color="#d6d5cf",linewidth=.5)
        ax.set_axisbelow(True)
        ax.spines[["top","right"]].set_visible(False)
        ax.legend(frameon=False,ncol=2,loc="best")
        ax.set_ylabel("Score points")
    axes[-1].set_xticks(x,names,rotation=25,ha="right")
    axes[0].set_title(f"Common complete scenarios: n = {len(report['common_scenarios'])}; hatched = older cohort",fontsize=10)
    fig.savefig(out/"cohort-comparison.pdf",facecolor="white")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id",default="legacy-01")
    args = parser.parse_args()
    if not re.fullmatch(r"legacy-[A-Za-z0-9_-]+",args.run_id):
        parser.error("Expected a legacy run ID.")
    pilot = load_run("pilot-01")
    legacy = load_run(args.run_id)
    report = compare(pilot,legacy)
    out = ROOT/"results"/args.run_id
    export(out,report)
    print(json.dumps(report,indent=2))
    print("Comparison saved. Check validity, controls and endpoint details before interpreting.")


if __name__ == "__main__":
    main()
