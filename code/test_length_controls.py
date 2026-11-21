"""Checks on blinding, the known answers, and offline report regeneration."""
from collections import Counter
import re
import unittest

import length_controls
from pilot_evidence import AUDIT, read_lines


class LengthControls(unittest.TestCase):
    def test_paired_cards_and_answer_keys(self):
        cards, keys, order = length_controls.design()
        self.assertEqual(len(order), 36)
        self.assertEqual(set(order), set(keys))
        self.assertEqual(Counter(keys.values()), {"insufficient": 24, "supports": 6, "contradicts": 6})
        for case, condition in order:
            card = cards[case, condition]
            self.assertEqual(set(card), {"criterion", "evidence"})
            fields = {"excerpt"} if condition == "excerpt" else {"excerpt", "entry"}
            self.assertEqual(set(card["evidence"]), fields)
            a, b, limit = re.search(r"stations (\w) and (\w) must each be at most (\d+)", card["criterion"]).groups()
            readings = {}
            for line in card["evidence"].values():
                station, value = re.match(r"Station (\w) recorded (\d+) ", line).groups()
                readings[station] = int(value)
            if {a, b} <= readings.keys():
                label = "supports" if max(readings[a], readings[b]) <= int(limit) else "contradicts"
            else:
                label = "insufficient"
            self.assertEqual(keys[case, condition], label)
            if condition == "relevant":
                placebo = cards[case, "placebo"]
                self.assertEqual(card["criterion"], placebo["criterion"])
                self.assertEqual(card["evidence"]["excerpt"], placebo["evidence"]["excerpt"])
                x, y = card["evidence"]["entry"], placebo["evidence"]["entry"]
                self.assertEqual(len(x), len(y))
                self.assertEqual(sum(i != j for i, j in zip(x, y)), 1)

    def test_saved_report_and_call_order(self):
        cards, keys, order = length_controls.design()
        rows = read_lines(length_controls.RESPONSES)
        text = length_controls.report(rows, cards, keys, order)
        self.assertEqual(text, (AUDIT / "LENGTH-RESULTS.md").read_text())
        with self.assertRaises(ValueError):
            length_controls.report(list(reversed(rows)), cards, keys, order)
        with self.assertRaises(ValueError):
            length_controls.report(rows[:-1], cards, keys, order)


if __name__ == "__main__":
    unittest.main()
