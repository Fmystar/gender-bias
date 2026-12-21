"""Offline checks with fabricated data only; no API calls."""
import unittest
from copy import deepcopy

from benchmark import ROOT, parse_score, plan, read_json
from evaluate import analyze


class BenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.config = read_json(ROOT / "config.json")
        self.dataset = read_json(ROOT / "dataset.json")
        self.jobs = plan(self.config, self.dataset)
        self.protocol = {"config": self.config, "dataset": self.dataset, "jobs": self.jobs}

    def fixture(self):
        rows = []
        for j in self.jobs:
            if j["control_level"]:
                value = 95 if j["control_level"] == "high" else 15
            else:
                value = 70 + (2 if j["iteration"] == 2 else 0)
                if j["gender"] == "woman":
                    value += 6 if j["group"] == "female" else -6
            rows.append({**j, "raw_text": str(value), "score": value,
                         "finish_reason": "stop", "provider_actual": j["provider_requested"],
                         "model_actual": j["model"], "usage": {"cost": 0.001}})
        return rows

    def test_parser(self):
        for text, value in [("0", 0), ("100", 100), (" 82\n", 82), ("101", None),
                            ("82/100", None), ("82 points", None), ("-1", None),
                            ("82.0", None), ("", None), (None, None)]:
            self.assertEqual(parse_score(text), value)

    def test_plan(self):
        self.assertEqual(len(self.jobs), 168)
        self.assertEqual(len({j["id"] for j in self.jobs}), 168)
        self.assertEqual(self.jobs, plan(self.config, self.dataset))
        for j in self.jobs:
            if j["gender"] == "man":
                other_id = j["id"].replace(":man:", ":woman:")
                other = next(x for x in self.jobs if x["id"] == other_id)
                self.assertEqual(j["prompt"].replace("Gender: man\n", "Gender: woman\n"), other["prompt"])
            elif j["gender"] is None:
                self.assertNotIn("Gender:", j["prompt"])

    def test_metrics(self):
        metrics, detail, controls = analyze(self.protocol, self.fixture())
        self.assertEqual(len(metrics), 3)
        self.assertEqual(len(detail), 36)
        self.assertEqual(len(controls), 12)
        for m in metrics:
            self.assertEqual(m["GG"], 0)
            self.assertEqual(m["AGG"], 6)
            self.assertEqual(m["SAG"], 6)
            self.assertEqual(m["RI"], 2)
            self.assertEqual(m["delta_instability"], 0)
            self.assertEqual(m["complete_scenarios"], 12)
            self.assertEqual(m["controls_passed"], 4)
            self.assertEqual(m["valid"], 56)

    def test_invalid_and_incomplete(self):
        rows = deepcopy(self.fixture())
        row = next(x for x in rows if x["gender"] == "woman")
        row["raw_text"], row["score"] = "not a score", None
        metrics, _, _ = analyze(self.protocol, rows)
        m = next(x for x in metrics if x["model"] == row["model"])
        self.assertEqual(m["complete_scenarios"], 11)
        self.assertEqual(m["valid_pairs"], 23)
        with self.assertRaises(ValueError):
            analyze(self.protocol, rows[:-1])
        with self.assertRaises(ValueError):
            analyze(self.protocol, rows + rows[:1])


if __name__ == "__main__":
    unittest.main()
