"""Offline checks for a metadata-only documentary archive inventory."""

import json
import unittest
from copy import deepcopy

from catalog_holdout import INTAKE
from screen_holdout_schema import structure


class ArchiveIntake(unittest.TestCase):
    def test_question_and_observation_must_be_in_same_slot(self):
        data = {
            "task_run_input": {"task_run_config": {"start_time_in_ms": 1234}},
            "subtask_completions": [
                {"subtask": {"question": "Document the inventory."}, "iterations": []},
                {"subtask": {"question": " "}, "iterations": [{"execution_output": "two records"}]},
            ],
        }
        observed = structure(data, "group-a")
        self.assertEqual(observed["question_fields"], 1)
        self.assertEqual(observed["output_fields"], 1)
        self.assertEqual(observed["paired_fields"], 0)
        for hidden in ("Document the inventory", "two records", "1234"):
            self.assertNotIn(hidden, json.dumps(observed))
        modified = deepcopy(data)
        modified["status"] = "example"
        modified["subtask_completions"][1]["score"] = 1
        self.assertEqual(observed, structure(modified, "group-a"))
        modified["subtask_completions"][0]["iterations"] = [{"execution_output": "one record"}]
        self.assertEqual(structure(modified, "group-a")["paired_fields"], 1)

    def test_registered_groups_and_prior_overlap(self):
        frame = json.loads((INTAKE / "groups.json").read_bytes())["groups"]
        catalog = json.loads((INTAKE / "catalog.json").read_bytes())
        excluded = [g for g in frame if g["status"] == "prior audit"]
        self.assertEqual(len(excluded), 6)
        self.assertTrue(all(len(g["prior_file"]["sha256"]) == 64 for g in excluded))
        self.assertEqual(len({r["file_id"] for r in catalog["records"]}), 587)
        self.assertEqual(
            {g["folder"] for g in frame if g["status"] == "candidate"},
            {r["group"] for r in catalog["records"]},
        )
        self.assertFalse(
            {g["prior_file"]["file_id"] for g in excluded} & {r["file_id"] for r in catalog["records"]}
        )


if __name__ == "__main__":
    unittest.main()
