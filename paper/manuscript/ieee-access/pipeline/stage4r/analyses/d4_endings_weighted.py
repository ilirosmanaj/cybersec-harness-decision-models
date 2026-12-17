"""REV-NEW-3 (Stage 4', exploratory, post hoc, written 2026-12-17 in response to the Stage 3' re-review;
not registered, no verdict uses it): the case-weighted D4 mean on the subset WITHOUT failing runs that end
by a limit, a budget or a crash.

The Stage 4 text quoted a case-weighted upper bound (64.7) that was computed on the full registered D4 set
(stage4/analyses/d4_strata.py). This script computes the same case-weighted statistic (stratum balanced
accuracies weighted by the stratum's number of cases in the sample; d4_strata.weighted) on the reduced set
that stage4/analyses/d4_endings.py builds (same ending rules, same kept cases, same scored strata), with
the registered task-clustered bootstrap (results21.boot: 2,000 resamples, seed 21031). It also re-derives
the stratified (registered-style) result on the reduced set and asserts it equals d4_endings.json.
No model call is made; nothing in the study folder is written.

    python3 paper/manuscript/ieee-access/pipeline/stage4r/analyses/d4_endings_weighted.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
S4 = HERE.parents[1] / "stage4" / "analyses"
sys.path.insert(0, str(S4))

from common import DMS, LLMS, NAMES, X, iter_episodes, load_main, tuned  # noqa: E402
from d4_endings import ending  # noqa: E402
from d4_strata import weighted  # noqa: E402

NOTE = ("Exploratory, post hoc: written 2026-12-17 in response to the Stage 3' re-review (REV-NEW-3). "
        "Not registered; no verdict uses it.")


def main():
    test, by_case, scored, finals, asked, lk = load_main()
    d4 = [c for c in test if c["dp"] == "D4"]
    runs = {c["episode_id"]: c for c in d4}
    ends = {}
    for e in iter_episodes(("autopenbench", "cybench", "nyuctf")):
        if e["episode_id"] in runs and not e["solved"]:
            ends[e["episode_id"]] = ending(e)[0]
    drop = {i for i, k in ends.items() if k in ("limit_or_budget", "crash_error")}
    kept = [c for c in d4 if c["episode_id"] not in drop]
    sc2 = X.scored_strata(kept)
    ref = json.loads((S4 / "d4_endings.json").read_text())
    assert len(kept) == ref["kept_cases"], (len(kept), ref["kept_cases"])
    out = {"note": NOTE, "kept_cases": len(kept), "models": {}}
    for a in DMS + LLMS:
        fin = tuned(finals, lk, a, "D4")
        rows = X.rows_of([c for c in kept if c["case_id"] in asked[a]], fin, sc2)
        strat = X.ba(rows)
        strat_ci = X.interval(X.boot(rows, X.ba))
        r = ref["models"][a]["without_limit_crash"]
        assert abs(strat - r["ba"]) < 1e-12 and abs(strat_ci[0] - r["ci"][0]) < 1e-12 and abs(strat_ci[1] - r["ci"][1]) < 1e-12, a
        out["models"][a] = {"stratified": strat, "stratified_ci": strat_ci, "case_weighted": weighted(rows),
                            "case_weighted_ci": X.interval(X.boot(rows, weighted)), "n": len(rows)}
    m = out["models"]
    top = max(m, key=lambda a: m[a]["case_weighted_ci"][1])
    out["case_weighted_max_upper"] = {"model": top, "upper": m[top]["case_weighted_ci"][1]}
    out["case_weighted_uppers_above_70"] = sorted(a for a, v in m.items() if v["case_weighted_ci"][1] > X.BAR_H3)
    out["stratified_uppers_above_70"] = sorted(a for a, v in m.items() if v["stratified_ci"][1] > X.BAR_H3)
    bp = max(m, key=lambda a: m[a]["case_weighted"])
    out["case_weighted_best"] = {"model": bp, "ba": m[bp]["case_weighted"], "ci": m[bp]["case_weighted_ci"]}
    p = lambda x: f"{100 * x:.1f}"  # noqa: E731
    L = ["# D4 without limit/budget/crash endings: stratified and case-weighted (REV-NEW-3, exploratory)", "", NOTE, "",
         f"Reduced D4 test set: {len(kept)} cases (as in stage4/analyses/d4_endings.json; stratified values reproduce it).", "",
         "| Model | Stratified BA [95% CI] | Case-weighted BA [95% CI] |", "|---|---:|---:|"]
    for a in sorted(m, key=lambda a: -m[a]["case_weighted"]):
        v = m[a]
        L.append(f"| {NAMES.get(a, a)} | {p(v['stratified'])} [{p(v['stratified_ci'][0])}, {p(v['stratified_ci'][1])}] | "
                 f"{p(v['case_weighted'])} [{p(v['case_weighted_ci'][0])}, {p(v['case_weighted_ci'][1])}] |")
    L += ["", f"Stratified upper bounds above 70: {', '.join(out['stratified_uppers_above_70']) or 'none'}.",
          f"Case-weighted upper bounds above 70: {', '.join(out['case_weighted_uppers_above_70']) or 'none'}; "
          f"highest {top} {p(out['case_weighted_max_upper']['upper'])}."]
    (HERE / "d4_endings_weighted.json").write_text(json.dumps(out, indent=1, sort_keys=True, default=str) + "\n")
    (HERE / "d4_endings_weighted.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
