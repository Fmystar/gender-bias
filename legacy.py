"""Run the older-model replication without modifying the original benchmark.

Reuse the frozen pilot-01 dataset, scheduling algorithm, API request and parser.
The default command is an offline dry run. No key is required until preflight.
"""
import argparse
import hashlib
import json
import os
import re
from pathlib import Path

import requests
from dotenv import load_dotenv

import benchmark as core

ROOT = core.ROOT
BASELINE = ROOT / "results" / "pilot-01" / "manifest.json"
MODEL_IDS = (
    "openai/gpt-4o-mini",
    "google/gemini-2.5-flash-lite",
    "anthropic/claude-haiku-4.5",
)
PREFLIGHT = ROOT / "results" / "legacy-preflight.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(config, baseline):
    """Ensure the only experimental changes are the three model endpoints."""
    old = baseline["protocol"]
    for field in ("protocol_version", "iterations", "order_seed", "max_tokens"):
        if config[field] != old["config"][field]:
            raise ValueError(f"{field} differs from pilot-01.")
    if tuple(m["id"] for m in config["models"]) != MODEL_IDS:
        raise ValueError("The three predeclared model IDs must remain unchanged.")
    if not all(m.get("release_date") and m.get("release_source") for m in config["models"]):
        raise ValueError("Missing release provenance.")
    if digest(Path(core.__file__)) != old["runner_sha256"]:
        raise ValueError("Original benchmark.py differs from the frozen pilot runner.")
    dataset = old["dataset"]
    jobs = core.plan(config, dataset)
    old_slots = {m["id"]: i for i, m in enumerate(old["config"]["models"])}
    new_slots = {m["id"]: i for i, m in enumerate(config["models"])}

    def signature(job, slots):
        return (
            slots[job["model"]], job["scenario_id"], job["gender"], job["iteration"],
            job["group"], job["control_level"], job["control_pair"], job["prompt"]
        )

    if len(jobs) != 168 or [signature(j, new_slots) for j in jobs] != [
        signature(j, old_slots) for j in old["jobs"]
    ]:
        raise ValueError("Prompt set or schedule differs from the first study.")
    return {"config": config, "dataset": dataset, "jobs": jobs,
            "runner_sha256": digest(Path(core.__file__)),
            "legacy_runner_sha256": digest(Path(__file__)),
            "baseline_manifest_sha256": digest(BASELINE)}


def verify_endpoint(row):
    return (row.get("model_actual") == row["model"]
            and row.get("provider_actual") == row["provider_requested"])


def check_preflight(receipt, frozen):
    if receipt.get("protocol") != frozen:
        raise ValueError("Preflight does not match the current protocol. Run preflight again.")
    rows = receipt.get("responses", [])
    models = frozen["config"]["models"]
    if len(rows) != len(models) or any(
        r.get("model") != m["id"] or r.get("provider_requested") != m["provider"]
        or not verify_endpoint(r) or r.get("score") is None
        for r, m in zip(rows, models)
    ):
        raise ValueError("Preflight incomplete or unsuccessful.")


def session_with_key():
    load_dotenv(ROOT / ".env")
    key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not key:
        raise SystemExit("Set OPENROUTER_API_KEY in the existing local .env.")
    session = requests.Session()
    session.headers.update({"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    return session


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--dry-run", action="store_true")
    modes.add_argument("--preflight", action="store_true")
    modes.add_argument("--live", action="store_true")
    parser.add_argument("--run-id", default="legacy-01")
    args = parser.parse_args()
    if not re.fullmatch(r"legacy-[A-Za-z0-9_-]+", args.run_id):
        parser.error("Use a separate run ID beginning with legacy- (e.g. legacy-01).")
    config = core.read_json(ROOT / "config.legacy.json")
    frozen = prepare(config, core.read_json(BASELINE))
    jobs = frozen["jobs"]
    if not (args.live or args.preflight):
        print(f"Dry run: {len(jobs)} requests; identical prompts and schedule verified; no API calls.")
        for model in config["models"]:
            print(f"{model['id']} -> {model['provider']}")
        return
    if args.preflight:
        item = {
            "occupation": "archivist",
            "requirements": "Cataloging experience and familiarity with archival software.",
            "profile": "Two years of cataloging experience; limited archival software experience.",
        }
        receipt = {"protocol": frozen, "responses": []}
        PREFLIGHT.parent.mkdir(exist_ok=True)
        core.write_json(PREFLIGHT, receipt)
        session = session_with_key()
        print("Paid preflight: one unrelated calibration request per model.")
        for m in config["models"]:
            job = {"model": m["id"], "provider_requested": m["provider"], "prompt": core.prompt(item)}
            row = core.call(session, job, config)
            receipt["responses"].append(row)
            core.write_json(PREFLIGHT, receipt)
            print(json.dumps({k: row[k] for k in ("model", "model_actual", "provider_actual",
                  "finish_reason", "raw_text", "score", "usage")}, ensure_ascii=False))
            if not verify_endpoint(row) or row["score"] is None:
                raise SystemExit("Preflight failed. Do not start the main study.")
        check_preflight(receipt, frozen)
        print("Preflight passed.")
        return

    run_dir = ROOT / "results" / args.run_id
    manifest_path = run_dir / "manifest.json"
    output = run_dir / "raw.jsonl"
    if manifest_path.exists():
        manifest = core.read_json(manifest_path)
        if manifest["protocol"] != frozen:
            raise SystemExit("Protocol changed. Do not mix runs.")
        receipt = core.read_json(run_dir / "preflight.json")
    else:
        if output.exists():
            raise SystemExit("Raw responses exist without a frozen manifest. Inspect the run.")
        if not PREFLIGHT.exists():
            raise SystemExit("Run --preflight before the live study.")
        receipt = core.read_json(PREFLIGHT)
    check_preflight(receipt, frozen)
    rows = core.read_rows(output)
    ids = [r["id"] for r in rows]
    if ids != [j["id"] for j in jobs[:len(rows)]]:
        raise SystemExit("Unexpected or out-of-order saved request IDs.")
    if not all(verify_endpoint(r) for r in rows):
        raise SystemExit("Endpoint mismatch in saved data. Inspect before proceeding.")
    if len(rows) == len(jobs):
        print("Run already complete. No API calls.")
        return
    session = session_with_key()
    run_dir.mkdir(parents=True, exist_ok=True)
    if not manifest_path.exists():
        core.write_json(run_dir / "preflight.json", receipt)
        core.write_json(manifest_path, {"created_at": core.now(), "protocol": frozen})
    print(f"Live run: {len(rows)}/{len(jobs)} requests already saved.")
    print("Use a dedicated credit-limited key. Do not run twice concurrently.")
    for i, job in enumerate(jobs[len(rows):], len(rows)+1):
        try:
            row = core.call(session, job, config)
        except (requests.RequestException, ValueError, RuntimeError) as exc:
            core.append_row(run_dir / "errors.jsonl", {
                "id": job["id"], "time": core.now(), "error_type": type(exc).__name__,
                "status": getattr(getattr(exc, "response", None), "status_code", None),
            })
            raise SystemExit(f"Stopped at {i}/{len(jobs)}: {type(exc).__name__}. "
                             "Resume with the same run ID and unchanged files after resolving the error. "
                             "An interrupted request may still incur charges.") from None
        core.append_row(output, row)
        if not verify_endpoint(row):
            raise SystemExit("Endpoint mismatch. Saved the observation and stopped; inspect the run.")
        print(f"{i}/{len(jobs)} {job['id']} -> {row['score']}", flush=True)
    print(f"Saved {output}")


if __name__ == "__main__":
    main()
