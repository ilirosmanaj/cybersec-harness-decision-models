#!/usr/bin/env python3
"""Ingest labeler answer CSVs -> merge labels -> kappa report -> adjudication -> gold.

Answer files: answers-<labeler>.csv with header instance_id,choice,close_call
Synthetic input provenance is carried into the output records and reports.
Adjudication: instances where labelers disagree are listed; with --adjudicator
<file> the adjudicator's choice becomes gold, otherwise gold stays None there.
At least two distinct reviewers must concur or disagree before assignment.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from decision_instance import read_jsonl, write_jsonl
from labelling import agreement_report


def reviewer_name(path: Path) -> str:
    return path.stem.removeprefix("SYNTHETIC-").removeprefix("answers-").removeprefix("adjudication-")


def read_answers(path: Path, by_id: dict) -> dict[str, str]:
    answers = {}
    with path.open() as f:
        for row in csv.DictReader(f):
            iid, choice = row["instance_id"], row["choice"].strip()
            if iid in answers or iid not in by_id:
                raise ValueError(f"{path.name}: duplicate or unknown case {iid}")
            if choice and choice not in by_id[iid].options:
                raise ValueError(f"{path.name}: invalid choice for {iid}")
            answers[iid] = choice
    return answers


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("corpus", type=Path)
    ap.add_argument("answers", nargs="+", type=Path)
    ap.add_argument("--adjudicator", type=Path, default=None)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--report", type=Path, default=None)
    args = ap.parse_args()

    rows = read_jsonl(args.corpus)
    inputs = [*args.answers] + ([args.adjudicator] if args.adjudicator else [])
    synthetic = any("synthetic" in p.name.lower() for p in inputs) or any(r.synthetic_labels for r in rows)
    by_id = {r.instance_id: r for r in rows}
    for path in args.answers:
        labeler = reviewer_name(path)
        answers = read_answers(path, by_id)
        for iid, choice in answers.items():
            if choice:
                by_id[iid].labels[labeler] = choice
            else:
                by_id[iid].labels.pop(labeler, None)

    report = agreement_report(rows)
    adj = read_answers(args.adjudicator, by_id) if args.adjudicator else {}
    n_gold = 0
    for inst in rows:
        inst.gold = None
        inst.synthetic_labels = synthetic
        vals = set(inst.labels.values())
        if len(inst.labels) < 2:
            continue
        if len(vals) == 1:
            inst.gold = vals.pop()
            n_gold += 1
        elif adj.get(inst.instance_id):
            if reviewer_name(args.adjudicator) in inst.labels:
                raise ValueError(f"Adjudication for {inst.instance_id} requires a different reviewer")
            inst.gold = adj[inst.instance_id]
            n_gold += 1
    report["gold_assigned"] = n_gold
    report["synthetic"] = synthetic

    write_jsonl(args.out, rows)
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    print(f"-> {args.out}")
    if synthetic:
        print("WARNING: SYNTHETIC labels merged — pipeline test only, NOT ground truth.")


if __name__ == "__main__":
    main()
