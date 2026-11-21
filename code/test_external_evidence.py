"""Regression checks for public references, matched inputs and archived scorecards."""

import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import privacy_evidence as study
from matched_evidence import request_for
from pilot_evidence import canonical, digest
from scanner_archive import EXPECTED, TOOLS, reconcile


class ExternalEvidence(unittest.TestCase):
    def test_public_reference_rules(self):
        fields = [
            "Split",
            "Query",
            "Segment",
            "SentID",
            "Folder",
            "QueryID",
            *(f"Ann{i}" for i in range(1, 7)),
        ]
        with tempfile.TemporaryDirectory() as temp:
            file = Path(temp) / "test.tsv"
            with file.open("w", newline="") as out:
                w = csv.writer(out, delimiter="\t")
                w.writerow(fields)
                for i, (sentence, yes, no) in enumerate(
                    [("a", 2, 1), ("A", 3, 0), ("b", 0, 3), ("c", 1, 1), ("d", 2, 0), ("D", 0, 2)]
                ):
                    w.writerow(
                        [
                            "test",
                            "Question",
                            sentence,
                            str(i),
                            "test/policy",
                            "q",
                            *(["Relevant"] * yes + ["Irrelevant"] * no + ["None"] * (6 - yes - no)),
                        ]
                    )
            with (
                patch.object(study, "SOURCE_HASH", digest(file.read_bytes())),
                patch.object(study, "PER_CLASS", 1),
            ):
                refs, cards, info = study.snapshot(file)
            self.assertEqual(info["eligible_by_class"], {"relevant": 1, "irrelevant": 1})
            self.assertEqual(info["excluded_rows"]["unresolved or conflicting duplicate group"], 3)
            self.assertEqual(len(cards), 2)
            self.assertEqual({r["sent_id"] for r in refs}, {"0", "2"})
            for c in cards:
                self.assertEqual(c, digest(canonical(cards[c])))
                _url, payload = request_for("openai", cards[c], list(study.TASK.labels), study.TASK)
                self.assertNotIn("votes", payload["input"])
                self.assertEqual(
                    set(study.TASK.labels), {j["value"] for j in payload["questions"][0]["choices"]}
                )

    def test_published_scorecard_consistency(self):
        files = {EXPECTED: b"test,category,true,3\n"}
        for slug in TOOLS.values():
            files[f"scorecard/Benchmark_v1.2_Scorecard_for_{slug}.csv"] = (
                b"test,category,3,true,false,fail\n"
            )
        expected, votes = reconcile(files)
        self.assertTrue(expected["test"][2])
        self.assertTrue(all(not v["test"] for v in votes.values()))
        key = next(k for k in files if k != EXPECTED)
        files[key] = files[key].replace(b"fail", b"pass")
        with self.assertRaises(ValueError):
            reconcile(files)

    def test_frozen_matched_sample(self):
        refs, cards, info = study.frozen()
        self.assertEqual(len(refs), 512)
        self.assertEqual(
            sum(info["eligible_by_class"].values()) + sum(info["excluded_rows"].values()),
            info["source_rows"],
        )
        for arm in ("openai", "decision-1", "jev", "claude"):
            cid = refs[0]["case_id"]
            _, req = request_for(arm, cards[cid], list(study.TASK.labels), study.TASK)
            if arm == "claude":
                content = req["messages"][1]["content"]
            elif arm == "openai":
                content = req["input"]
            else:
                content = req["state"]["evidence"]
            self.assertEqual(content.encode(), canonical(cards[cid]))


if __name__ == "__main__":
    unittest.main()
