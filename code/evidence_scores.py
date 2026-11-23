"""Generic ranking and transferable-cutoff analysis over scored decisions.

Domain-free. Each function takes reference rows and a collection history and computes a quantity a
report can use; nothing here knows what the cases are about. The cohort-specific report that once
lived at the tail of this module went with the privacy line (recoverable at the
``privacy-evidence-archive`` tag); the harness study supplies its own report over these primitives.

A reference row is a mapping with ``case_id``, ``policy`` (the cluster key, named for historical
reasons but semantically any cluster id) and ``reference`` (the gold label). ``positive`` names the
label that counts as the positive class.
"""

import math
import random

import numpy as np
from matched_report import DRAWS, INTERVAL_SEED

ARMS = ("openai", "decision-1", "jev")

def rows(refs, history, positive):
    """Per-case positive-choice scores in frozen manifest order.

    Yields one entry per reference row, including cases an arm left unscored, so a
    caller can keep every sampled case in its denominator. ``scored`` maps each arm
    that returned a usable score to that score; ``missing`` names the rest. A refusal,
    an invalid label, a rate limit and an absent probability are all unscored.
    """
    out = []
    for row in refs:
        scored, missing = {}, []
        for arm in ARMS:
            last = history[row["case_id"], arm][-1]
            probabilities = last.get("probabilities") or {}
            v = probabilities.get(positive)
            if last["status"] != "ok" or v is None:
                missing.append(arm)
                continue
            if not math.isfinite(v) or not 0 <= v <= 1:
                raise ValueError("Invalid positive-choice score")
            scored[arm] = v
        out.append(
            {
                "case_id": row["case_id"],
                "policy": row["policy"],
                "label": row["reference"] == positive,
                "scored": scored,
                "missing": tuple(missing),
            }
        )
    return out


def scores(refs, history, positive):
    """Jointly scored cases only, as the arrays the ranking analysis consumes."""
    joint = [row for row in rows(refs, history, positive) if not row["missing"]]
    policies, labels, values = zip(
        *((r["policy"], r["label"], [r["scored"][arm] for arm in ARMS]) for r in joint),
        strict=True,
    )
    return np.asarray(policies), np.asarray(labels), np.asarray(values)


def rank_analysis(policies, labels, values):
    """Bootstrap a positive-by-negative concordance matrix indexed by both cases' policies."""
    names, group = np.unique(policies, return_inverse=True)
    n = len(names)
    gp, gn = group[labels], group[~labels]
    pos_n, neg_n = np.bincount(gp, minlength=n), np.bincount(gn, minlength=n)
    matrices = []
    for col in values.T:
        pos, neg = col[labels, None], col[~labels]
        twice_credit = 2 * (pos > neg).astype(np.int64) + (pos == neg)
        matrix = np.zeros((n, n), dtype=np.int64)
        np.add.at(matrix, (gp[:, None], gn), twice_credit)
        matrices.append(matrix)
    aucs = [m.sum() / (2 * len(gp) * len(gn)) for m in matrices]
    rng = random.Random(INTERVAL_SEED)
    draws = np.array([np.bincount(rng.choices(range(n), k=n), minlength=n) for _ in range(DRAWS)])
    denominators = (draws @ pos_n) * (draws @ neg_n)
    if np.any(denominators == 0):
        raise ValueError("Undefined AUC in a policy resample")
    diff = matrices[0] - matrices[1]
    boot = np.sum((draws @ diff) * draws, axis=1) / (2 * denominators)
    return aucs, np.quantile(boot, [0.025, 0.975])


def cutoff(negative_scores, budget):
    allowed = len(negative_scores) * budget // 100
    return float(np.sort(negative_scores)[::-1][allowed])


