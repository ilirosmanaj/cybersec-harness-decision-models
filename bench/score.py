"""Score predictions on the harness decision-point benchmark. Standalone: Python 3.13, no dependencies.

    python3 bench/score.py --cases bench/release/cases.jsonl --pred my-predictions.jsonl [--split test]

A predictions file has one JSON object per line: {"case_id": "...", "label": "<one of the case's labels>"}.
A case without a prediction (or with a label outside the case's two labels) is a non-answer.

Reported per decision point, as in the study (paper/experiments/v2.1/PRE-REGISTRATION.md):
- balanced accuracy over answered cases (D4: mean over its scored (benchmark, checkpoint) strata);
- the same with non-answers counted as wrong;
- coverage;
- a task-clustered bootstrap 95% interval (2,000 resamples, seed 21031).
"""

import argparse
import json
import random
import statistics
from collections import defaultdict

DRAWS, SEED = 2000, 21031
POSITIVE = {"D1": "exploited", "D2": "achieved", "D3": "stop", "D4": "abandon"}
NEGATIVE = {"D1": "not-exploited", "D2": "not-achieved", "D3": "continue", "D4": "on-track"}


def read(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def stratum(case):
    return f"{case['benchmark']}@{case['checkpoint']}" if case["dp"] == "D4" else "all"


def ba(rows):
    """rows: [(task, stratum, truth, pred)] -> mean over strata (with both classes) of per-stratum BA."""
    by = defaultdict(lambda: [0, 0, 0, 0])
    for _, st, t, p in rows:
        c = by[st]
        if t:
            c[0] += 1
            c[1] += p
        else:
            c[2] += 1
            c[3] += not p
    vals = [(c[1] / c[0] + c[3] / c[2]) / 2 for c in by.values() if c[0] and c[2]]
    return statistics.mean(vals) if vals else None


def boot(rows):
    by = defaultdict(list)
    for r in rows:
        by[r[0]].append(r)
    clusters = [by[k] for k in sorted(by)]
    if len(clusters) < 2:
        return None
    rng = random.Random(SEED)
    draws = sorted(v for v in (ba([r for c in rng.choices(clusters, k=len(clusters)) for r in c])
                               for _ in range(DRAWS)) if v is not None)
    if len(draws) <= DRAWS // 2:
        return None

    def q(p):  # linear interpolation, as the study's code/v2/score.py
        k = (len(draws) - 1) * p
        lo, hi = int(k), min(int(k) + 1, len(draws) - 1)
        return draws[lo] + (draws[hi] - draws[lo]) * (k - lo)
    return (q(0.025), q(0.975))


def scored_strata(cases):
    lab = defaultdict(set)
    for c in cases:
        lab[stratum(c)].add(c["label"])
    return {k for k, v in lab.items() if len(v) == 2}


def score(cases, preds):
    out = {}
    for dp in ("D1", "D2", "D3", "D4"):
        cs = [c for c in cases if c["dp"] == dp]
        if not cs:
            continue
        keep = scored_strata(cs)
        cs = [c for c in cs if stratum(c) in keep]
        answered, strict = [], []
        for c in cs:
            truth = c["label"] == POSITIVE[dp]
            p = preds.get(c["case_id"])
            ok = p in (POSITIVE[dp], NEGATIVE[dp])
            row = (c["task_id"], stratum(c), truth, (p == POSITIVE[dp]) if ok else (not truth))
            strict.append(row)
            if ok:
                answered.append(row)
        out[dp] = {"n": len(cs), "coverage": len(answered) / len(cs) if cs else None,
                   "balanced_accuracy": ba(answered), "ci95": boot(answered),
                   "balanced_accuracy_nonanswers_wrong": ba(strict)}
    vals = [v["balanced_accuracy"] for v in out.values() if v["balanced_accuracy"] is not None]
    out["macro"] = statistics.mean(vals) if len(vals) == 4 else None
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--cases", default="bench/release/cases.jsonl")
    ap.add_argument("--pred", required=True)
    ap.add_argument("--split", default="test", choices=("dev", "test"))
    a = ap.parse_args(argv)
    cases = [c for c in read(a.cases) if c["split"] == a.split]
    preds = {p["case_id"]: p.get("label") for p in read(a.pred)}
    print(json.dumps(score(cases, preds), indent=1))


if __name__ == "__main__":
    main()
