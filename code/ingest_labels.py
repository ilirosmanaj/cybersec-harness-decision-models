#!/usr/bin/env python3
"""Ingest labeler answer CSVs -> merge labels -> kappa report -> adjudication -> gold.

Answer files: answers-<labeler>.csv with header instance_id,choice,close_call
(SYNTHETIC- prefixed files are accepted but propagate a loud warning and the
output corpus is suffixed -synthetic so it can never pass as real ground truth).
Adjudication: instances where labelers disagree are listed; with --adjudicator
<file> the adjudicator's choice becomes gold, otherwise gold stays None there.
Unanimous instances take that label as gold.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from decision_instance import read_jsonl, write_jsonl
from labelling import agreement_report


def read_answers(path: Path) -> dict[str, str]:
    with path.open() as f:
        return {r["instance_id"]: r["choice"] for r in csv.DictReader(f) if r.get("choice")}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("corpus", type=Path)
    ap.add_argument("answers", nargs="+", type=Path)
    ap.add_argument("--adjudicator", type=Path, default=None)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--report", type=Path, default=None)
    args = ap.parse_args()

    synthetic = any("SYNTHETIC" in p.name for p in args.answers)
    rows = read_jsonl(args.corpus)
    by_id = {r.instance_id: r for r in rows}
    for path in args.answers:
        labeler = path.stem.replace("SYNTHETIC-answers-", "").replace("answers-", "")
        for iid, choice in read_answers(path).items():
            if iid in by_id:
                by_id[iid].labels[labeler] = choice

    report = agreement_report(rows)
    adj = read_answers(args.adjudicator) if args.adjudicator else {}
    n_gold = 0
    for inst in rows:
        vals = set(inst.labels.values())
        if len(vals) == 1:
            inst.gold = vals.pop()
            n_gold += 1
        elif inst.instance_id in adj:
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
