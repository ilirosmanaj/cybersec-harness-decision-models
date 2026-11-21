"""Offline checks for the matched documentary experiment and analysis."""

import contextlib
import csv
import io
import json
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import matched_evidence as experiment
from matched_inventory import provenance, screen, validate_holdout
from matched_report import measured, paired_interval, quality_section, verified_receipts
from matched_review import packet, references
from pilot_evidence import canonical, digest, frozen_rows
from pilot_evidence import cards as source_views

CARDS = {
    "A": {"criterion": "Document a count.", "observations": ["The count is two."]},
    "B": {"criterion": "Document a date.", "observations": []},
}


class Matched(unittest.TestCase):
    def test_identical_cards_and_option_order(self):
        schedule = experiment.schedule(CARDS)
        self.assertEqual(len(schedule), len(CARDS) * len(experiment.ARMS))
        for cid, body in CARDS.items():
            entries = [(a, opts) for c, a, opts in schedule if c == cid and a != "constant"]
            self.assertEqual(len({tuple(opts) for _, opts in entries}), 1)
            for arm, opts in entries:
                _, req = experiment.request_for(arm, body, opts)
                if arm == "openai":
                    text = req["input"]
                    choices = [v["value"] for v in req["questions"][0]["choices"]]
                elif arm == "claude":
                    text = req["messages"][1]["content"]
                    choices = [
                        line.split(":")[0] for line in req["messages"][0]["content"].splitlines()[1:]
                    ]
                    self.assertEqual(req["provider"], {"only": ["anthropic"], "allow_fallbacks": False})
                else:
                    text = req["state"]["evidence"]
                    choices = list(req["questions"]["q"]["criteria"])
                self.assertEqual(choices, opts)
                self.assertEqual(text.encode(), canonical(body))

    def test_source_anchors(self):
        cards = experiment.read_cards(experiment.DATA / "cards.jsonl", experiment.PILOT_HASH)
        rows = [r for r in frozen_rows() if r["dp"] == "DP-5"]
        views = source_views(rows)
        sources = provenance(experiment.DATA / "provenance.jsonl", cards)
        self.assertCountEqual(
            [r["instance_id"] for r in rows], [r["source_instance"] for r in sources.values()]
        )
        for cid, p in sources.items():
            orig = views[p["source_instance"], "fuller"]
            self.assertEqual(p["source_card_sha256"], digest(canonical(orig)))
            mapping = p["observations_to_source_fields"]
            self.assertEqual(len(mapping), len(cards[cid]["observations"]))
            self.assertCountEqual([i for group in mapping for i in group], list(orig["evidence"]))
        with self.assertRaises(ValueError):
            validate_holdout(experiment.DATA / "provenance.jsonl", cards)

    def test_parser_and_money(self):
        def chat(text, finish):
            return {"choices": [{"message": {"content": text}, "finish_reason": finish}]}

        self.assertEqual(
            experiment.parse("claude", chat(" supports\n", "stop")), ("supports", None, "ok")
        )
        self.assertEqual(experiment.parse("claude", chat("Supports.", "stop"))[-1], "invalid-label")
        self.assertEqual(experiment.parse("claude", chat("", "content_filter"))[-1], "refusal")
        self.assertEqual(
            experiment.parse("openai", {"answers": [{"choice": "supports", "probabilities": [{}]}]}),
            ("supports", None, "ok"),
        )
        amount, source = experiment.cost(
            "openai",
            {
                "input_tokens": 100,
                "input_tokens_details": {"cached_tokens": 20, "cache_write_tokens": 10},
            },
        )
        self.assertAlmostEqual(amount, (70 * 0.10 + 20 * 0.01 + 10 * 0.125) / 1e6)
        self.assertEqual(source, "list-price estimate")
        self.assertEqual(experiment.cost("claude", {}), (None, "unavailable"))
        self.assertEqual(experiment.cost("jev", {"cost": 0}), (0, "provider-reported"))

    def test_recovery_and_retry(self):
        with (
            TemporaryDirectory() as tmp,
            patch.dict(os.environ, {"OPENAI_API_KEY": "test", "OPENROUTER_API_KEY_FALLBACK": "test"}),
        ):
            cards = {"A": CARDS["A"]}
            path = Path(tmp) / "calls"
            seen = []

            def response(arm, body, opts, task):
                seen.append(arm)
                if arm == "openai" and seen.count(arm) == 1:
                    return {
                        "status": "transport-error",
                        "cost_usd": None,
                        "latency_s": 0.5,
                        "prediction": None,
                    }
                return {
                    "status": "ok",
                    "cost_usd": 0.01,
                    "cost_source": "provider-reported",
                    "latency_s": 0.2,
                    "prediction": "supports",
                }

            with path.open("w") as fp:
                opts = next(o for c, arm, o in experiment.schedule(cards) if arm == "jev")
                experiment.append(
                    fp,
                    dict(experiment.base_fields("A", "jev", cards["A"], opts), event="start", number=1),
                )
            with (
                patch.object(experiment, "attempt", response),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                experiment.collect(path, cards)
                first = path.read_bytes()
                experiment.collect(path, cards)
            self.assertEqual(first, path.read_bytes())
            self.assertEqual(seen.count("openai"), 2)
            self.assertNotIn("jev", seen)
            history = experiment.load_journal(path, cards)
            metrics = measured(history, {})
            self.assertIsNone(metrics["A", "openai"]["cost"])
            self.assertAlmostEqual(metrics["A", "openai"]["time"], 0.7)
            self.assertEqual(metrics["A", "openai"]["known_cost"], 0.01)
            self.assertEqual(metrics["A", "jev"]["status"], "interrupted-unknown")

    def test_overlap(self):
        def row(run, source, content):
            return {"run": run, "source_instance": source, "card_sha256": content}

        p = {"A": row("dev", "old", "seen")}
        c = {
            k: row(*v)
            for k, v in {
                "A": ("new", "old", "alternate"),
                "B": ("new", "newer", "other"),
                "C": ("fresh", "second", "seen"),
                "D": ("fresh", "third", "unique"),
                "E": ("fresh", "fourth", "unique"),
            }.items()
        }
        self.assertEqual(
            list(screen(p, c).values()),
            [
                "pilot episode",
                "run linked to pilot episode",
                "pilot content",
                "eligible",
                "duplicate content",
            ],
        )

    def test_blind_reviews_and_scoring(self):
        with TemporaryDirectory() as tmp:

            def sheet(filename, name, labels):
                path = Path(tmp) / filename
                packet(CARDS, path)
                with path.open(newline="") as fp:
                    rows = list(csv.DictReader(fp))
                for row in rows:
                    label = labels.get(row["case_id"])
                    if label:
                        row.update(
                            reviewer=name, assessment=label, reason="Observation 1 or missing reading."
                        )
                with path.open("w", newline="") as fp:
                    w = csv.DictWriter(fp, fieldnames=rows[0])
                    w.writeheader()
                    w.writerows(rows)
                return path

            a = sheet("a", "First", {"A": "supports", "B": "insufficient"})
            b = sheet("b", "Second", {"A": "supports", "B": "unresolved"})
            arb = sheet("c", "Third", {"B": "insufficient"})
            self.assertEqual(references(CARDS, [a, b]), ({"A": "supports"}, 2, 1, 0))
            actual = references(CARDS, [a, b], arb)
            self.assertEqual(actual, ({"A": "supports", "B": "insufficient"}, 2, 1, 1))
            with self.assertRaises(ValueError):
                references(CARDS, [a, a])
            wrong = Path(tmp) / "wrong"
            wrong.write_text(a.read_text().replace("Document a count.", "Document a total."))
            with self.assertRaises(ValueError):
                references(CARDS, [wrong, b])
            outcomes = {
                (c, arm): {"choice": None if arm == "claude" else "supports"}
                for c in CARDS
                for arm in experiment.ARMS
            }
            sections = "\n".join(quality_section(actual, outcomes, {"A": "r", "B": "s"}, 2))
            self.assertIn("| claude | 0/2 | 0/1", sections)
            self.assertIn("| openai | 1/2 | 1/1", sections)
            self.assertIn("openai — B", sections)
        point, ci, loo = paired_interval({"a": 1, "b": 1, "c": -1}, {"a": "r", "b": "r", "c": "s"})
        self.assertAlmostEqual(point, 1 / 3)
        self.assertEqual(loo, (-1, 1))
        self.assertEqual(ci, (-1, 1))

    def test_receipts(self):
        history = {
            ("A", "claude"): [{"request_id": "1", "cost_usd": None, "latency_s": 1, "status": "refusal"}]
        }
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "receipts"
            row = {
                "case_id": "A",
                "arm": "claude",
                "number": 1,
                "request_id": "1",
                "http": 200,
                "total_cost": 0,
            }
            p.write_text(json.dumps(row))
            self.assertEqual(measured(history, verified_receipts(p, history))["A", "claude"]["cost"], 0)
            p.write_text(json.dumps(dict(row, request_id="wrong")))
            with self.assertRaises(ValueError):
                verified_receipts(p, history)


if __name__ == "__main__":
    unittest.main()
