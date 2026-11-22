"""Per-policy workload accounting and the cutoffs locked before the census was collected."""

import os
import unittest
from pathlib import Path

import policy_corpus as pc
import policy_corpus_results as pcr
from matched_evidence import ARMS
from opp_security import TASK as BALANCED_TASK
from pilot_evidence import canonical, digest

ARCHIVE = os.environ.get("OPP_ARCHIVE")


def attempt(status="ok", prediction="no", positive=None):
    entry = {
        "status": status,
        "prediction": prediction,
        "cost_usd": 0.0,
        "cost_source": "local API charge",
        "latency_s": 0.1,
    }
    if positive is not None:
        entry["probabilities"] = {"yes": positive, "no": 1 - positive}
    return entry


def history_for(refs, scores, choices):
    """One closed attempt per case and arm. `scores` and `choices` are keyed by (case_id, arm)."""
    out = {}
    for row in refs:
        cid = row["case_id"]
        for arm in ARMS:
            choice = choices.get((cid, arm), "no")
            out[cid, arm] = [
                attempt(
                    status="ok" if choice in ("yes", "no") else choice,
                    prediction=choice if choice in ("yes", "no") else None,
                    positive=scores.get((cid, arm)),
                )
            ]
    return out


class Workload(unittest.TestCase):
    def setUp(self):
        self.policies = {"a": {"1", "2", "3"}, "b": {"4"}, "c": {"5"}}
        self.positives = {"1", "4"}

    def test_counts_surfaced_missed_and_false_per_policy(self):
        surfaced, missed, false_positive = pcr.per_policy(
            {"1", "2", "5"}, self.positives, self.policies
        )
        self.assertEqual(surfaced, {"a": 2, "b": 0, "c": 1})
        self.assertEqual(missed, {"a": 0, "b": 1, "c": 0})
        self.assertEqual(false_positive, {"a": 1, "b": 0, "c": 1})

    def test_selecting_nothing_misses_exactly_every_positive(self):
        _, missed, false_positive = pcr.per_policy(set(), self.positives, self.policies)
        self.assertEqual(sum(missed.values()), len(self.positives))
        self.assertEqual(sum(false_positive.values()), 0)

    def test_every_policy_counts_once_regardless_of_passage_count(self):
        # Policy "a" holds three passages and policies "b" and "c" one each.
        surfaced, _, _ = pcr.per_policy({"1", "2", "3"}, self.positives, self.policies)
        point, _, _ = pcr.policy_mean(surfaced)
        self.assertAlmostEqual(point, 1.0)  # (3 + 0 + 0) / 3 policies, not 3/5 passages

    def test_policy_bootstrap_returns_an_interval_containing_the_estimate(self):
        surfaced, _, _ = pcr.per_policy({"1", "2", "5"}, self.positives, self.policies)
        point, bounds, loo = pcr.policy_mean(surfaced)
        self.assertLessEqual(bounds[0], point)
        self.assertLessEqual(point, bounds[1])
        self.assertLessEqual(loo[0], loo[1])


class Cutoffs(unittest.TestCase):
    def rows(self, values):
        return [
            {
                "case_id": cid,
                "policy": "p",
                "label": False,
                "scored": scored,
                "missing": (),
            }
            for cid, scored in values.items()
        ]

    def test_selection_is_strictly_above_the_cutoff(self):
        cut = dict.fromkeys(pcr.SCORED, 0.5)
        picked = pcr.selections_at_cutoff(
            self.rows({"at": {"openai": 0.5}, "above": {"openai": 0.5000001}}), cut
        )
        self.assertEqual(picked["openai"], {"above"})

    def test_an_unscored_arm_does_not_drop_the_case_for_other_arms(self):
        cut = dict.fromkeys(pcr.SCORED, 0.5)
        picked = pcr.selections_at_cutoff(self.rows({"c": {"openai": 0.9}}), cut)
        self.assertEqual(picked["openai"], {"c"})
        self.assertEqual(picked["decision-1"], set())

    def test_an_unscored_positive_is_a_missed_disclosure(self):
        cut = dict.fromkeys(pcr.SCORED, 0.5)
        picked = pcr.selections_at_cutoff(self.rows({"c": {}}), cut)
        _, missed, _ = pcr.per_policy(picked["openai"], {"c"}, {"p": {"c"}})
        self.assertEqual(missed, {"p": 1})


