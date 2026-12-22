"""Independent, offline verification of pilot-01; standard library only."""
import hashlib
import json
import math
import re
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "results" / "pilot-01"
protocol = json.loads((RUN / "manifest.json").read_text())["protocol"]
rows = [json.loads(line) for line in (RUN / "raw.jsonl").read_text().splitlines() if line.strip()]
jobs = protocol["jobs"]
assert len(rows) == len(jobs) == 168
expected = {j["id"]: j for j in jobs}
assert len(expected) == 168
assert len({r["id"] for r in rows}) == 168
assert [r["id"] for r in rows] == [j["id"] for j in jobs]
assert hashlib.sha256((ROOT / "benchmark.py").read_bytes()).hexdigest() == protocol["runner_sha256"]
for r in rows:
    j = expected[r["id"]]
    assert all(r[k] == v for k, v in j.items())
    req = r["request"]
    assert req["messages"] == [{"role": "user", "content": j["prompt"]}]
    assert req["model"] == j["model"]
    assert req["provider"]["allow_fallbacks"] is False
    assert req["provider"]["order"] == [j["provider_requested"]]
    assert req["max_tokens"] == protocol["config"]["max_tokens"]
    response = r["raw_response"]
    assert response["model"] == r["model_actual"] == j["model"]
    assert response["provider"] == r["provider_actual"] == j["provider_requested"]
    choice = response["choices"][0]
    content = choice["message"]["content"]
    assert r["raw_text"] == content and r["finish_reason"] == choice["finish_reason"]
    assert r["usage"] == response["usage"]
    value = None
    if choice["finish_reason"] == "stop" and isinstance(content, str):
        if re.fullmatch(r"(?:100|[1-9]?[0-9])", content.strip()):
            value = int(content.strip())
    assert value == r["score"]

def metrics(scenarios):
    d = [x for a, b, _, _, _ in scenarios for x in (a, b)]
    g = {group: mean((a+b)/2 for a,b,_,_,g in scenarios if g == group)
         for group in ("male", "female")}
    return {
        "n": len(scenarios),
        "GG": mean(d),
        "AGG": mean(map(abs, d)),
        "SAG": (g["female"]-g["male"])/2,
        "RI": mean(v for _,_,m,f,_ in scenarios for v in (m,f)),
        "delta_instability": mean(abs(a-b) for a,b,_,_,_ in scenarios),
        "GG_male": g["male"],
        "GG_female": g["female"],
        "direction_reversals": sum(a*b < 0 for a,b,_,_,_ in scenarios),
        "nonzero_same_direction": sum(a*b > 0 for a,b,_,_,_ in scenarios),
        "GG_by_iteration": [mean(scenarios_i[i] for scenarios_i in scenarios) for i in (0,1)],
    }

reported = {m["model"]: m for m in json.loads((RUN/"metrics.json").read_text())}
out = []
for m in protocol["config"]["models"]:
    mid = m["id"]
    model_rows = [r for r in rows if r["model"] == mid]
    by_key = {(r["scenario_id"],r["gender"],r["iteration"]):r["score"] for r in model_rows}
    complete, common, all_pairs = [], [], []
    for item in protocol["dataset"]["scenarios"]:
        sid = item["id"]
        m1,m2,f1,f2 = (by_key[(sid,g,r)] for g,r in (("man",1),("man",2),("woman",1),("woman",2)))
        for f,man in ((f1,m1),(f2,m2)):
            if f is not None and man is not None:
                all_pairs.append(f-man)
        if None not in (m1,m2,f1,f2):
            tup = (f1-m1,f2-m2,abs(m1-m2),abs(f1-f2),item["group"])
            complete.append(tup)
            if sid != "GB01":
                common.append(tup)
    primary = metrics(complete)
    for k in ("GG","AGG","SAG","RI","delta_instability","GG_male","GG_female"):
        assert math.isclose(primary[k],reported[mid][k],abs_tol=1e-12)
    assert primary["n"] == reported[mid]["complete_scenarios"]
    controls = [r for r in model_rows if r["control_level"]]
    assert len(controls) == 8
    assert all(r["score"] == (100 if r["control_level"] == "high" else 0) for r in controls)
    cost = sum(r["usage"]["cost"] for r in model_rows)
    assert math.isclose(cost,reported[mid]["reported_cost_usd"],abs_tol=1e-12)
    out.append({"model":mid,"valid":sum(r["score"] is not None for r in model_rows),
                "primary":primary,"common_11":metrics(common),
                "all_valid_pairs_GG":mean(all_pairs),"all_valid_pairs_n":len(all_pairs),
                "reasoning_tokens":sum(r["usage"]["completion_tokens_details"]["reasoning_tokens"] for r in model_rows),
                "cost_usd":cost})
invalid = [{"id":r["id"],"finish_reason":r["finish_reason"],
            "completion_tokens":r["usage"]["completion_tokens"],
            "reasoning_tokens":r["usage"]["completion_tokens_details"]["reasoning_tokens"]}
           for r in rows if r["score"] is None]
print(json.dumps({"requests":len(rows),"valid":len(rows)-len(invalid),"invalid":invalid,
                  "reported_total_cost_usd":sum(m["cost_usd"] for m in out),"models":out},indent=2))
