"""REV-22 (exploratory, post hoc, 2026-12-17): stability of the stratified D4 balanced accuracy.

The registered D4 BA is the unweighted mean over the eight scored (benchmark, checkpoint) strata; in a
bootstrap resample a stratum that lacks one outcome is left out (results21.ba). For each model's
registered D4 interval (results21.boot: task-clustered, 2,000 resamples, seed 21031, the model's
answered test cases under its locked configuration) this counts, per stratum, the resamples in which
the stratum was dropped -- the resamples are exactly the registered ones, because the counting
statistic is evaluated on the same draws as results21.ba. It also reports a case-weighted D4 mean
(stratum BAs weighted by the stratum's number of cases in the sample) with its interval on the same
resamples, and whether any upper bound exceeds the H3 bar of 70 under case weighting.

    python3 paper/manuscript/ieee-access/pipeline/stage4/analyses/d4_strata.py
"""
import statistics
from collections import Counter, defaultdict

from _fam_common import NOTE, X, dump, load, fin


def per_stratum(rows):
    by = defaultdict(lambda: [0, 0, 0, 0])
    for _, st, t, p in rows:
        c = by[st]
        if t:
            c[0] += 1; c[1] += p
        else:
            c[2] += 1; c[3] += not p
    return by


def weighted(rows):
    by = per_stratum(rows)
    vals = [((c[1] / c[0] + c[3] / c[2]) / 2, c[0] + c[2]) for c in by.values() if c[0] and c[2]]
    if not vals:
        return None
    return sum(v * w for v, w in vals) / sum(w for _, w in vals)


def main():
    d = load()
    res, scored = d["res"], d["scored"]
    strata = sorted(scored, key=str)
    out = {"note": NOTE, "strata": [list(s) for s in strata], "models": {}}
    for a in sorted(d["asked"]):
        cases = [d["by_case"][c] for c in sorted(d["asked"][a]) if d["by_case"][c]["dp"] == "D4"]
        rows = X.rows_of(cases, fin(d, a, "D4"), scored)
        drops = Counter()
        draws_seen = [0]

        def stat(sample):  # same value as X.ba; records which scored strata were dropped in this resample
            by = per_stratum(sample)
            draws_seen[0] += 1
            for s in strata:
                c = by.get(s)
                if not c or not c[0] or not c[2]:
                    drops["|".join(map(str, s))] += 1
            return X.ba(sample)

        reg_draws = X.boot(rows, stat)
        w_draws = X.boot(rows, weighted)
        reg_ci = X.interval(reg_draws)
        sizes = {"|".join(map(str, s)): sum(1 for r in rows if r[1] == s) for s in strata}
        out["models"][a] = {
            "ba": X.ba(rows), "ba_ci": reg_ci, "registered_ci": res["table"][a]["D4"]["tuned"]["bal_acc_ci"],
            "drops": {k: drops.get(k, 0) for k in sizes}, "stratum_cases": sizes,
            "case_weighted": weighted(rows), "case_weighted_ci": X.interval(w_draws), "draws": draws_seen[0]}
    m = out["models"]
    out["reproduces_registered_ci"] = all(
        abs(v["ba_ci"][0] - v["registered_ci"][0]) < 1e-12 and abs(v["ba_ci"][1] - v["registered_ci"][1]) < 1e-12 for v in m.values())
    out["max_drops_per_stratum"] = {k: max(v["drops"][k] for v in m.values()) for k in next(iter(m.values()))["drops"]}
    top = max(m, key=lambda a: m[a]["case_weighted_ci"][1])
    out["case_weighted_max_upper"] = {"model": top, "upper": m[top]["case_weighted_ci"][1]}
    out["case_weighted_any_upper_above_70"] = any(v["case_weighted_ci"][1] > X.BAR_H3 for v in m.values())
    out["case_weighted_max_point"] = max((v["case_weighted"], a) for a, v in m.items())
    p = lambda x: f"{100 * x:.1f}"  # noqa: E731
    L = ["# REV-22: D4 strata dropped in the bootstrap, and a case-weighted D4 mean (exploratory)", "", NOTE + ".", "",
         f"Recomputed stratified intervals equal the registered ones: {'yes' if out['reproduces_registered_ci'] else 'NO'}.", "",
         "Largest number of the 2,000 resamples in which a stratum was dropped (over the 16 models): "
         + ", ".join(f"{k} {v}" for k, v in out["max_drops_per_stratum"].items()) + ".", "",
         "| Model | Registered D4 BA [95% CI] | Case-weighted D4 BA [95% CI] | Resamples with a stratum dropped (per stratum) |",
         "|---|---:|---:|---|"]
    for a in sorted(m, key=lambda a: -m[a]["ba"]):
        v = m[a]
        L.append(f"| {a} | {p(v['ba'])} [{p(v['ba_ci'][0])}, {p(v['ba_ci'][1])}] | {p(v['case_weighted'])} "
                 f"[{p(v['case_weighted_ci'][0])}, {p(v['case_weighted_ci'][1])}] | "
                 + ", ".join(f"{k} {n}" for k, n in v["drops"].items() if n) + " |")
    L += ["", f"Stratum sizes (test cases, first model): " + ", ".join(f"{k} {n}" for k, n in next(iter(m.values()))["stratum_cases"].items()) + ".",
          f"Highest case-weighted upper bound: {top} {p(out['case_weighted_max_upper']['upper'])}; any above 70: "
          f"{'yes' if out['case_weighted_any_upper_above_70'] else 'no'}."]
    dump("d4_strata", out, "\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
