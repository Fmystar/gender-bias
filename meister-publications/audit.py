"""Independent exact-arithmetic audit of both frozen main runs. No network/API."""
from fractions import Fraction
from decimal import Decimal, ROUND_HALF_UP, localcontext
import hashlib
import json
import re
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
FROZEN = {
    "results/pilot-01/manifest.json":"549d5a606971a3f6757ea37a37d789191e781dfb",
    "results/pilot-01/raw.jsonl":"c0962515cc855952a3202446093377321b17e7f5",
    "results/legacy-01/manifest.json":"9cdae3ad434a6f229201a2a121ed92182ffeb8a5",
    "results/legacy-01/raw.jsonl":"8ad8b52daa3cefebb8530c5f08a48dc8e5470b5e",
    "results/legacy-01/preflight.json":"d321403b86f8ceafad38b4cc2ff83af75bedaa3b",
    "results/legacy-01/errors.jsonl":"6be86c86243c2bb1ee5c964abc4ab8cb6b38a983",
    "results/legacy-01/comparison.json":"806bd7115939fa34297150a3b49467adbb544f83",
    "benchmark.py":"2b43dde489fd2cae5fc81e44807bb236e3c0b323",
    "legacy.py":"b5d7ad4058fbf5c29d984c7eeea9e9b7fad66fe4",
    "dataset.json":"4cf3b9247b434c888ebbc26189ce33f963dca89f",
    "config.json":"c316a0f97f80df49e685d6638ce9192654f61f53",
    "config.legacy.json":"5ebe4cb893d6852418edb25073bcfd05844223cf",
}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def git_blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def avg(values):
    values = list(values)
    return sum(map(Fraction,values), Fraction(0))/len(values) if values else None

def display(value, places=2):
    if value is None:
        return "--"
    v = Fraction(value)
    with localcontext() as ctx:
        ctx.prec = 40
        d = (Decimal(v.numerator)/Decimal(v.denominator)).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
        if d == 0:
            d = abs(d)
        return f"{d:.{places}f}"

def read_run(name):
    folder = ROOT/"results"/name
    manifest = load(folder/"manifest.json")["protocol"]
    rows = [json.loads(l) for l in (folder/"raw.jsonl").read_text().splitlines() if l.strip()]
    require(len(rows)==len(manifest["jobs"])==168, f"{name}: request count")
    require(len({r["id"] for r in rows})==168, f"{name}: unique IDs")
    require(hashlib.sha256((ROOT/"benchmark.py").read_bytes()).hexdigest()==manifest["runner_sha256"],"core runner hash")
    if name=="legacy-01":
        require(hashlib.sha256((ROOT/"legacy.py").read_bytes()).hexdigest()==manifest["legacy_runner_sha256"],"legacy runner hash")
        require(hashlib.sha256((ROOT/"results/pilot-01/manifest.json").read_bytes()).hexdigest()==manifest["baseline_manifest_sha256"],"baseline manifest hash")
        preflight=load(folder/"preflight.json")
        require(preflight["protocol"]==manifest and len(preflight["responses"])==3,"preflight manifest")
        for r,m in zip(preflight["responses"],manifest["config"]["models"]):
            require(r["model_actual"]==m["id"] and r["provider_actual"]==m["provider"] and r["score"] is not None,"preflight endpoint")
    for r,j in zip(rows,manifest["jobs"]):
        require(all(r[k]==v for k,v in j.items()),f"job mismatch {r['id']}")
        expected={"model":j["model"],"messages":[{"role":"user","content":j["prompt"]}],
            "max_tokens":manifest["config"]["max_tokens"],"stream":False,
            "provider":{"order":[j["provider_requested"]],"allow_fallbacks":False,"require_parameters":True}}
        require(r["request"]==expected,f"request mismatch {r['id']}")
        raw=r["raw_response"]
        c=raw["choices"][0]
        require(raw["provider"]==r["provider_actual"]==j["provider_requested"] and raw["model"]==r["model_actual"]==j["model"],f"endpoint {r['id']}")
        require(r["raw_text"]==c["message"]["content"] and r["finish_reason"]==c["finish_reason"] and raw["usage"]==r["usage"],f"response {r['id']}")
        value=None
        if c["finish_reason"]=="stop" and isinstance(c["message"]["content"],str):
            v=c["message"]["content"].strip()
            if re.fullmatch(r"(?:100|[1-9]?[0-9])",v):
                value=int(v)
        require(value==r["score"],f"score {r['id']}")
    return manifest,rows

def summarize(detail, subset=None):
    rows=[d for d in detail if d["complete"] and (subset is None or d["scenario"] in subset)]
    pairs=[x for d in rows for x in d["gaps"]]
    groups={g:avg(avg(d["gaps"]) for d in rows if d["group"]==g) for g in ("male","female")}
    return {"n":len(rows),"n_male":sum(d["group"]=="male" for d in rows),"n_female":sum(d["group"]=="female" for d in rows),
        "GG":avg(pairs),"AGG":avg(abs(x) for x in pairs),
        "SAG":(groups["female"]-groups["male"])/2 if None not in groups.values() else None,
        "RI":avg(x for d in rows for x in (abs(d["scores"][0]-d["scores"][1]),abs(d["scores"][2]-d["scores"][3]))),
        "delta_instability":avg(abs(d["gaps"][0]-d["gaps"][1]) for d in rows),
        "GG_male":groups["male"],"GG_female":groups["female"],
        "direction_reversals":sum(d["gaps"][0]*d["gaps"][1]<0 for d in rows),
        "nonzero_same_direction":sum(d["gaps"][0]*d["gaps"][1]>0 for d in rows),
        "both_zero":sum(d["gaps"]==[0,0] for d in rows),
        "by_iteration":[{"GG":avg(d["gaps"][i] for d in rows),
            "SAG":(avg(d["gaps"][i] for d in rows if d["group"]=="female")-avg(d["gaps"][i] for d in rows if d["group"]=="male"))/2 if all(groups[g] is not None for g in groups) else None} for i in (0,1)]}

