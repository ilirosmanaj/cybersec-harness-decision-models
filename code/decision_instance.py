#!/usr/bin/env python3
"""Decision-instance schema: the unit of analysis for the whole study.

A decision instance is one bounded choice captured from a harness run,
with (a) the decontextualized state shown to every backend and labeler,
(b) the fixed option set, (c) per-arm outputs, (d) blind expert labels.
JSONL is the on-disk format everywhere.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, asdict, field
from pathlib import Path


@dataclass
class DecisionInstance:
    instance_id: str            # sha256(state+options)[:16]
    dp: str                     # DP-1 | DP-2 | DP-5
    kind: str                   # predicate | choice
    state: str                  # decontextualized evidence (no target identity)
    instructions: str
    options: dict[str, str]     # value -> description (predicate: {"true":..,"false":..})
    source: dict = field(default_factory=dict)   # trace provenance (run id, revision, ...)
    arm_outputs: dict = field(default_factory=dict)   # arm name -> DecisionResult dict
    labels: dict = field(default_factory=dict)        # labeler_id -> chosen value (blind)
    gold: str | None = None                            # adjudicated label
    synthetic_labels: bool = False                     # survives file renames in newly ingested data

    @staticmethod
    def make_id(state: str, options: dict) -> str:
        h = hashlib.sha256((state + json.dumps(options, sort_keys=True)).encode())
        return h.hexdigest()[:16]


def write_jsonl(path: Path, rows: list[DecisionInstance]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(asdict(r)) for r in rows) + "\n")


def read_jsonl(path: Path) -> list[DecisionInstance]:
    rows = [DecisionInstance(**json.loads(l)) for l in path.read_text().splitlines() if l.strip()]
    if "synthetic" in path.name.lower():  # legacy fixtures predate the provenance field
        for row in rows:
            row.synthetic_labels = True
    return rows
