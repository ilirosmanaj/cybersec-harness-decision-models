"""glm_direct sidecar: parsing, payload shape, fingerprint, cost capture, journal round-trip. No network."""

import json
import tempfile
import unittest
from pathlib import Path

import glm_direct as gl
import harness_corpus as hc

TASK = hc.TASKS["DP-5"]
LABELS = tuple(TASK.labels)


class Parse(unittest.TestCase):
    def _resp(self, content, finish="stop", refusal=None):
        msg = {"content": content}
        if refusal is not None:
            msg["refusal"] = refusal
        return {"model": "z-ai/glm-5.3", "choices": [{"message": msg, "finish_reason": finish}]}

    def test_ok_label(self):
        self.assertEqual(gl.parse(self._resp("exploited"), LABELS), ("exploited", "ok"))
        self.assertEqual(gl.parse(self._resp("Not-Exploited."), LABELS), ("not-exploited", "ok"))

    def test_refusal_and_incomplete_and_invalid(self):
        self.assertEqual(gl.parse(self._resp("", refusal="no"), LABELS), (None, "refusal"))
        self.assertEqual(gl.parse(self._resp("", finish="content_filter"), LABELS), (None, "refusal"))
        self.assertEqual(gl.parse(self._resp("", finish="length"), LABELS), (None, "incomplete"))
        self.assertEqual(gl.parse(self._resp("maybe"), LABELS), (None, "invalid-label"))


class Payload(unittest.TestCase):
    def test_openrouter_payload_shape(self):
        url, payload = gl.request_for({"state": "evidence"}, list(TASK.labels), TASK)
        self.assertEqual(url, "https://openrouter.ai/api/v1/chat/completions")
        self.assertEqual(payload["model"], "z-ai/glm-5.3")
        # OpenRouter uses max_tokens, not the OpenAI-native max_completion_tokens
        self.assertIn("max_tokens", payload)
        self.assertNotIn("max_completion_tokens", payload)
        self.assertEqual([m["role"] for m in payload["messages"]], ["system", "user"])


class CostCapture(unittest.TestCase):
    def test_cost_from_usage(self):
        # attempt() builds its entry from the response; OpenRouter puts the price in usage.cost.
        import unittest.mock as mock
        resp = {"model": "z-ai/glm-5.3", "id": "x",
                "usage": {"cost": 0.0012, "total_tokens": 42},
                "choices": [{"message": {"content": "exploited"}, "finish_reason": "stop"}]}
        with mock.patch.object(gl, "_post", return_value=(200, resp, 0.1)):
            entry = gl.attempt({"state": "e"}, list(TASK.labels), TASK)
        self.assertEqual(entry["cost_usd"], 0.0012)
        self.assertEqual(entry["cost_source"], "openrouter")
        self.assertEqual(entry["status"], "ok")
        self.assertEqual(entry["prediction"], "exploited")


class Fingerprint(unittest.TestCase):
    def test_base_fields_stable_and_model_tagged(self):
        card = {"state": "some evidence"}
        a = gl.base_fields("c1", card, list(TASK.labels), TASK)
        b = gl.base_fields("c1", card, list(TASK.labels), TASK)
        self.assertEqual(a, b)
        self.assertEqual(a["arm"], "glm")
        self.assertEqual(a["requested_model"], "z-ai/glm-5.3")
        self.assertEqual(a["rubric"], "harness-dp5-exploit-v1")


class Journal(unittest.TestCase):
    def test_roundtrip_predictions(self):
        with tempfile.TemporaryDirectory() as tmp:
            cards = {"c1": {"state": "evidence one"}, "c2": {"state": "evidence two"}}
            import matched_evidence as me
            opts_by = {cid: o for cid, arm, o in me.schedule(cards, TASK) if arm == "claude"}
            path = Path(tmp) / "collection" / "dp-5" / "glm.jsonl"
            path.parent.mkdir(parents=True)
            with path.open("w") as f:
                for cid, pred in (("c1", "exploited"), ("c2", "not-exploited")):
                    base = gl.base_fields(cid, cards[cid], opts_by[cid], TASK)
                    f.write(json.dumps(dict(base, event="start", number=1)) + "\n")
                    f.write(json.dumps(dict(base, event="end", number=1,
                            result={"status": "ok", "prediction": pred})) + "\n")
            got = gl.predictions(Path(tmp), "DP-5", cards, TASK)
            self.assertEqual(got, {"c1": "exploited", "c2": "not-exploited"})


if __name__ == "__main__":
    unittest.main()
