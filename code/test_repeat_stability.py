"""Repeat-round identity, answer-state accounting and the stability estimators."""

import json
import os
import tempfile
import unittest
from pathlib import Path

import repeat_stability as rs
import repeat_stability_results as rsr
from matched_evidence import ARMS, RatingTask, base_fields, request_for, schedule
from policy_corpus import LOCKED_CUTOFFS
from privacy_evidence import shards

ARCHIVE = os.environ.get("OPP_ARCHIVE")
TASK = RatingTask("stability-test-v1", "Is it?", {"yes": "It is.", "no": "It is not."}, "no")
CARDS = {f"case-{i:02d}": {"passage": f"passage {i}"} for i in range(8)}


def write_round(path_dir, cards, task, order, answers):
    """A complete synthetic round on disk, written through the real plan and field builder."""
    path_dir.mkdir(parents=True, exist_ok=True)
    for path, batch in shards(cards, path_dir):
        plan = schedule(batch, task, order)
        if not plan:
            continue
        with path.open("w") as handle:
            for cid, arm, opts in plan:
                base = base_fields(cid, arm, cards[cid], opts, task)
                handle.write(
                    json.dumps(
                        dict(
                            base,
                            event="start",
                            number=1,
                            at="2026-11-22T09:00:00.000+00:00",
                        )
                    )
                    + "\n"
                )
                choice = answers.get((cid, arm), "no")
                result = {
                    "status": "ok" if choice in task.labels else choice,
                    "prediction": choice if choice in task.labels else None,
                    "cost_usd": 0.0,
                    "cost_source": "local API charge",
                    "latency_s": 0.1,
                    "probabilities": {"yes": 0.6, "no": 0.4} if choice in task.labels else None,
                }
                handle.write(json.dumps(dict(base, event="end", number=1, result=result)) + "\n")


def round_info(order, days):
    return {"order": order, "days": days}


class OptionOrder(unittest.TestCase):
    def test_default_plan_is_unchanged_by_the_new_parameter(self):
        self.assertEqual(schedule(CARDS, TASK), schedule(CARDS, TASK, None))

    def test_reversal_changes_only_the_option_order(self):
        frozen = schedule(CARDS, TASK, rs.ORDERS["frozen"])
        reversed_plan = schedule(CARDS, TASK, rs.ORDERS["reversed"])
        self.assertEqual(
            [(cid, arm) for cid, arm, _ in frozen],
            [(cid, arm) for cid, arm, _ in reversed_plan],
        )
        for (_, _, a), (_, _, b) in zip(frozen, reversed_plan, strict=True):
            self.assertEqual(a, b[::-1])

    def test_a_binary_reversal_re_presents_every_case(self):
        frozen = {(c, a): o for c, a, o in schedule(CARDS, TASK, rs.ORDERS["frozen"])}
        flipped = {(c, a): o for c, a, o in schedule(CARDS, TASK, rs.ORDERS["reversed"])}
        self.assertTrue(all(frozen[k] != flipped[k] for k in frozen))

    def test_reordering_changes_every_hosted_request_that_is_sent(self):
        for arm in ARMS:
            if arm == "constant":
                continue
            sent = [
                json.dumps(request_for(arm, CARDS["case-00"], order, TASK))
                for order in (["yes", "no"], ["no", "yes"])
            ]
            self.assertNotEqual(sent[0], sent[1], arm)

    def test_the_fingerprint_reflects_the_order_only_where_the_payload_is_ordered(self):
        distinguishing, blind = rsr.order_sensitivity(CARDS, TASK)
        self.assertEqual(sorted(distinguishing), ["claude", "openai"])
        self.assertEqual(sorted(blind), ["decision-1", "jev"])

    def test_the_constant_arm_carries_no_request_fingerprint(self):
        for cid, arm, opts in schedule(CARDS, TASK, None):
            if arm == "constant":
                self.assertIsNone(base_fields(cid, arm, CARDS[cid], opts, TASK)["request_sha256"])


