#!/usr/bin/env python3
"""Offline replay: run every decision backend over a decision-instance corpus.

Usage: python3 replay.py <corpus.jsonl> [--out scored.jsonl]
Arm outputs are merged into each instance (arm_outputs[<backend>]).
Option order is shuffled per call with a fixed seed (wording/order discipline).
"""
from __future__ import annotations

import argparse
import random
from dataclasses import asdict
from pathlib import Path

from decision_backends import all_decision_backends
from decision_instance import read_jsonl, write_jsonl
from rules_backend import RulesBackend


def replay(corpus: Path, out: Path, seed: int = 11) -> None:
    rows = read_jsonl(corpus)
    rng = random.Random(seed)
    backends = [RulesBackend(), *all_decision_backends()]
    for inst in rows:
        for b in backends:
            if inst.kind == "predicate":
                r = b.predicate(inst.state, inst.instructions,
                                inst.options.get("true", ""), inst.options.get("false", ""))
            else:
                items = list(inst.options.items())
                rng.shuffle(items)
                r = b.choice(inst.state, inst.instructions, dict(items))
            inst.arm_outputs[b.name] = asdict(r)
            print(f"{inst.dp} {inst.instance_id} {b.name:22s} -> "
                  f"{r.choice or r.probabilities} lat={r.latency_s:.2f}s"
                  f"{' ERR ' + str(r.error)[:100] if r.error else ''}")
    write_jsonl(out, rows)
    print(f"scored {len(rows)} instances x {len(backends)} backends -> {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("corpus", type=Path)
    ap.add_argument("--out", type=Path, default=Path("paper/experiments/corpus-v0-scored.jsonl"))
    args = ap.parse_args()
    replay(args.corpus, args.out)
