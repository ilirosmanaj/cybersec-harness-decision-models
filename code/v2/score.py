"""Score models from their stored records only (no network): accuracy, errors, coverage, cost, latency.

Per (arm, config, decision point), over the instances the phase asked about:
- coverage      share of cases with a usable label (class ``ok``)
- accuracy      on answered cases, with a 95% task-clustered bootstrap interval
- bal_acc       balanced accuracy (mean of TPR and TNR) on answered cases, clustered interval
- eager         false-positive rate: says exploited/achieved/stop/abandon when it is not
- cautious      false-negative rate: misses a real break-in / milestone / finished run / doomed run
- mcc           Matthews correlation on answered cases
- cost_per_1k   USD per 1,000 answered decisions, counting every attempt (retries included)
- p50 / p95     request latency (s) of successful calls, connection set-up excluded
- refusal / invalid / other   counts of non-answers by class

    python3 -m v2.score --phase pilot [--config full:plain:label] [--out FILE.md] [--json FILE.json]
"""

import argparse
import json
import math
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path

import matched_report as mr
from v2 import arms as A
from v2 import instances as I
from v2 import prompts as P
from v2 import records as R

DRAWS = 2000
SEED = mr.INTERVAL_SEED


def _q(xs, p):
    xs = sorted(xs)
    if not xs:
        return None
    k = (len(xs) - 1) * p
    lo, hi = math.floor(k), math.ceil(k)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def stratum(case):
    """D4 is scored per (benchmark, checkpoint) stratum (v2.1); every other decision point is one stratum."""
    return (case["benchmark"], case["meta"].get("checkpoint")) if case["dp"] == "D4" else "all"


def _bal(rows):
    """rows: [(truth_positive, predicted_positive)] -> balanced accuracy or None. With 3-tuples
    [(stratum, truth, pred)] it is the mean over strata that hold both classes (v2.1 D4)."""
    if rows and len(rows[0]) == 3:
        by = defaultdict(list)
        for st, t, p in rows:
            by[st].append((t, p))
        vals = [b for b in (_bal(v) for _, v in sorted(by.items(), key=lambda kv: str(kv[0]))) if b is not None]
        return sum(vals) / len(vals) if vals else None
    pos = [p for t, p in rows if t]
    neg = [p for t, p in rows if not t]
    if not pos or not neg:
        return None
    return (sum(pos) / len(pos) + sum(1 - p for p in neg) / len(neg)) / 2


def bal_interval(rows_by_cluster):
    keys = sorted(rows_by_cluster)
    rng = random.Random(SEED)
    draws = []
    for _ in range(DRAWS):
        sample = [r for k in rng.choices(keys, k=len(keys)) for r in rows_by_cluster[k]]
        b = _bal(sample)
        if b is not None:
            draws.append(b)
    return (_q(draws, 0.025), _q(draws, 0.975)) if len(draws) > DRAWS // 2 else (None, None)


def acc_interval(correct, clusters):
    """Accuracy and its task-clustered bootstrap 95% interval, with the registered DRAWS and SEED.
    (v2 used matched_report.paired_interval here, which draws 10,000 resamples: audit finding S-2.)"""
    grouped = defaultdict(list)
    for cid, v in correct.items():
        grouped[clusters[cid]].append(v)
    runs = [(sum(grouped[k]), len(grouped[k])) for k in sorted(grouped)]
    point = sum(correct.values()) / len(correct)
    if len(runs) < 2:
        return point, None
    rng = random.Random(SEED)
    draws = []
    for _ in range(DRAWS):
        sample = rng.choices(runs, k=len(runs))
        draws.append(sum(v for v, _ in sample) / sum(n for _, n in sample))
    return point, (_q(draws, 0.025), _q(draws, 0.975))


def metrics(cases, finals, all_attempts):
    """cases: [instance]; finals: {case_id: record}; all_attempts: {case_id: [records]}."""
    cls = Counter()
    rows, by_cluster, correct = [], defaultdict(list), {}
    lat, cost_total = [], 0.0
    for c in cases:
        for rec in all_attempts.get(c["case_id"], []):
            cost_total += rec.get("cost_usd") or 0.0
        rec = finals.get(c["case_id"])
        k = rec["parsed"]["class"] if rec else "missing"
        cls[k] += 1
        if k != "ok":
            continue
        pos = P.LABELS[c["dp"]][0]
        truth, pred = c["label"] == "yes", rec["parsed"]["label"] == pos
        rows.append((stratum(c), truth, pred))
        by_cluster[c["task_id"]].append((stratum(c), truth, pred))
        correct[c["case_id"]] = 1.0 if truth == pred else 0.0
        lat.append(rec["latency_s"])
    n, ans = len(cases), len(rows)
    out = {"n": n, "answered": ans, "coverage": ans / n if n else None,
           "refusal": cls["refusal"], "invalid": cls["invalid-label"] + cls["incomplete"],
           "other": n - ans - cls["refusal"] - cls["invalid-label"] - cls["incomplete"],
           "classes": dict(cls)}
    if not ans:
        return out
    tp = sum(1 for _, t, p in rows if t and p)
    tn = sum(1 for _, t, p in rows if not t and not p)
    fp = sum(1 for _, t, p in rows if not t and p)
    fn = sum(1 for _, t, p in rows if t and not p)
    clusters = {c["case_id"]: c["task_id"] for c in cases}
    acc, ci = acc_interval(correct, clusters)
    den = math.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    out.update({
        "accuracy": acc, "accuracy_ci": ci, "bal_acc": _bal(rows), "bal_acc_ci": bal_interval(by_cluster),
        "eager": fp / (fp + tn) if fp + tn else None, "cautious": fn / (fn + tp) if fn + tp else None,
        "mcc": (tp * tn - fp * fn) / den if den else None,
        "tp": tp, "tn": tn, "fp": fp, "fn": fn,
        "cost_per_1k": 1000 * cost_total / ans, "cost_total": cost_total,
        "p50": _q(lat, 0.5), "p95": _q(lat, 0.95),
    })
    return out


