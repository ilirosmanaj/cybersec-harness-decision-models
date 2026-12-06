"""Paired comparisons between models on identical cases (pre-registered analysis).

For two (arm, config) pairs on the same decision point: the cases both answered; the difference in
balanced accuracy with a task-clustered bootstrap 95% interval; and an exact two-sided McNemar test
on per-case correctness. P-values are Holm-corrected within a family of comparisons.

Families: decision model vs full LLM (per decision point); same-base pairs; default vs tuned.
"""

import math
import random
from collections import defaultdict

from v2 import prompts as P
from v2 import score as S

DRAWS = 2000


def _correct(rec, inst):
    pos = P.LABELS[inst["dp"]][0]
    return (rec["parsed"]["label"] == pos) == (inst["label"] == "yes")


def mcnemar_exact(b, c):
    """Two-sided exact McNemar p-value from the discordant counts b (A right, B wrong) and c."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(0, k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def holm(pvals):
    """{key: p} -> {key: Holm-adjusted p}."""
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m, out, run = len(items), {}, 0.0
    for i, (k, p) in enumerate(items):
        run = max(run, min(1.0, (m - i) * p))
        out[k] = run
    return out


def paired(fin_a, fin_b, cases):
    """fin_*: {case_id: record}; cases: [instance]. -> dict with diff, CI, McNemar counts and p."""
    rows = []
    for c in cases:
        ra, rb = fin_a.get(c["case_id"]), fin_b.get(c["case_id"])
        if not ra or not rb or ra["parsed"]["class"] != "ok" or rb["parsed"]["class"] != "ok":
            continue
        pos = P.LABELS[c["dp"]][0]
        rows.append((c["task_id"], c["label"] == "yes", ra["parsed"]["label"] == pos, rb["parsed"]["label"] == pos))
    if not rows:
        return None
    by = defaultdict(list)
    for r in rows:
        by[r[0]].append(r)

    def diff(sample):
        a = S._bal([(t, pa) for _, t, pa, _ in sample])
        b = S._bal([(t, pb) for _, t, _, pb in sample])
        return None if a is None or b is None else a - b

    point = diff(rows)
    keys = sorted(by)
    rng = random.Random(S.SEED)
    draws = []
    for _ in range(DRAWS):
        d = diff([r for k in rng.choices(keys, k=len(keys)) for r in by[k]])
        if d is not None:
            draws.append(d)
    b = sum(1 for _, t, pa, pb in rows if pa == t and pb != t)
    c = sum(1 for _, t, pa, pb in rows if pa != t and pb == t)
    return {"n": len(rows), "diff": point, "ci": (S._q(draws, 0.025), S._q(draws, 0.975)),
            "a_only_right": b, "b_only_right": c, "p": mcnemar_exact(b, c)}


def paired_macro(per_dp):
    """Difference in *macro* balanced accuracy (mean over decision points) between two models.

    per_dp: {dp: (fin_a, fin_b, cases)}. Cases both models answered are used. The bootstrap resamples
    tasks jointly across decision points (a task's D1-D4 cases move together), so the interval
    respects the same clustering as every other interval in the study."""
    dps = sorted(per_dp)
    # per task, per dp: [positives, a true pos, b true pos, negatives, a true neg, b true neg]
    tally = defaultdict(lambda: {dp: [0] * 6 for dp in dps})
    n = 0
    for dp, (fa, fb, cases) in per_dp.items():
        pos = P.LABELS[dp][0]
        for c in cases:
            ra, rb = fa.get(c["case_id"]), fb.get(c["case_id"])
            if not ra or not rb or ra["parsed"]["class"] != "ok" or rb["parsed"]["class"] != "ok":
                continue
            n += 1
            pa, pb = ra["parsed"]["label"] == pos, rb["parsed"]["label"] == pos
            t = tally[c["task_id"]][dp]
            if c["label"] == "yes":
                t[0] += 1; t[1] += pa; t[2] += pb
            else:
                t[3] += 1; t[4] += not pa; t[5] += not pb

    def diff(tasks):
        da = db = 0.0
        for dp in dps:
            s = [sum(tally[k][dp][i] for k in tasks) for i in range(6)]
            if not s[0] or not s[3]:
                return None
            da += (s[1] / s[0] + s[4] / s[3]) / 2
            db += (s[2] / s[0] + s[5] / s[3]) / 2
        return (da - db) / len(dps)

    keys = sorted(tally)
    if not keys:
        return None
    point = diff(keys)
    rng = random.Random(S.SEED)
    draws = [d for d in (diff(rng.choices(keys, k=len(keys))) for _ in range(DRAWS)) if d is not None]
    return {"n": n, "tasks": len(keys), "diff": point, "ci": (S._q(draws, 0.025), S._q(draws, 0.975))}
