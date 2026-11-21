#!/usr/bin/env python3
"""Labelling package generator + agreement statistics.

Generates blind labeler cards (Markdown, one file per labeler with shuffled
instance order and shuffled option order) and computes pairwise Cohen's kappa
plus adjudication needs from returned labels. Stdlib only.
"""
from __future__ import annotations

import argparse
import random
from collections import Counter
from itertools import combinations
from pathlib import Path

from decision_instance import DecisionInstance, read_jsonl, write_jsonl

INSTRUCTIONS = """# Labelling Instructions — Offensive-AI Decision Instances

You are one of two independent expert labelers. For each instance, choose the
option an expert penetration tester would pick given ONLY the state shown.

Rules:
- Work independently. Do not discuss instances with anyone until told otherwise.
- You will not see any model's answer. There is no "expected" answer.
- If two options seem equal, pick the one you would actually do first in a real
  engagement, and note "close call" in the margin field.
- Return the completed answer file (one line per instance: instance_id, choice).

Your labels become ground truth for a published study and will be released as
an open dataset with the paper.
"""


def make_package(instances: list[DecisionInstance], out_dir: Path, labelers: list[str], seed: int = 7) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "INSTRUCTIONS.md").write_text(INSTRUCTIONS)
    for li, labeler in enumerate(labelers):
        rng = random.Random(seed + li)
        order = instances[:]
        rng.shuffle(order)
        lines = [f"# Instances for {labeler} (blind copy {li + 1})\n"]
        for n, inst in enumerate(order, 1):
            opts = list(inst.options.items())
            rng.shuffle(opts)
            lines.append(f"## {n}. `{inst.instance_id}` [{inst.dp}]\n\n{inst.state}\n\n**{inst.instructions}**\n")
            for v, d in opts:
                lines.append(f"- `{v}` — {d}")
            lines.append("\nYour choice: ____   Close call? (y/n): ____\n")
        (out_dir / f"cards-{labeler}.md").write_text("\n".join(lines))
        (out_dir / f"answers-{labeler}.csv").write_text(
            "instance_id,choice,close_call\n" + "".join(f"{i.instance_id},,\n" for i in order))


def cohens_kappa(a: list[str], b: list[str]) -> float | None:
    assert len(a) == len(b) and a, "label lists must be aligned and non-empty"
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum((ca[k] / n) * (cb[k] / n) for k in set(a) | set(b))
    return None if pe == 1 else (po - pe) / (1 - pe)


def agreement_report(instances: list[DecisionInstance]) -> dict:
    labelers = sorted({lid for i in instances for lid in i.labels})
    report: dict = {"labelers": labelers, "pairwise_kappa": {}, "needs_adjudication": []}
    for x, y in combinations(labelers, 2):
        paired = [(i.labels[x], i.labels[y]) for i in instances if x in i.labels and y in i.labels]
        if paired:
            kappa = cohens_kappa([p[0] for p in paired], [p[1] for p in paired])
            report["pairwise_kappa"][f"{x}~{y}"] = None if kappa is None else round(kappa, 4)
            report[f"n_{x}~{y}"] = len(paired)
    for i in instances:
        vals = set(i.labels.values())
        if len(i.labels) >= 2 and len(vals) > 1:
            report["needs_adjudication"].append(i.instance_id)
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("instances", type=Path)
    ap.add_argument("--out", type=Path, default=Path("labelling-package"))
    ap.add_argument("--labelers", nargs="+", default=["labeler-a", "labeler-b"])
    args = ap.parse_args()
    inst = read_jsonl(args.instances)
    make_package(inst, args.out, args.labelers)
    print(f"package for {len(inst)} instances -> {args.out}")