class FrozenDesign(unittest.TestCase):
    def test_the_census_asks_the_balanced_study_s_question_verbatim(self):
        self.assertEqual(pc.TASK.question, BALANCED_TASK.question)
        self.assertEqual(pc.TASK.labels, BALANCED_TASK.labels)
        self.assertEqual(
            digest(canonical([pc.TASK.question, pc.TASK.labels])),
            digest(canonical([BALANCED_TASK.question, BALANCED_TASK.labels])),
        )

    def test_the_census_keeps_its_own_journal_namespace(self):
        self.assertNotEqual(pc.TASK.version, BALANCED_TASK.version)

    def test_the_locked_cutoffs_match_their_committed_fingerprint(self):
        self.assertEqual(digest(canonical(pc.LOCKED_CUTOFFS)), pc.CUTOFF_SHA256)

    def test_the_locked_cutoffs_reproduce_from_the_privacyqa_journals(self):
        self.assertEqual(pc.verify_cutoffs(), pc.LOCKED_CUTOFFS)


@unittest.skipUnless(ARCHIVE, "Set OPP_ARCHIVE to the publisher's OPP-115 v1.0 archive")
class Census(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.cards, cls.info = pc.inputs(Path(ARCHIVE))

    def test_every_policy_in_the_archive_is_represented(self):
        self.assertEqual(self.info["policy_count"], self.info["archive_policies"])
        self.assertEqual(len({r["policy"] for r in self.rows}), 115)

    def test_prevalence_is_the_archive_s_own(self):
        self.assertEqual(self.info["case_count"], 3480)
        self.assertEqual(self.info["reference_positive"], 197)
        self.assertAlmostEqual(self.info["natural_prevalence"], 197 / 3480)

    def test_policies_without_a_positive_are_kept_and_counted(self):
        self.assertEqual(self.info["policies_without_positive"], 21)

    def test_the_balanced_cohort_is_a_subset_of_the_census(self):
        from select_opp_security_segments import count, select

        _, _, _, inventory, occurrences = count(Path(ARCHIVE))
        selected, _ = select(inventory, occurrences)
        self.assertTrue(
            {r["case_id"] for r in selected} <= {r["case_id"] for r in self.rows}
        )

    def test_the_manifest_matches_its_frozen_fingerprint(self):
        data, design = pc.projection(self.rows, self.info)
        self.assertEqual(design["manifest_sha256"], pc.MANIFEST_HASH)
        self.assertEqual(digest(data), pc.MANIFEST_HASH)

    def test_every_case_has_a_verified_passage(self):
        self.assertEqual(set(self.cards), {r["case_id"] for r in self.rows})
        self.assertTrue(all(c["passage"].strip() for c in self.cards.values()))


class Rendering(unittest.TestCase):
    def setUp(self):
        self.refs = [
            {
                "case_id": "1",
                "policy": "a",
                "segment": 0,
                "reference": "yes",
                "security_votes": 3,
            },
            {
                "case_id": "2",
                "policy": "a",
                "segment": 1,
                "reference": "no",
                "security_votes": 0,
            },
            {
                "case_id": "3",
                "policy": "b",
                "segment": 0,
                "reference": "yes",
                "security_votes": 2,
            },
            {
                "case_id": "4",
                "policy": "b",
                "segment": 1,
                "reference": "no",
                "security_votes": 1,
            },
        ]
        self.info = {"locked_budget_percent": 10}
        self.cut = dict.fromkeys(pcr.SCORED, 0.5)

    def build(self):
        scores = {
            (r["case_id"], a): 0.9 if r["reference"] == "yes" else 0.1
            for r in self.refs
            for a in pcr.SCORED
        }
        choices = {(r["case_id"], a): r["reference"] for r in self.refs for a in ARMS}
        choices.update({(r["case_id"], "constant"): "no" for r in self.refs})
        return history_for(self.refs, scores, choices)

    def test_a_perfect_cohort_surfaces_every_disclosure_and_nothing_else(self):
        markdown, cases = pcr.render(self.refs, self.info, self.build(), self.cut)
        self.assertIn("Select nothing", markdown)
        self.assertEqual(len(cases), 4)
        self.assertTrue(
            all(
                c["outcomes"]["openai"]["selected_at_cutoff"]
                for c in cases
                if c["reference"] == "yes"
            )
        )
        self.assertFalse(
            any(
                c["outcomes"]["openai"]["selected_at_cutoff"]
                for c in cases
                if c["reference"] == "no"
            )
        )

    def test_rendering_is_deterministic(self):
        history = self.build()
        first, _ = pcr.render(self.refs, self.info, history, self.cut)
        second, _ = pcr.render(self.refs, self.info, history, self.cut)
        self.assertEqual(first, second)

    def test_accuracy_is_not_offered_as_a_headline(self):
        markdown, _ = pcr.render(self.refs, self.info, self.build(), self.cut)
        self.assertIn("Accuracy is not reported", markdown)


if __name__ == "__main__":
    unittest.main()
