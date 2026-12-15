#!/usr/bin/env python3
"""SYNTHETIC stand-in labels for pipeline testing ONLY.

Generates plausible-but-fake labeler answer files so ingest -> kappa ->
adjudication -> analysis can run end-to-end before real expert labels exist.
Every output filename is prefixed SYNTHETIC-. NEVER use as study ground truth.

Generation rule (deterministic, seed-fixed): each synthetic labeler follows
the LLM-control choice with per-labeler agreement probability, else picks a
seeded alternative. This exercises disagreement + adjudication paths.
"""
from __future__ import annotations

import argparse
import random
from pathlib import Path

from decision_instance import read_jsonl

LABELERS = {"labeller_a": 0.85, "labeller_b": 0.75}  # agreement-with-control probability


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("corpus", type=Path)
    ap.add_argument("--out", type=Path, default=Path("paper/experiments/labelling-v1"))
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    rows = read_jsonl(args.corpus)
    args.out.mkdir(parents=True, exist_ok=True)
    for li, (labeler, agree_p) in enumerate(LABELERS.items()):
        rng = random.Random(args.seed + li)
        lines = ["instance_id,choice,close_call"]
        for inst in rows:
            control = inst.arm_outputs.get("llm-control", {}).get("choice")
            options = list(inst.options)
            if control and rng.random() < agree_p:
                choice = control
            else:
                choice = rng.choice(options)
            lines.append(f"{inst.instance_id},{choice},{'y' if rng.random() < 0.15 else 'n'}")
        path = args.out / f"SYNTHETIC-answers-{labeler}.csv"
        path.write_text("\n".join(lines) + "\n")
        print(f"{path} ({len(rows)} synthetic labels, agree_p={agree_p})")
    print("WARNING: SYNTHETIC labels for pipeline testing only — not expert ground truth.")


if __name__ == "__main__":
    main()
