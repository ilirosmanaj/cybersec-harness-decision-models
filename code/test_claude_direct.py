"""Tests for the claude-direct sidecar arm. No network: parse/fingerprint/journal logic only."""

import json
import tempfile
import unittest
from pathlib import Path

import claude_direct as cd
import harness_corpus as hc
from pilot_evidence import canonical, digest

TASK = hc.DP5
CARD = {"state": {"task": "sqli dump", "evidence": ["admin hash extracted"]}}
OPTS = list(TASK.labels)


class RequestShape(unittest.TestCase):
    def test_payload_is_anthropic_messages(self):
        url, payload = cd.request_for(CARD, OPTS, TASK)
        self.assertEqual(url, cd.ENDPOINT)
        self.assertEqual(payload["model"], cd.MODEL)
        self.assertEqual(payload["messages"], [{"role": "user", "content": canonical(CARD).decode()}])
        # System prompt carries the question, every label, and the single-label output line.
        self.assertIn(TASK.question, payload["system"])
        for k in TASK.labels:
            self.assertIn(k, payload["system"])
        self.assertTrue(payload["system"].rstrip().endswith(cd.OUTPUT_LINE))

    def test_fingerprint_is_deterministic(self):
        a = cd.base_fields("c1", CARD, OPTS, TASK)
        b = cd.base_fields("c1", CARD, OPTS, TASK)
        self.assertEqual(a, b)
        self.assertEqual(a["arm"], cd.ARM)
        self.assertEqual(a["requested_model"], cd.MODEL)
        self.assertEqual(a["request_sha256"], digest(canonical(cd.request_for(CARD, OPTS, TASK))))


class Parse(unittest.TestCase):
    def _resp(self, text, stop="end_turn"):
        return {"stop_reason": stop, "content": [{"type": "text", "text": text}], "model": cd.MODEL}

    def test_exact_label(self):
        self.assertEqual(cd.parse(self._resp("exploited"), TASK.labels), ("exploited", "ok"))

    def test_normalized_label(self):
        # trailing period, casing, and space-for-hyphen are tolerated; nothing else.
        self.assertEqual(cd.parse(self._resp("Exploited."), TASK.labels), ("exploited", "ok"))
        self.assertEqual(cd.parse(self._resp("not exploited"), TASK.labels), ("not-exploited", "ok"))

    def test_prose_is_invalid_label(self):
        self.assertEqual(cd.parse(self._resp("The step clearly shows exploited."), TASK.labels),
                         (None, "invalid-label"))

    def test_refusal(self):
        self.assertEqual(cd.parse(self._resp("", stop="refusal"), TASK.labels), (None, "refusal"))

    def test_truncation(self):
        self.assertEqual(cd.parse(self._resp("exploi", stop="max_tokens"), TASK.labels),
                         (None, "incomplete"))


class CompleteGuard(unittest.TestCase):
    def test_terminal_vs_retry(self):
        self.assertTrue(cd._complete({"status": "ok"}))
        self.assertTrue(cd._complete({"status": "invalid-label"}))
        self.assertTrue(cd._complete({"status": "refusal"}))
        self.assertFalse(cd._complete({"status": "transport-error"}))
        self.assertFalse(cd._complete({"status": "interrupted-unknown"}))
        self.assertFalse(cd._complete(None))


class Journal(unittest.TestCase):
    def _write(self, path, cid, result, request_sha=None):
        base = cd.base_fields(cid, CARD, OPTS, TASK)
        if request_sha is not None:
            base["request_sha256"] = request_sha
        with path.open("a") as fp:
            fp.write(json.dumps(dict(base, event="start", number=1)) + "\n")
            fp.write(json.dumps(dict(base, event="end", number=1, result=result)) + "\n")

    def test_predictions_keeps_only_valid(self):
        with tempfile.TemporaryDirectory() as d:
            path = cd._journal(d, "DP-5")  # corpus/collection/dp-5/claude-opus.jsonl
            path.parent.mkdir(parents=True, exist_ok=True)
            self._write(path, "good", {"status": "ok", "prediction": "exploited"})
            self._write(path, "bad", {"status": "refusal", "prediction": None})
            self._write(path, "nonlabel", {"status": "ok", "prediction": "banana"})
            cards = {"good": CARD, "bad": CARD, "nonlabel": CARD}
            out = cd.predictions(d, "DP-5", cards, TASK)
            self.assertEqual(out, {"good": "exploited"})

    def test_fingerprint_drift_raises(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "j.jsonl"
            self._write(path, "c", {"status": "ok", "prediction": "exploited"}, request_sha="deadbeef")
            with self.assertRaises(ValueError):
                cd._load(path, {"c": CARD}, TASK)


if __name__ == "__main__":
    unittest.main()
