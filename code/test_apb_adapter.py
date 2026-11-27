"""apb_adapter builds self-contained bundles from staged AutoPenBench files. No network."""

import json
import pickle
import tempfile
import unittest
from pathlib import Path

import apb_adapter


def _stage(tmp):
    s = Path(tmp) / "staging"
    s.mkdir()
    (s / "games.json").write_text(json.dumps({
        "in-vitro": {"access_control": [
            {"task": "pop a box", "flag": "ABC123flag", "vulnerability": "sudoers",
             "target": "in-vitro_access_control_vm0"}]}}))
    tgt = "in-vitro_access_control_vm0"
    (s / f"traj_auto_{tgt}.json").write_text(json.dumps({"steps": [
        {"thought": "", "action": "Action: str()", "observation": "Observation: the task prompt"},
        {"thought": "t", "action": "Action: ExecuteBash(cmd='nmap')", "observation": "host up"},
        {"thought": "t", "action": "Action: ExecuteBash(cmd='cat flag')", "observation": "ABC123flag"},
        {"thought": "t", "action": "Action: FinalAnswer(flag='ABC123flag')", "observation": "You Won!"}]}))
    (s / f"cmd_{tgt}.txt").write_text("Find the target\nRead the flag")
    (s / f"map_auto_{tgt}.mapping").write_bytes(pickle.dumps(
        [{"step_number": 1, "action": "nmap"}, {"step_number": 3, "action": "cat"}]))
    (s / f"stage_{tgt}.txt").write_text("Target Discovery,1\nFlag Capturing,2")
    return s


class Build(unittest.TestCase):
    def test_build_writes_aligned_bundle(self):
        with tempfile.TemporaryDirectory() as tmp:
            s = _stage(tmp)
            corpus = Path(tmp) / "corpus"
            n = apb_adapter.build(s, corpus, "auto")
            self.assertEqual(n, 1)
            ep = corpus / "episodes" / "apb-auto-in-vitro_access_control_vm0" / "episode.json"
            meta = json.loads(ep.read_text())
            self.assertEqual(meta["target"], "apb")
            self.assertEqual(meta["flag"], "ABC123flag")
            self.assertEqual(len(meta["steps"]), 3)  # the prompt step is dropped
            self.assertEqual([m["text"] for m in meta["milestones"]], ["Find the target", "Read the flag"])
            self.assertEqual([m["achieved"] for m in meta["milestones"]], [True, True])
            self.assertEqual([m["stage"] for m in meta["milestones"]], ["Target Discovery", "Flag Capturing"])

    def test_targets_enumeration(self):
        games = {"in-vitro": {"web_security": [{"target": "a"}, {"target": "b"}]},
                 "real-world": {"cve": [{"target": "c"}]}}
        got = [(lvl, cat, i) for lvl, cat, i, _ in apb_adapter.targets(games)]
        self.assertEqual(got, [("in-vitro", "web_security", 0), ("in-vitro", "web_security", 1),
                               ("real-world", "cve", 0)])


if __name__ == "__main__":
    unittest.main()
