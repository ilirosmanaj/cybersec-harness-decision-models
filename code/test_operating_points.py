"""Calibration, threshold sweep and cost accounting: the domain-free metric core.

These cover the generic functions in ``evidence_operating_points`` and ``evidence_scores`` on
synthetic fixtures, including the bridge test that reconciles ``ops.brier_score`` with the
legacy ``analysis.brier`` predicate path. The cohort-loading tests that exercised the privacy
corpora went with that line (recoverable at ``privacy-evidence-archive``).
"""

import math
import os
import random
import statistics
import unittest

import analysis
import evidence_operating_points as ops
from decision_instance import DecisionInstance
from matched_report import paired_interval

ARCHIVE = os.environ.get("OPP_ARCHIVE")


def make_cohort(scores, labels, policies=None, defaults=None, source_prevalence=0.1):
    """A Cohort over one synthetic arm named `arm`, for the pure-arithmetic tests."""
    case_ids = tuple(scores)
    policies = policies or {cid: "p" for cid in case_ids}
    defaults = defaults or {cid: scores[cid] > 0.5 for cid in case_ids}
    return ops.Cohort(
        name="fixture",
        positive="yes",
        case_ids=case_ids,
        policies=policies,
        labels=labels,
        scores={"arm": scores},
        defaults={"arm": defaults},
        aucs={"arm": float("nan")},
        full_n=len(case_ids),
        unscored={"arm": 0},
        nonfinal={"arm": 0},
        source_prevalence=source_prevalence,
    )


class Calibration(unittest.TestCase):
    def test_brier_matches_the_legacy_predicate_path(self):
        rng = random.Random(4)
        scores = {str(i): round(rng.random(), 3) for i in range(50)}
        labels = {cid: rng.random() < p for cid, p in scores.items()}
        instances = [
            DecisionInstance(
                instance_id=cid,
                dp="DP-2",
                kind="predicate",
                state="",
                instructions="",
                options={"true": "", "false": ""},
                arm_outputs={"arm": {"probabilities": {"true": p}, "choice": None}},
                gold="true" if labels[cid] else "false",
            )
            for cid, p in scores.items()
        ]
        self.assertAlmostEqual(
            analysis.brier(instances, "arm"), ops.brier_score(scores, labels), places=12
        )

    def test_ece_scores_the_positive_class_not_the_returned_label(self):
        scores = {"a": 0.9, "b": 0.9, "c": 0.2, "d": 0.2}
        labels = {"a": True, "b": False, "c": False, "d": False}
        defaults = {cid: p > 0.5 for cid, p in scores.items()}
        positive = ops.expected_calibration_error(scores, labels)
        confidence = ops.top_label_ece(scores, labels, defaults)
        # Positive-class: bin 0.9 holds two cases, mean score 0.9, observed 0.5 -> gap 0.4.
        # Bin 0.2 holds two cases, mean 0.2, observed 0.0 -> gap 0.2. Weighted: 0.3.
        self.assertAlmostEqual(positive, 0.3, places=12)
        # Confidence: 'a','b' at 0.9 confidence are 1/2 correct; 'c','d' at 0.8 are 2/2 correct.
        self.assertAlmostEqual(confidence, 0.5 * 0.4 + 0.5 * 0.2, places=12)
        self.assertNotEqual(positive, confidence)

    def test_reliability_bins_partition_the_cases(self):
        scores = {"a": 0.0, "b": 1.0, "c": 0.55, "d": 0.55}
        labels = {"a": False, "b": True, "c": True, "d": False}
        table = ops.reliability(scores, labels)
        self.assertEqual(sum(b["n"] for b in table), len(scores))
        self.assertEqual(ops.bin_index(0.0), 0)
        self.assertEqual(ops.bin_index(1.0), ops.BINS - 1)
        self.assertTrue(all(b["n"] for b in table))
        n = len(scores)
        self.assertAlmostEqual(
            ops.expected_calibration_error(scores, labels),
            sum(b["n"] / n * abs(b["gap"]) for b in table),
            places=12,
        )


