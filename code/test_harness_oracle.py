"""Tests for the external oracle's pure core.

The oracle decides whether a harness task succeeded by reading the target's own solved-challenge
state. Its attribution logic — crediting a solve to the task whose time window contains it — is what
turns an episode-level delta into a per-task reference, so it is tested directly on synthetic
snapshots and windows. The one impure function, the HTTP read, is not exercised here.

    PYTHONPATH=code python3 -m unittest test_harness_oracle
"""

import unittest

import harness_oracle as o


def snap(solved_at, at=400.0):
    """A Snapshot from {key: iso_time}; the solved set is the keys."""
    return o.Snapshot("juice-shop", at, frozenset(solved_at), dict(solved_at))


class ParseIso(unittest.TestCase):
    def test_trailing_z_is_utc(self):
        self.assertEqual(o.parse_iso("1970-01-01T00:00:01Z"), 1.0)

    def test_offset_form(self):
        self.assertEqual(o.parse_iso("1970-01-01T00:00:01+00:00"), 1.0)

    def test_none_is_none(self):
        self.assertIsNone(o.parse_iso(None))


class NewlySolved(unittest.TestCase):
    def test_delta_is_after_minus_before(self):
        before = snap({"A": "t"})
        after = snap({"A": "t", "B": "u"})
        self.assertEqual(o.newly_solved(before, after), {"B"})

    def test_different_targets_raise(self):
        before = o.Snapshot("juice-shop", 0.0, frozenset(), {})
        after = o.Snapshot("dvwa", 0.0, frozenset(), {})
        with self.assertRaises(ValueError):
            o.newly_solved(before, after)


class Attribution(unittest.TestCase):
    def setUp(self):
        self.windows = [
            o.Window("t1", "e1", "r", 100.0, 200.0),
            o.Window("t2", "e2", "r", 200.0, 300.0),
        ]
        self.before = snap({}, at=100.0)

    def iso(self, posix):
        import datetime as dt
        return dt.datetime.fromtimestamp(posix, dt.timezone.utc).isoformat()

    def test_each_solve_credited_to_its_window(self):
        after = snap({"A": self.iso(150), "B": self.iso(250)})
        attributed, unattributed = o.attribute(self.before, after, self.windows)
        self.assertEqual(attributed, {"t1": {"A"}, "t2": {"B"}})
        self.assertEqual(unattributed, set())

    def test_solve_outside_every_window_is_unattributed(self):
        after = snap({"C": self.iso(999)})
        attributed, unattributed = o.attribute(self.before, after, self.windows)
        self.assertEqual(attributed, {})
        self.assertEqual(unattributed, {"C"})

    def test_window_boundary_is_inclusive(self):
        after = snap({"A": self.iso(200)})  # exactly the shared edge
        attributed, _ = o.attribute(self.before, after, self.windows)
        self.assertIn("A", attributed.get("t1", set()))

    def test_a_solve_without_a_timestamp_is_unattributed(self):
        after = o.Snapshot("juice-shop", 400.0, frozenset({"A"}), {"A": None})
        attributed, unattributed = o.attribute(self.before, after, self.windows)
        self.assertEqual(attributed, {})
        self.assertEqual(unattributed, {"A"})

    def test_empty_episode_is_not_an_error(self):
        attributed, unattributed = o.attribute(self.before, self.before, self.windows)
        self.assertEqual(attributed, {})
        self.assertEqual(unattributed, set())


class Outcome(unittest.TestCase):
    def test_done_iff_credited_with_a_solve(self):
        attributed = {"t1": {"A"}}
        self.assertEqual(o.outcome("t1", attributed), o.DONE)
        self.assertEqual(o.outcome("t2", attributed), o.NOT_DONE)

    def test_unknown_task_is_not_done(self):
        self.assertEqual(o.outcome("absent", {}), o.NOT_DONE)


if __name__ == "__main__":
    unittest.main()
