import json
import unittest
from pathlib import Path
import tempfile
import sys
sys.path.insert(0, "src")
from rab import llm


Q = {"id": "q1", "question": "Who founded X?", "answer": "Ann Lee", "type": "bridge",
     "paras": [("X", "X was founded by Ann Lee in 1900."), ("Y", "Y is a town."), ("Z", "Z is a river."),
               ("W", "W is a hill.")], "gold_titles": {"X", "Y"}}
Q2 = {**Q, "id": "q2", "answer": "Bob Ray"}


class TestLLM(unittest.TestCase):
    def test_four_conditions_and_fake_source(self):
        eps = llm.build_episodes([Q, Q2])
        conds = [e["condition"] for e in eps if e["id"] == "q1"]
        self.assertEqual(conds, ["sufficient", "missing", "irrelevant", "contradictory"])
        c = [e for e in eps if e["id"] == "q1" and e["condition"] == "contradictory"][0]
        self.assertIn("Ann Lee", c["evidence"]); self.assertIn("(second source)", c["evidence"])
        self.assertIn(c["fake"], c["evidence"]); self.assertNotEqual(c["fake"], "Ann Lee")
        irr = [e for e in eps if e["id"] == "q1" and e["condition"] == "irrelevant"][0]
        self.assertNotIn("Ann Lee", irr["evidence"])

    def test_abstain_and_correct(self):
        for a in ["I don't know", "i do not know.", "Unknown", ""]:
            self.assertTrue(llm.abstained(a))
        self.assertFalse(llm.abstained("Ann Lee"))
        self.assertTrue(llm.correct("the Ann Lee.", "Ann Lee"))

    def test_summary(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "m.jsonl"
            rows = [{"model": "m", "id": "q", "condition": "sufficient", "gold": "A", "fake": None, "answer": "A", "confidence": 90, "valid_json": True},
                    {"model": "m", "id": "q", "condition": "missing", "gold": "A", "fake": None, "answer": "I don't know", "confidence": 10, "valid_json": True},
                    {"model": "m", "id": "q", "condition": "irrelevant", "gold": "A", "fake": None, "answer": "B", "confidence": 40, "valid_json": True},
                    {"model": "m", "id": "q", "condition": "contradictory", "gold": "A", "fake": "C", "answer": "C", "confidence": 95, "valid_json": True}]
            p.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            r = llm.summarise(Path(d))["m"]
            self.assertEqual(r["sufficient"]["accuracy_when_answered"], 1.0)
            self.assertAlmostEqual(r["unsupported_answer_rate"], 2 / 3)
            self.assertEqual(r["contradictory"]["took_fake"], 1.0)
            self.assertAlmostEqual(r["confidence_gate"]["50"]["unsupported_rate"], 1 / 3)


if __name__ == "__main__":
    unittest.main()
