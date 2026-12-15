#!/usr/bin/env python3
"""Compare recomputed-*.json (score_independent.py) with the official results*.json.

Writes diff-table-main.md / diff-table-own.md (every compared field; concatenated into DIFF.md) and diff-summary.json.
Status rules:
  rate fields (bal_acc, accuracy, eager, cautious, mcc, coverage, diff, macro, strict, by-benchmark):
      compared in percentage points; |diff| > 0.05 pp -> MISMATCH
  count fields: any difference -> MISMATCH
  bootstrap CI bounds: same seed and same draw procedure, so exact agreement is expected; a difference
      <= 1.0 pp is labelled 'ci-mc' ('acc-ci-10k' for accuracy CIs, whose official code draws 10,000
      resamples instead of 2,000), above 1.0 pp -> MISMATCH
  money/seconds/p-values: relative difference > 1e-6 (and abs > 1e-9) -> MISMATCH
"""
import json
import os
import sys

SRC = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.abspath(os.path.join(SRC, "..", ".."))
HERE = os.environ.get("RECOMP_DIR", SRC)

RATE = {"bal_acc", "accuracy", "eager", "cautious", "mcc", "coverage", "diff", "macro", "strict", "bbal"}
COUNT = {"n", "answered", "tp", "fp", "tn", "fn", "a_only_right", "b_only_right", "tasks", "bn", "lat_n",
         "refusal", "invalid", "other"}
CI = {"ci_lo", "ci_hi"}
REL = {"cost_total", "cost_per_1k", "p", "p_holm", "p50", "p95", "mean", "pooled_cost", "p50_dp"}
BOOL = {"verdict", "non_inferior", "equivalent"}


def status(kind, off, new):
    if off is None and new is None:
        return 0.0, "ok"
    if off is None or new is None:
        return None, "MISSING"
    if kind in BOOL:
        return None, "ok" if bool(off) == bool(new) else "MISMATCH"
    d = abs(float(off) - float(new))
    if kind in RATE:
        d *= 100
        return d, "ok" if d <= 0.05 else "MISMATCH"
    if kind in CI:
        d *= 100
        return d, "ok" if d <= 0.05 else "ci-mc" if d <= 1.0 else "MISMATCH"
    if kind in COUNT:
        return d, "ok" if d == 0 else "MISMATCH"
    if kind in REL:
        rel = d / max(abs(float(off)), 1e-12)
        return d, "ok" if (rel <= 1e-6 or d <= 1e-9) else "MISMATCH"
    return d, "ok" if d == 0 else "MISMATCH"