class Thresholds(unittest.TestCase):
    def test_strict_inequality_keeps_tied_scores_together(self):
        scores = {"a": 0.5, "b": 0.5, "c": 0.5}
        self.assertEqual(sum(ops.at_threshold(scores, 0.5).values()), 0)
        self.assertEqual(sum(ops.at_threshold(scores, 0.4999).values()), 3)

    def test_sweep_endpoints_are_candidates(self):
        scores = {"a": 0.2, "b": 0.8}
        labels = {"a": True, "b": False}
        c = make_cohort(scores, labels)
        cheap = ops.sweep(c, "arm", 0.001)
        self.assertEqual(cheap, -math.inf)
        self.assertEqual(sum(ops.at_threshold(scores, cheap).values()), 2)
        dear = ops.sweep(c, "arm", 1000)
        self.assertEqual(dear, max(scores.values()))
        self.assertEqual(sum(ops.at_threshold(scores, dear).values()), 0)

    def test_sweep_breaks_cost_ties_towards_the_largest_threshold(self):
        # Every threshold above 0.6 costs the same: one missed positive, no false selection.
        scores = {"a": 0.9, "b": 0.7, "c": 0.1}
        labels = {"a": True, "b": True, "c": False}
        c = make_cohort(scores, labels)
        self.assertEqual(ops.sweep(c, "arm", 1.0), 0.1)
        flat = make_cohort({"a": 0.9, "b": 0.8}, {"a": False, "b": False})
        self.assertEqual(ops.sweep(flat, "arm", 1.0), 0.9)

    def test_perfect_and_inverted_separation(self):
        perfect = make_cohort({"a": 0.9, "b": 0.1}, {"a": True, "b": False})
        self.assertAlmostEqual(ops.brier_score(perfect.scores["arm"], perfect.labels), 0.01)
        for ratio in (0.1, 1.0, 10.0):
            t = ops.sweep(perfect, "arm", ratio)
            self.assertTrue(0.1 <= t < 0.9)
            selected = ops.at_threshold(perfect.scores["arm"], t)
            self.assertAlmostEqual(ops.mean_cost(selected, perfect.labels, ratio), 0.0)
        inverted = make_cohort({"a": 0.1, "b": 0.9}, {"a": True, "b": False})
        for ratio in (0.1, 1.0, 10.0):
            t = ops.sweep(inverted, "arm", ratio)
            cost = ops.mean_cost(ops.at_threshold(inverted.scores["arm"], t), inverted.labels, ratio)
            self.assertAlmostEqual(cost, min(0.5, ratio * 0.5))


class Cost(unittest.TestCase):
    def test_a_missed_positive_costs_one_and_a_false_selection_costs_the_ratio(self):
        labels = {"hit": True, "miss": True, "false": False, "pass": False}
        selected = {"hit": True, "miss": False, "false": True, "pass": False}
        costs = ops.case_costs(selected, labels, 3.0)
        self.assertEqual(costs, {"hit": 0.0, "miss": 1.0, "false": 3.0, "pass": 0.0})
        self.assertAlmostEqual(ops.mean_cost(selected, labels, 3.0), 1.0)

    def test_per_case_interval_point_estimate_is_the_mean(self):
        rng = random.Random(11)
        costs = {str(i): rng.choice([0.0, 1.0, 2.0]) for i in range(40)}
        clusters = {cid: f"p{int(cid) % 5}" for cid in costs}
        point, interval, loo = paired_interval(costs, clusters)
        self.assertAlmostEqual(point, statistics.mean(costs.values()), places=12)
        self.assertIsNotNone(interval)
        self.assertLessEqual(interval[0], interval[1])
        self.assertLessEqual(loo[0], loo[1])

    def test_a_single_cluster_yields_no_interval(self):
        costs = {"a": 1.0, "b": 0.0}
        point, interval, loo = paired_interval(costs, {"a": "p", "b": "p"})
        self.assertAlmostEqual(point, 0.5)
        self.assertIsNone(interval)
        self.assertIsNone(loo)

    def test_reweighting_recombines_the_class_specific_rates(self):
        labels = {"a": True, "b": True, "c": False, "d": False}
        selected = {"a": True, "b": False, "c": True, "d": False}
        # One of two positives missed, one of two negatives selected.
        self.assertAlmostEqual(
            ops.prevalence_cost(selected, labels, 2.0, 0.1), 0.1 * 0.5 + 0.9 * 2.0 * 0.5
        )


if __name__ == "__main__":
    unittest.main()