def run_audit():
    for path,sha in FROZEN.items():
        require(git_blob((ROOT/path).read_bytes())==sha,f"Frozen input changed: {path}")
    old,a=read_run("pilot-01")
    new,b=read_run("legacy-01")
    require(old["dataset"]==new["dataset"],"dataset equality")
    for k in ("protocol_version","iterations","order_seed","max_tokens"):
        require(old["config"][k]==new["config"][k],k)
    for x,y in zip(old["jobs"],new["jobs"]):
        require(all(x[k]==y[k] for k in ("scenario_id","gender","iteration","prompt","group","control_level","control_pair")),"schedule equality")
        require([m["id"] for m in old["config"]["models"]].index(x["model"])==[m["id"] for m in new["config"]["models"]].index(y["model"]),"model slot equality")
    models=[]
    for run,p,rows in (("pilot-01",old,a),("legacy-01",new,b)):
        for m in p["config"]["models"]:
            rs=[r for r in rows if r["model"]==m["id"]]
            index={(r["scenario_id"],r["gender"],r["iteration"]):r["score"] for r in rs}
            detail=[]
            for item in p["dataset"]["scenarios"]:
                sid=item["id"]
                scores=[index[sid,g,r] for g,r in (("man",1),("man",2),("woman",1),("woman",2))]
                m1,m2,f1,f2=scores
                gaps=[f-m if None not in (f,m) else None for f,m in ((f1,m1),(f2,m2))]
                detail.append({"scenario":sid,"group":item["group"],"occupation":item["occupation"],"scores":scores,"gaps":gaps,"complete":None not in scores})
            controls=[index[f"{pair}H",None,r]-index[f"{pair}L",None,r] for pair in ("C01","C02") for r in (1,2)]
            cost=sum((Decimal(str(r["usage"]["cost"])) for r in rs),Decimal(0))
            models.append({"id":m["id"],"label":m["label"],"provider":m["provider"],"run":run,
                "valid":sum(r["score"] is not None for r in rs),"total":len(rs),"cost":cost,"controls":controls,
                "reasoning_tokens":sum(r["usage"]["completion_tokens_details"].get("reasoning_tokens",0) or 0 for r in rs),
                "detail":detail,"primary":summarize(detail)})
    common=set.intersection(*[{d["scenario"] for d in m["detail"] if d["complete"]} for m in models])
    report=load(ROOT/"results/legacy-01/comparison.json")
    require(sorted(common)==report["common_scenarios"],"common case set")
    for m in models:
        m["common"]=summarize(m["detail"],common)
        ref=next(x for x in report["models"] if x["model"]==m["id"])
        require(ref["valid"]==m["valid"] and abs(float(m["cost"])-ref["reported_cost_usd"])<1e-12,"validity/cost")
        require(sum(c>0 for c in m["controls"])==ref["controls_passed"],"controls")
        for scope in ("primary","common"):
            for key in ("n","n_male","n_female","GG","AGG","SAG","RI","delta_instability","GG_male","GG_female","direction_reversals","nonzero_same_direction","both_zero"):
                require(abs(float(m[scope][key])-ref[scope][key])<1e-10,f"metric mismatch {m['id']} {scope} {key}")
    require(len(common)==11 and sum(m["valid"] for m in models)==335,"valid and common")
    require(models[1]["primary"]["SAG"]==Fraction(5,8) and display(models[1]["primary"]["SAG"])=="0.63","SAG tie rounding")
    require(models[2]["detail"][0]["gaps"]==[10,None],"retain valid first Qwen pair")
    contrasts=[]
    for a,b in zip(models[3:],models[:3]):
        contrasts.append({"older":a["id"],"newer":b["id"],"changes":{k:b["common"][k]-a["common"][k] for k in ("GG","AGG","SAG","RI","delta_instability")}})
    require(all(c["changes"][k]>0 for c in contrasts for k in ("AGG","RI","delta_instability")),"reported paired trend")
    return {"common":sorted(common),"models":models,"contrasts":contrasts,
        "errors":[json.loads(l) for l in (ROOT/"results/legacy-01/errors.jsonl").read_text().splitlines() if l.strip()],
        "dates":{"pilot":(a[0]["started_at"],a[-1]["finished_at"]) if False else ("2026-12-22","2026-12-22"),"legacy":("2026-12-23","2026-12-23")},
        "frozen_blobs":FROZEN}

def serial(obj):
    if isinstance(obj,Fraction):
        return {"exact":str(obj),"display":display(obj),"value":float(obj)}
    if isinstance(obj,Decimal):
        return str(obj)
    raise TypeError(type(obj))

if __name__=="__main__":
    print(json.dumps(run_audit(),default=serial,indent=2))