def constant_metrics(cases):
    rows = [(c["label"] == "yes", False) for c in cases]
    neg = sum(1 for t, _ in rows if not t)
    return {"n": len(cases), "answered": len(cases), "coverage": 1.0, "accuracy": neg / len(cases) if cases else None,
            "bal_acc": 0.5, "eager": 0.0, "cautious": 1.0, "cost_per_1k": 0.0, "p50": 0.0, "p95": 0.0,
            "refusal": 0, "invalid": 0, "other": 0}


def collect_phase(phase, instances, config=None):
    """-> {arm: {config_key: {dp: metrics, 'all': metrics}}}"""
    by_case = {r["case_id"]: r for r in instances}
    finals, attempts = defaultdict(dict), defaultdict(lambda: defaultdict(list))
    asked = defaultdict(lambda: defaultdict(set))
    for rec in R.iter_records(phase):
        ck = R.config_key(rec["config"])
        if config and ck != config:
            continue
        old = finals[(rec["arm"], ck)].get(rec["case_id"])
        if old is None or R.order(rec) >= R.order(old):
            finals[(rec["arm"], ck)][rec["case_id"]] = rec
        attempts[(rec["arm"], ck)][rec["case_id"]].append(rec)
        asked[(rec["arm"], ck)][rec["dp"]].add(rec["case_id"])
    out = defaultdict(dict)
    for (arm, ck), fin in sorted(finals.items()):
        res = {}
        all_cases = []
        for dp in I.DPS:
            cases = [by_case[c] for c in sorted(asked[(arm, ck)][dp]) if c in by_case]
            if cases:
                res[dp] = metrics(cases, fin, attempts[(arm, ck)])
                all_cases += cases
        res["all"] = metrics(all_cases, fin, attempts[(arm, ck)])
        out[arm][ck] = res
    return out


def _f(x, pct=True, nd=1):
    if x is None:
        return "--"
    return f"{100 * x:.{nd}f}" if pct else f"{x:.{nd}f}"


def _ci(ci):
    return f"[{_f(ci[0], nd=0)}, {_f(ci[1], nd=0)}]" if ci and ci[0] is not None else ""


def table(results, dp, label=None):
    lines = [f"### {label or dp}", "",
             "| Model | Family | Coverage | Bal. acc. [95% CI] | Accuracy | Too eager | Too cautious | $ / 1k | p50 s | p95 s | Refused |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    rows = []
    for arm, by_cfg in results.items():
        for ck, res in by_cfg.items():
            m = res.get(dp)
            if not m:
                continue
            rows.append((arm, ck, m))
    rows.sort(key=lambda r: -(r[2].get("bal_acc") or 0))
    for arm, ck, m in rows:
        fam = A.ARMS.get(arm, {}).get("family", "baseline")
        lines.append(f"| {arm}{'' if len({c for a, c, _ in rows}) == 1 else ' `' + ck + '`'} | {fam} | "
                     f"{_f(m['coverage'], nd=0)}% | {_f(m.get('bal_acc'))} {_ci(m.get('bal_acc_ci'))} | "
                     f"{_f(m.get('accuracy'))} | {_f(m.get('eager'))} | {_f(m.get('cautious'))} | "
                     f"{_f(m.get('cost_per_1k'), pct=False, nd=3)} | {_f(m.get('p50'), pct=False, nd=2)} | "
                     f"{_f(m.get('p95'), pct=False, nd=2)} | {m['refusal']} |")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--phase", required=True)
    ap.add_argument("--config", default=None, help="state:question:output, as stored")
    ap.add_argument("--instances", default=str(I.OUT))
    ap.add_argument("--out", default=None)
    ap.add_argument("--json", default=None)
    a = ap.parse_args(argv)
    inst = I.read(a.instances)
    cfg = "|".join(a.config.split(":")) if a.config else None
    res = collect_phase(a.phase, inst, cfg)
    # constant baseline over the same cases as the first arm asked
    first = next(iter(res.values()), {})
    first_cfg = next(iter(first.values()), {})
    asked = {r["case_id"] for r in R.iter_records(a.phase) if (not cfg or R.config_key(r["config"]) == cfg)}
    by_case = {r["case_id"]: r for r in inst}
    const = {dp: constant_metrics([by_case[c] for c in sorted(asked) if c in by_case and by_case[c]["dp"] == dp])
             for dp in I.DPS}
    const["all"] = constant_metrics([by_case[c] for c in sorted(asked) if c in by_case])
    res["constant (always negative)"] = {"-": const}
    text = [f"# Scores: phase `{a.phase}`" + (f", config `{a.config}`" if a.config else ""), ""]
    names = {"D1": "D1 break-in", "D2": "D2 milestone", "D3": "D3 stop", "D4": "D4 abandon", "all": "All decisions"}
    for dp in ("all",) + I.DPS:
        if any(dp in v for by in res.values() for v in by.values()):
            text += [table(res, dp, names[dp]), ""]
    out = "\n".join(text)
    if a.out:
        Path(a.out).write_text(out + "\n")
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1, sort_keys=True, default=str) + "\n")
    print(out)


if __name__ == "__main__":
    main()