class RoundIdentity(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        self.cohort = rs.Cohort("test", TASK, self.root / "r0", "yes")

    def test_detects_the_order_each_round_was_collected_in(self):
        for name in rs.ORDERS:
            path_dir = self.root / name
            write_round(path_dir, CARDS, TASK, rs.ORDERS[name], {})
            found, _ = rs.detect_order(self.cohort, CARDS, path_dir)
            self.assertEqual(found, name)

    def test_a_tampered_option_order_is_refused(self):
        path_dir = self.root / "bad"
        write_round(path_dir, CARDS, TASK, None, {})
        path = next(p for p, _ in shards(CARDS, path_dir) if p.exists())
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        rows[0]["option_order"] = ["yes", "no", "maybe"]
        path.write_text("".join(json.dumps(r) + "\n" for r in rows))
        with self.assertRaises(ValueError):
            rs.detect_order(self.cohort, CARDS, path_dir)

    def test_an_incomplete_round_is_not_reportable(self):
        path_dir = self.root / "partial"
        write_round(path_dir, CARDS, TASK, None, {})
        path = next(p for p, _ in shards(CARDS, path_dir) if p.exists())
        path.unlink()
        with self.assertRaises(ValueError):
            rs.outcomes(self.cohort, CARDS, path_dir, None)

    def test_the_published_round_is_read_only(self):
        with self.assertRaises(ValueError):
            rs.issue(self.cohort, CARDS, rs.PUBLISHED, "frozen")

    def test_a_round_identifier_must_be_registered(self):
        with self.assertRaises(ValueError):
            rs.directory(self.cohort, "today")

    def test_every_cohort_positive_label_belongs_to_its_task(self):
        for cohort in rs.COHORTS.values():
            self.assertIn(cohort.positive, cohort.task.labels)
            self.assertEqual(cohort.labels, tuple(cohort.task.labels))


class Axes(unittest.TestCase):
    def test_classifies_the_axis_a_pair_isolates(self):
        same = round_info("frozen", ["2026-11-22"])
        later = round_info("frozen", ["2026-11-24"])
        flipped = round_info("reversed", ["2026-11-22"])
        flipped_later = round_info("reversed", ["2026-11-24"])
        self.assertEqual(rsr.axis(same, same), ("repeat", 0))
        self.assertEqual(rsr.axis(same, later), ("repeat", 2))
        self.assertEqual(rsr.axis(same, flipped), ("reorder", 0))
        self.assertIsNone(rsr.axis(same, flipped_later))

    def test_a_pair_differing_in_both_day_and_order_is_excluded(self):
        self.assertEqual(rsr.label_for(None), "excluded: order and day both differ")

    def test_designates_the_lowest_numbered_pair_on_each_axis(self):
        rounds = {
            "r0": round_info("frozen", ["2026-11-20"]),
            "r1": round_info("frozen", ["2026-11-22"]),
            "r2": round_info("frozen", ["2026-11-22"]),
            "r3": round_info("reversed", ["2026-11-22"]),
        }
        pairs = {p["pair"]: p for p in rsr.pairings(rounds)}
        self.assertEqual(len(pairs), 6)
        designated = {p["axis"]: p["pair"] for p in pairs.values() if p["designated"]}
        self.assertEqual(designated[("repeat", 2)], ("r0", "r1"))
        self.assertEqual(designated[("repeat", 0)], ("r1", "r2"))
        self.assertEqual(designated[("reorder", 0)], ("r1", "r3"))
        self.assertFalse(pairs[("r0", "r3")]["designated"])
        self.assertIsNone(pairs[("r0", "r3")]["axis"])


class Stability(unittest.TestCase):
    def setUp(self):
        self.clusters = {"a": "p1", "b": "p1", "c": "p2", "d": "p2"}

    def answers(self, mapping):
        return {(cid, "openai"): value for cid, value in mapping.items()}

    def test_identical_rounds_do_not_flip(self):
        left = self.answers({"a": "yes", "b": "no", "c": "yes", "d": "no"})
        point, _, _ = rsr.flip_rate(left, dict(left), "openai", self.clusters)
        self.assertEqual(point, 0.0)

    def test_abstaining_instead_of_answering_counts_as_a_change(self):
        left = self.answers({"a": "yes", "b": "no", "c": "yes", "d": "no"})
        right = self.answers({"a": "invalid-label", "b": "no", "c": "yes", "d": "no"})
        point, _, _ = rsr.flip_rate(left, right, "openai", self.clusters)
        self.assertEqual(point, 0.25)

    def test_a_failed_call_is_a_state_rather_than_a_dropped_case(self):
        history = {
            ("a", "openai"): [
                {
                    "status": "http-429",
                    "prediction": None,
                    "cost_usd": None,
                    "latency_s": None,
                }
            ]
        }
        self.assertEqual(rsr.states(history, ("yes", "no")), {("a", "openai"): "http-429"})

    def test_separates_a_different_answer_from_a_change_in_answering_at_all(self):
        left = self.answers({"a": "yes", "b": "yes", "c": "invalid-label", "d": "no"})
        right = self.answers({"a": "no", "b": "invalid-label", "c": "yes", "d": "no"})
        kinds = rsr.transitions(left, right, "openai", self.clusters, ("yes", "no"))
        self.assertEqual(kinds["label reversed"], 1)
        self.assertEqual(kinds["answered or not"], 2)
        self.assertEqual(sum(kinds.values()), 3)

    def test_a_change_between_two_failures_is_neither(self):
        left = self.answers({"a": "http-429", "b": "yes", "c": "yes", "d": "no"})
        right = self.answers({"a": "invalid-label", "b": "yes", "c": "yes", "d": "no"})
        kinds = rsr.transitions(left, right, "openai", self.clusters, ("yes", "no"))
        self.assertEqual(kinds["failure changed"], 1)
        self.assertEqual(kinds["label reversed"], 0)

    def test_the_transition_total_equals_the_number_of_flips(self):
        left = self.answers({"a": "yes", "b": "yes", "c": "invalid-label", "d": "no"})
        right = self.answers({"a": "no", "b": "invalid-label", "c": "yes", "d": "no"})
        point, _, _ = rsr.flip_rate(left, right, "openai", self.clusters)
        kinds = rsr.transitions(left, right, "openai", self.clusters, ("yes", "no"))
        self.assertEqual(sum(kinds.values()), round(point * len(self.clusters)))

    def test_score_movement_uses_cases_scored_in_both_rounds(self):
        left = {("a", "openai"): 0.90, ("b", "openai"): 0.50, ("c", "openai"): None}
        right = {("a", "openai"): 0.95, ("b", "openai"): 0.30, ("c", "openai"): 0.80}
        stats = rsr.movement(left, right, "openai", 0.40)
        self.assertEqual(stats["pairs"], 2)
        self.assertEqual(stats["coverage_changed"], 1)
        self.assertAlmostEqual(stats["max"], 0.20)
        self.assertEqual(stats["crossed"], 1)

    def test_a_score_landing_on_the_cutoff_has_not_crossed_it(self):
        left = {("a", "openai"): 0.5000001}
        right = {("a", "openai"): 0.5}
        self.assertEqual(rsr.movement(left, right, "openai", 0.5)["crossed"], 1)
        self.assertEqual(rsr.movement(right, right, "openai", 0.5)["crossed"], 0)


@unittest.skipUnless(ARCHIVE, "Set OPP_ARCHIVE to the publisher's OPP-115 archive")
class PublishedRound(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.loaded = {name: rs.inputs(name, Path(ARCHIVE)) for name in sorted(rs.COHORTS)}
        cls.data = rsr.gather(cls.loaded)

    def test_the_published_round_reproduces_the_reported_transfer_comparison(self):
        block = self.data["opp115"]
        found = rsr.contrast(block["answers"]["r0"], block["refs"], "yes", block["clusters"])
        self.assertEqual(round(found["yes"][0] * 100, 1), 2.0)
        self.assertEqual(round(found["other"][0] * 100, 1), 15.8)

    def test_the_published_round_reproduces_the_reported_accuracy(self):
        found = rsr.accuracy(self.data["opp115"]["answers"]["r0"], self.data["opp115"]["refs"])
        self.assertEqual(round(found["openai"] * 100, 1), 84.9)
        self.assertEqual(round(found["decision-1"] * 100, 1), 91.8)
        self.assertEqual(round(found["claude"] * 100, 1), 79.1)

    def test_refitting_the_published_round_returns_the_locked_cutoffs_exactly(self):
        block = self.data["privacyqa"]
        self.assertEqual(rsr.refit(block["refs"], block["rounds"]["r0"]["history"]), LOCKED_CUTOFFS)

    def test_every_published_request_fingerprint_is_recorded(self):
        for name, block in self.data.items():
            hosted = {(cid, arm) for cid in block["cards"] for arm in ARMS if arm != "constant"}
            self.assertEqual(set(block["rounds"]["r0"]["fingerprints"]), hosted, name)

    def test_the_report_is_byte_deterministic(self):
        first, _ = rsr.render(self.loaded)
        second, _ = rsr.render(self.loaded)
        self.assertEqual(first, second)
        self.assertIn("# Does a decision service give the same answer twice?", first)
        repeats = any(rid != rs.PUBLISHED for b in self.data.values() for rid in b["rounds"])
        self.assertEqual("A flip rate is not an error rate" in first, repeats)


if __name__ == "__main__":
    unittest.main()
