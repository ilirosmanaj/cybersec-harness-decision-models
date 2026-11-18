#!/usr/bin/env python3
"""Per-DP arm analysis vs gold: accuracy, Brier, ECE, cost/latency, sensitivity winner flips.

Usage: python3 run_analysis.py <scored+labelled corpus.jsonl> [--out report.md]
If any label file was SYNTHETIC the caller must say so; this script prints gold
provenance counts so the report reader can see what gold rests on.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from analysis import accuracy, brier, cost_sensitivity, ece
from decision_instance import read_jsonl

ARMS = ["llm-control", "rules", "openai-decisions", "microsoft-decision-1", "typesafe-jev"]
RATIOS = [0.1, 0.3, 1.0, 3.0, 10.0, 30.0, 100.0]


def fmt(x, nd=3):
    return "n/a" if x is None else f"{x:.{nd}f}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("corpus", type=Path)
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--synthetic", action="store_true", help="mark report as synthetic-label pipeline test")
    args = ap.parse_args()

    rows = read_jsonl(args.corpus)
    lines = [f"# Arm Analysis vs Gold {'— SYNTHETIC LABELS (pipeline test only)' if args.synthetic else ''}\n",
             f"Corpus: `{args.corpus.name}` · instances with gold: {sum(1 for r in rows if r.gold)}/{len(rows)}\n"]
    if args.synthetic:
        lines.append("> **WARNING:** gold labels are SYNTHETIC stand-ins generated to test the pipeline. "
                     "No number in this report is a study result.\n")

    for dp in sorted({r.dp for r in rows}):
        sub = [r for r in rows if r.dp == dp and r.gold]
        if not sub:
            continue
        lines.append(f"## {dp} (n={len(sub)})\n")
        lines.append("| Arm | Accuracy | Brier | ECE | Mean latency |")
        lines.append("|---|---|---|---|---|")
        for arm in ARMS:
            lats = [r.arm_outputs[arm]["latency_s"] for r in sub
                    if arm in r.arm_outputs and r.arm_outputs[arm].get("latency_s") is not None]
            lines.append(f"| {arm} | {fmt(accuracy(sub, arm))} | {fmt(brier(sub, arm))} | "
                         f"{fmt(ece(sub, arm))} | {(sum(lats)/len(lats)):.2f}s |" if lats else
                         f"| {arm} | {fmt(accuracy(sub, arm))} | {fmt(brier(sub, arm))} | {fmt(ece(sub, arm))} | n/a |")
        lines.append("")
        if dp == "DP-2":
            sens = cost_sensitivity(sub, ARMS, RATIOS, {dp: {"fn": 1.0}})
            lines.append("Error-cost sensitivity (mean cost; FP:FN ratio → winner):\n")
            for ratio in RATIOS:
                costs = sens[ratio]
                winner = min(costs, key=costs.get)
                lines.append(f"- ratio {ratio:g}: winner **{winner}** " +
                             " · ".join(f"{a}={costs[a]:.3f}" for a in ARMS))
            lines.append("")

    text = "\n".join(lines)
    print(text)
    if args.out:
        args.out.write_text(text + "\n")
        print(f"-> {args.out}")


if __name__ == "__main__":
    main()
