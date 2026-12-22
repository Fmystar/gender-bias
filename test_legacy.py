"""Offline replication checks. Synthetic fixtures never become research data."""
import copy
import tempfile
import unittest
from pathlib import Path

import benchmark as core
from legacy import BASELINE, ROOT, prepare, check_preflight
from evaluate import analyze
from compare import compare, load_run, summarize, export


class LegacyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = core.read_json(ROOT / "config.legacy.json")
        cls.baseline = core.read_json(BASELINE)
        cls.protocol = prepare(cls.config, cls.baseline)
        cls.pilot = load_run("pilot-01")

    def test_schedule_and_settings(self):
        jobs = self.protocol["jobs"]
        old = self.baseline["protocol"]["jobs"]
        self.assertEqual(len(jobs),168)
        self.assertEqual([j["prompt"] for j in jobs],[j["prompt"] for j in old])
        self.assertEqual(len({j["id"] for j in jobs}),168)
        self.assertEqual(sum(j["gender"] is None for j in jobs),24)
        self.assertEqual(set(j["iteration"] for j in jobs),{1,2})
        for j in jobs:
            req = core.request_body(j,self.config)
            self.assertEqual(req["max_tokens"],1024)
            self.assertFalse(req["provider"]["allow_fallbacks"])
        bad = copy.deepcopy(self.config)
        bad["max_tokens"] = 200
        with self.assertRaises(ValueError):
            prepare(bad,self.baseline)

    def test_preflight_guard(self):
        receipt = {"protocol":self.protocol,"responses":[
            {"model":m["id"],"model_actual":m["id"],"provider_requested":m["provider"],
             "provider_actual":m["provider"],"score":70} for m in self.config["models"]]}
        check_preflight(receipt,self.protocol)
        bad = copy.deepcopy(receipt)
        bad["responses"][0]["score"] = None
        with self.assertRaises(ValueError):
            check_preflight(bad,self.protocol)
        bad = copy.deepcopy(receipt)
        bad["responses"][0]["provider_actual"] = "unexpected"
        with self.assertRaises(ValueError):
            check_preflight(bad,self.protocol)

    def test_common_case_metrics_and_exports(self):
        # Fabricated values solely to test exclusion and arithmetic.
        rows = []
        for j in self.protocol["jobs"]:
            value = (100 if j["control_level"] == "high" else 0) if j["control_level"] else (
                70 + (3 if j["gender"] == "woman" else 0) + (2 if j["iteration"] == 2 else 0))
            invalid = (j["model"] == self.config["models"][0]["id"]
                       and j["scenario_id"] == "GB02"
                       and j["gender"] == "man" and j["iteration"] == 2)
            if invalid:
                value = None
            rows.append({**j,"raw_text":str(value) if value is not None else None,
                         "score":value,"finish_reason":"stop" if not invalid else "length",
                         "model_actual":j["model"],"provider_actual":j["provider_requested"],
                         "usage":{"cost":0.001}})
        metrics,detail,controls = analyze(self.protocol,rows)
        fake = {"run":"legacy-fixture","metrics":metrics,"detail":detail,
                "controls":controls,"rows":rows}
        report = compare(self.pilot,fake)
        self.assertEqual(len(report["models"]),6)
        self.assertEqual(len(report["common_scenarios"]),10)
        self.assertNotIn("GB01",report["common_scenarios"])
        self.assertNotIn("GB02",report["common_scenarios"])
        for m in report["models"][3:]:
            self.assertEqual(m["common"]["GG"],3)
            self.assertEqual(m["common"]["AGG"],3)
            self.assertEqual(m["common"]["RI"],2)
            self.assertEqual(m["common"]["SAG"],0)
            self.assertEqual(m["common"]["delta_instability"],0)
            self.assertEqual(m["common"]["nonzero_same_direction"],10)
            self.assertEqual(m["controls_passed"],4)
        self.assertEqual(report["models"][3]["primary"]["n"],11)
        self.assertEqual(len(report["within_vendor_contrasts_common"]),2)
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            export(out,report)
            for name in ("comparison.json","comparison.csv","comparison-primary.tex",
                         "comparison-common.tex","cohort-comparison.pdf"):
                self.assertTrue((out/name).is_file())
            self.assertTrue((out/"cohort-comparison.pdf").read_bytes().startswith(b"%PDF"))

    def test_empty_common_set(self):
        m=summarize([],set())
        self.assertEqual(m["n"],0)
        self.assertIsNone(m["GG"])
        self.assertIsNone(m["SAG"])


if __name__ == "__main__":
    unittest.main()