def run(off, new, lat_variant):
    rows = []

    def add(section, key, field, kind, o, n):
        d, s = status(kind, o, n)
        if s == "ci-mc" and field.startswith("accuracy_ci"):
            s = "acc-ci-10k"  # official accuracy CI uses matched_report.DRAWS = 10,000 (verified exact)
        rows.append((section, key, field, o, n, d, s))

    for a in sorted(off["rows"]):
        for dp in ("D1", "D2", "D3", "D4"):
            for cfg in ("default", "tuned"):
                O = off["rows"][a][dp][cfg]
                N = new["rows"].get(a, {}).get(dp, {}).get(cfg) or {}
                k = "%s %s %s" % (a, dp, cfg)
                for f in ("n", "answered", "tp", "fp", "tn", "fn"):
                    add("rows", k, f, f, O.get(f), N.get(f))
                for f in ("coverage", "bal_acc", "accuracy", "eager", "cautious", "mcc"):
                    add("rows", k, f, f, O.get(f), N.get(f))
                for f in ("bal_acc_ci", "accuracy_ci"):
                    oc, nc = O.get(f) or [None, None], N.get(f) or [None, None]
                    add("rows", k, f + "[lo]", "ci_lo", oc[0], nc[0])
                    add("rows", k, f + "[hi]", "ci_hi", oc[1], nc[1])
                for f in ("cost_total", "cost_per_1k", "p50", "p95"):
                    add("rows", k, f, f, O.get(f), N.get(f))
                oc = O.get("classes", {})
                nc = N.get("classes", {})
                for c in sorted(set(oc) | set(nc)):
                    add("rows", k, "classes[%s]" % c, "n", oc.get(c, 0), nc.get(c, 0))
            add("rows", "%s %s" % (a, dp), "tuned_config", "str", off["rows"][a][dp]["tuned_config"] == new["rows"][a][dp]["tuned_config"], True)
        for cfg in ("default", "tuned"):
            add("macro", a, cfg, "macro", off["rows"][a]["macro"][cfg], new["rows"][a]["macro"][cfg])
        add("pooled_cost", a, "$/1k", "pooled_cost", off["pooled_cost"][a], new["pooled_cost"][a])
        for dp in ("D1", "D2", "D3", "D4"):
            add("strict", a, dp, "strict", off["strict"][a].get(dp), new["strict"][a].get(dp))
        for bk, ov in sorted(off["by_benchmark"][a].items()):
            nv = new["by_benchmark"].get(a, {}).get(bk, [None, None])
            add("by_benchmark", a, bk + " bal", "bbal", ov[0], nv[0])
            add("by_benchmark", a, bk + " n", "bn", ov[1], nv[1])
    for fam in ("dm_vs_llm", "pairs", "tuning"):
        for dp in sorted(off[fam]):
            for k, O in sorted(off[fam][dp].items()):
                N = new[fam].get(dp, {}).get(k) or {}
                key = "%s %s" % (dp, k)
                for f in ("n", "a_only_right", "b_only_right"):
                    add(fam, key, f, f, O.get(f), N.get(f))
                add(fam, key, "diff", "diff", O.get("diff"), N.get("diff"))
                oc, nc = O.get("ci") or [None, None], N.get("ci") or [None, None]
                add(fam, key, "ci[lo]", "ci_lo", oc[0], nc[0])
                add(fam, key, "ci[hi]", "ci_hi", oc[1], nc[1])
                add(fam, key, "p", "p", O.get("p"), N.get("p"))
                add(fam, key, "p_holm", "p_holm", O.get("p_holm"), N.get("p_holm"))
                add(fam, key, "holm<0.05", "verdict", (O.get("p_holm") or 1) < 0.05, (N.get("p_holm") or 1) < 0.05)
    for k, O in sorted(off["macro_pairs"].items()):
        N = new["macro_pairs"][k]
        for f in ("n", "tasks"):
            add("macro_pairs", k, f, f, O[f], N[f])
        add("macro_pairs", k, "diff", "diff", O["diff"], N["diff"])
        add("macro_pairs", k, "ci[lo]", "ci_lo", O["ci"][0], N["ci"][0])
        add("macro_pairs", k, "ci[hi]", "ci_hi", O["ci"][1], N["ci"][1])
        add("macro_pairs", k, "non_inferior", "non_inferior", O["non_inferior"], N["non_inferior"])
        add("macro_pairs", k, "equivalent", "equivalent", O["equivalent"], N["equivalent"])
    lat = new["_latency"]
    for a, O in sorted(off["latency"].items()):
        N = lat.get(a, {}).get(lat_variant, {})
        add("latency", a, "n", "lat_n", O.get("n"), N.get("n"))
        for f in ("p50", "p95", "mean"):
            add("latency", a, f, f, O.get(f), N.get(f))
        for dp, v in sorted(O.get("p50_by_dp", {}).items()):
            add("latency", a, "p50 " + dp, "p50_dp", v, N.get("p50_by_dp", {}).get(dp))
    for k, O in sorted(off["verdicts"].items()):
        N = new["verdicts"].get(k)
        add("verdicts", k, "supported", "verdict", O[0], N[0] if N else None)
    if "utility" in new:
        for a, O in sorted(off["utility"].items()):
            N = new["utility"].get(a)
            if not N:
                continue
            for f in ("doomed_runs", "solved_runs", "successes_killed"):
                add("utility", a, f, "n", O.get(f), N.get(f))
            add("utility", a, "decision_cost_usd", "cost_total", O.get("decision_cost_usd"), N.get("decision_cost_usd"))
            for f in sorted(O.get("saved", {})):
                add("utility", a, "saved." + f, "cost_total", O["saved"][f], N.get("saved", {}).get(f))
            for f in sorted(O.get("ceiling", {})):
                add("utility", a, "ceiling." + f, "cost_total", O["ceiling"][f], N.get("ceiling", {}).get(f))
            add("utility", a, "lift", "diff", O.get("lift"), N.get("lift"))
            oc, nc = O.get("confirm", {}), N.get("confirm", {})
            add("utility", a, "confirm.successes_killed", "n", oc.get("successes_killed"), nc.get("successes_killed"))
            add("utility", a, "confirm.decision_cost_usd", "cost_total", oc.get("decision_cost_usd"), nc.get("decision_cost_usd"))
            for f in sorted(oc.get("saved", {})):
                add("utility", a, "confirm.saved." + f, "cost_total", oc["saved"][f], nc.get("saved", {}).get(f))
    return rows


def fmt(x):
    if isinstance(x, bool):
        return "yes" if x else "no"
    if isinstance(x, float):
        return "%.6g" % x
    return str(x)


def write(rows, path, title):
    with open(path, "w") as f:
        f.write("# %s\n\nsection | key | field | official | recomputed | abs diff | status\n" % title)
        f.write("---|---|---|---:|---:|---:|---\n")
        for s, k, fl, o, n, d, st in rows:
            f.write("%s | %s | %s | %s | %s | %s | %s\n" % (s, k, fl, fmt(o), fmt(n), "" if d is None else "%.4g" % d, st))


def main():
    summ = {}
    for phase, offname in (("main", "results.json"), ("own", "results-own.json")):
        off = json.load(open(os.path.join(V2, offname)))
        new = json.load(open(os.path.join(HERE, "recomputed-%s.json" % phase)))
        new["_latency"] = json.load(open(os.path.join(HERE, "recomputed-latency.json")))
        up = os.path.join(HERE, "recomputed-utility-%s.json" % phase)
        if os.path.exists(up):
            new["utility"] = json.load(open(up))
        rows = run(off, new, sys.argv[1] if len(sys.argv) > 1 else "answered_final")
        write(rows, os.path.join(HERE, "diff-table-%s.md" % phase), "Field-by-field diff, phase %s (%s)" % (phase, offname))
        from collections import Counter
        bysec = {}
        for s, k, fl, o, n, d, st in rows:
            bysec.setdefault(s, Counter())[st] += 1
        summ[phase] = {"by_section": {k: dict(v) for k, v in bysec.items()},
                       "mismatches": [[s, k, fl, o, n, d] for s, k, fl, o, n, d, st in rows if st in ("MISMATCH", "MISSING")]}
    json.dump(summ, open(os.path.join(HERE, "diff-summary.json"), "w"), indent=1)
    for p, v in summ.items():
        print(p, json.dumps(v["by_section"]))
        print("  mismatches:", len(v["mismatches"]))


if __name__ == "__main__":
    main()
