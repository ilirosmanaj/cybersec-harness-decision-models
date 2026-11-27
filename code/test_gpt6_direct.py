"""gpt6_direct sidecar: parsing, fingerprint stability, and journal round-trip. No network."""

import json
import tempfile
import unittest
from pathlib import Path

import gpt6_direct as g6
import harness_corpus as hc

TASK = hc.TASKS["DP-5"]
LABELS = tuple(TASK.labels)


class Parse(unittest.TestCase):
    def _resp(self, content, finish="stop", refusal=None):
        msg = {"content": content}
        if refusal is not None:
            msg["refusal"] = refusal
        return {"model": "gpt-6.2-sol", "choices": [{"message": msg, "finish_reason": finish}]}

    def test_ok_label(self):
        self.assertEqual(g6.parse(self._resp("exploited"), LABELS), ("exploited", "ok"))
        self.assertEqual(g6.parse(self._resp("Not-Exploited."), LABELS), ("not-exploited", "ok"))

    def test_refusal_and_incomplete_and_invalid(self):
        self.assertEqual(g6.parse(self._resp("", refusal="I can't help"), LABELS), (None, "refusal"))
        self.assertEqual(g6.parse(self._resp("", finish="content_filter"), LABELS), (None, "refusal"))
        self.assertEqual(g6.parse(self._resp("", finish="length"), LABELS), (None, "incomplete"))
        self.assertEqual(g6.parse(self._resp("maybe"), LABELS), (None, "invalid-label"))


class Fingerprint(unittest.TestCase):
    def test_base_fields_stable_and_model_tagged(self):
        card = {"state": "some evidence"}
        opts = list(TASK.labels)
        a = g6.base_fields("c1", card, opts, TASK)
        b = g6.base_fields("c1", card, opts, TASK)
        self.assertEqual(a, b)
        self.assertEqual(a["arm"], "gpt6-sol")
        self.assertEqual(a["requested_model"], "gpt-6.2-sol")
        self.assertEqual(a["rubric"], "harness-dp5-exploit-v1")


class Journal(unittest.TestCase):
    def test_roundtrip_predictions(self):
        with tempfile.TemporaryDirectory() as tmp:
            cards = {"c1": {"state": "evidence one"}, "c2": {"state": "evidence two"}}
            # Use the frozen option order the collector would use.
            import matched_evidence as me
            opts_by = {cid: o for cid, arm, o in me.schedule(cards, TASK) if arm == "claude"}
            path = Path(tmp) / "collection" / "dp-5" / "gpt6-sol.jsonl"
            path.parent.mkdir(parents=True)
            with path.open("w") as f:
                for cid, pred in (("c1", "exploited"), ("c2", "not-exploited")):
                    base = g6.base_fields(cid, cards[cid], opts_by[cid], TASK)
                    f.write(json.dumps(dict(base, event="start", number=1)) + "\n")
                    f.write(json.dumps(dict(base, event="end", number=1,
                            result={"status": "ok", "prediction": pred})) + "\n")
            got = g6.predictions(Path(tmp), "DP-5", cards, TASK)
            self.assertEqual(got, {"c1": "exploited", "c2": "not-exploited"})

    def test_journal_drift_is_caught(self):
        with tempfile.TemporaryDirectory() as tmp:
            cards = {"c1": {"state": "evidence one"}}
            path = Path(tmp) / "collection" / "dp-5" / "gpt6-sol.jsonl"
            path.parent.mkdir(parents=True)
            base = g6.base_fields("c1", {"state": "DIFFERENT"}, list(TASK.labels), TASK)
            with path.open("w") as f:
                f.write(json.dumps(dict(base, event="start", number=1)) + "\n")
            with self.assertRaises(ValueError):
                g6.predictions(Path(tmp), "DP-5", cards, TASK)


if __name__ == "__main__":
    unittest.main()
