"""Tests for the harness-corpus derivation and freeze logic.

The corpus turns captured episodes into decision instances with oracle references. These tests cover
the pure derivation — population counts, the manifest hash's determinism and order-independence, the
DP-5 done-detection reference and the DP-2 one-sided reference — on constructed rows, so they need no
live target. The oracle's own attribution is tested in ``test_harness_oracle``.

    PYTHONPATH=code python3 -m unittest test_harness_corpus
"""

import unittest

import harness_corpus as hc


def dp5(case_id, episode, reference):
    return {"case_id": case_id, "dp": "DP-5", "episode": episode, "task_id": "t",
            "reference": reference, "scored": True, "llm_control": "done",
            "card": {"state": f"state-{case_id}"}, "card_sha256": "x"}


def dp2(case_id, episode, scored):
    return {"case_id": case_id, "dp": "DP-2", "episode": episode, "task_id": None,
            "reference": "false" if scored else "indeterminate", "scored": scored,
            "llm_control": "false", "card": {"state": f"state-{case_id}"}, "card_sha256": "y"}


class Tasks(unittest.TestCase):
    def test_both_decision_points_are_fixed_tasks(self):
        self.assertEqual(tuple(hc.DP5.labels), ("exploited", "not-exploited"))
        self.assertEqual(tuple(hc.DP2.labels), ("true", "false"))

    def test_task_versions_are_distinct(self):
        self.assertNotEqual(hc.DP5.version, hc.DP2.version)


class Population(unittest.TestCase):
    def setUp(self):
        self.rows = [
            dp5("a", "ep1", "exploited"), dp5("b", "ep1", "not-exploited"),
            dp5("c", "ep2", "exploited"),
            dp2("d", "ep1", True), dp2("e", "ep2", False),
        ]

    def test_counts_by_decision_point(self):
        info = hc.population(self.rows)
        self.assertEqual(info["instances"], 5)
        self.assertEqual(info["episodes"], ["ep1", "ep2"])
        self.assertEqual(info["by_dp"]["DP-5"]["instances"], 3)
        self.assertEqual(info["by_dp"]["DP-5"]["reference_counts"], {"exploited": 2, "not-exploited": 1})
        self.assertEqual(info["by_dp"]["DP-2"]["scored"], 1)
        self.assertEqual(info["by_dp"]["DP-2"]["unscored"], 1)


class ManifestHash(unittest.TestCase):
    def setUp(self):
        self.rows = [dp5("a", "ep1", "exploited"), dp5("b", "ep1", "not-exploited"), dp2("c", "ep1", True)]

    def test_is_deterministic(self):
        self.assertEqual(hc.manifest_hash(self.rows), hc.manifest_hash(self.rows))

    def test_is_order_independent(self):
        self.assertEqual(hc.manifest_hash(self.rows), hc.manifest_hash(list(reversed(self.rows))))

    def test_changes_when_a_reference_changes(self):
        before = hc.manifest_hash(self.rows)
        flipped = [dict(r, reference="not-exploited") if r["case_id"] == "a" else r for r in self.rows]
        self.assertNotEqual(before, hc.manifest_hash(flipped))

    def test_ignores_fields_outside_the_keyed_set(self):
        # llm_control is a baseline, not part of the frozen reference; changing it must not move the hash.
        before = hc.manifest_hash(self.rows)
        changed = [dict(r, llm_control="progress") for r in self.rows]
        self.assertEqual(before, hc.manifest_hash(changed))


class ShardAssignment(unittest.TestCase):
    def test_every_card_lands_in_exactly_one_shard(self):
        ids = [f"case{i:04d}" for i in range(50)]
        buckets = hc._assign(ids)
        self.assertEqual(len(buckets), hc.SHARDS)
        flat = [c for b in buckets for c in b]
        self.assertEqual(sorted(flat), sorted(ids))

    def test_assignment_is_stable(self):
        ids = [f"case{i:04d}" for i in range(20)]
        self.assertEqual(hc._assign(ids), hc._assign(ids))


if __name__ == "__main__":
    unittest.main()
