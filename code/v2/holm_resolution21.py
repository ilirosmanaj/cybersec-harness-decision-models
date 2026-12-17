"""Exploratory, post hoc: resolution of the bootstrap p-values behind the registered Holm families.

Written on 2026-12-17 in response to peer review (Stage 3 roadmap REV-17/REV-18). Not registered;
no registered verdict or registered count changes. The registered result (results.json, RESULTS.md)
stays as frozen at tag v2.1-freeze.

Why: the registered pairwise p-value is 2 x the smaller share of the B = 2,000 bootstrap resamples
on either side of zero (results21.paired). Its smallest non-zero value is 2/2,000 = 0.001, and it is
exactly 0 when no resample crosses zero. Holm over the 156 decision-model-vs-LLM comparisons needs
p < 0.05/156 = 0.00032 at its first step, so with B = 2,000 only comparisons with p = 0 can pass the
early steps. This script rebuilds the three registered Holm families exactly as results21.analyse()
does (same cases, same locked configurations, same statistic, same Random(21031) per comparison, so
the first 2,000 draws equal the registered ones) with B resamples, and reports

- p_registered_formula = 2 * min(#{d <= 0}, #{d >= 0}) / len(d)       (the registered formula)
- p_exploratory        = min(1, 2 * (min(#{d <= 0}, #{d >= 0}) + 1) / (len(d) + 1))

Holm is applied within each family (compare.holm). With --draws 2000 the registered-formula p and
Holm p must reproduce results.json exactly (checked; counts 20 / 7 / 1).

    python3 -m v2.holm_resolution21 --draws 2000 --out-json /tmp/x.json      # reproduction check
    python3 -m v2.holm_resolution21 --draws 100000 --check-draws 2000        # writes HOLM-RESOLUTION.*
"""

import argparse
import json
import multiprocessing as mp
import time
from pathlib import Path

from v2 import compare as K
from v2 import instances as I
from v2 import results21 as X
from v2 import schema

FAMILIES = ("dm_vs_llm", "tuning", "pairs")
_JOBS = {}  # key -> (rows, diff_name); filled in the parent before the fork


def build_jobs():
    """Rows of every comparison in the three registered families, built as results21.analyse() does."""
    inst = I.read(I.OUT)
    test_cases = [r for r in inst if r["split"] == "test"]
    by_case = {r["case_id"]: r for r in test_cases}
    scored = X.scored_strata(test_cases)
    finals, _cost, asked = X.load_phase(["main"], by_case)
    locked = json.loads((schema.STUDY / "locked-configs.json").read_text())
    arms = sorted(asked)
    dms = [a for a in X.DMS if a in asked]
    llms = [a for a in X.LLMS if a in asked]

    def cases_of(a, b, dp):
        return [by_case[c] for c in sorted(asked[a] & asked[b]) if by_case[c]["dp"] == dp]

    jobs = {}
    for dp in I.DPS:
        for d in dms:
            for l in llms:
                rows = X.paired_rows(cases_of(d, l, dp), finals[(d, X.locked_key(locked, d, dp))],
                                     finals[(l, X.locked_key(locked, l, dp))], scored)
                if rows:
                    jobs[("dm_vs_llm", f"{dp}|{d}|{l}")] = (rows, "diff")
        for a in arms:
            tk = X.locked_key(locked, a, dp)
            cases = [by_case[c] for c in sorted(asked[a]) if by_case[c]["dp"] == dp]
            if tk != X.DEFAULT and cases:
                rows = X.paired_rows(cases, finals[(a, tk)], finals[(a, X.DEFAULT)], scored)
                if rows:
                    jobs[("tuning", f"{dp}|{a}")] = (rows, "diff")
    for d, l in X.PAIRS:
        rows = []
        for dd in I.DPS:
            rows += [(t, (dd, st), y, pa, pb) for t, st, y, pa, pb in
                     X.paired_rows(cases_of(d, l, dd), finals[(d, X.locked_key(locked, d, dd))],
                                   finals[(l, X.locked_key(locked, l, dd))], scored)]
        jobs[("pairs", f"{d} vs {l}")] = (rows, "macro")
    return jobs


def run_one(args):
    key, draws = args
    rows, dname = _JOBS[key]
    diff = X._diff if dname == "diff" else X._macro_diff
    X.DRAWS = draws  # boot() reads the module-level DRAWS; Random(SEED) is re-seeded per comparison
    point = diff(rows)
    d = X.boot(rows, diff)
    le, ge = sum(x <= 0 for x in d), sum(x >= 0 for x in d)
    tail = min(le, ge)
    return key, {"n": len(rows), "tasks": len({r[0] for r in rows}), "diff": point, "draws_used": len(d),
                 "tail_count": tail,
                 "p_registered_formula": min(1.0, 2 * tail / len(d)),
                 "p_exploratory": min(1.0, 2 * (tail + 1) / (len(d) + 1))}


def compute(draws, workers):
    keys = sorted(_JOBS)
    if workers > 1:
        with mp.get_context("fork").Pool(workers) as pool:
            out = dict(pool.map(run_one, [(k, draws) for k in keys], chunksize=1))
    else:
        out = dict(run_one((k, draws)) for k in keys)
    fam = {f: {} for f in FAMILIES}
    for (f, k), v in out.items():
        fam[f][k] = v
    for f, rows in fam.items():
        for pk, hk in (("p_registered_formula", "p_holm_registered_formula"), ("p_exploratory", "p_holm_exploratory")):
            adj = K.holm({k: v[pk] for k, v in rows.items()})
            for k in rows:
                rows[k][hk] = adj[k]
    return fam


def summarise(fam, pkey):
    """Significant comparisons (Holm < 0.05 on pkey) with direction, decision and driving pairs."""
    hk = "p_holm_" + pkey.replace("p_", "", 1)
    out = {}
    for f, rows in fam.items():
        sig = {k: v for k, v in rows.items() if v[hk] < 0.05}
        s = {"comparisons": len(rows), "significant": len(sig),
             "favour_decision_model": sum(v["diff"] > 0 for v in sig.values()),
             "favour_llm": sum(v["diff"] < 0 for v in sig.values()),
             "list": {k: {"diff": v["diff"], "p": v[pkey], "p_holm": v[hk]} for k, v in sorted(sig.items(), key=lambda kv: kv[1][pkey])}}
        if f == "dm_vs_llm":
            s["by_decision"] = {dp: sum(k.startswith(dp + "|") for k in sig) for dp in I.DPS}
            s["by_decision_favour_dm"] = {dp: sum(k.startswith(dp + "|") and v["diff"] > 0 for k, v in sig.items()) for dp in I.DPS}
            s["decision1_on_D2"] = sum(k.startswith("D2|decision-1|") for k in sig)
            s["against_gpt6_sol"] = sum(k.endswith("|gpt-6-sol") for k in sig)
            s["decision1_D2_or_gpt6_sol"] = sum(k.startswith("D2|decision-1|") or k.endswith("|gpt-6-sol") for k in sig)
            s["other"] = sorted(k for k in sig if not (k.startswith("D2|decision-1|") or k.endswith("|gpt-6-sol")))
            s["by_decision_model"] = {d: sum(k.split("|")[1] == d for k in sig) for d in X.DMS}
        if f == "tuning":
            s["by_direction_note"] = "diff = tuned minus default; favour_decision_model/favour_llm not meaningful here"
            s["tuned_better"] = sum(v["diff"] > 0 for v in sig.values())
            s["default_better"] = sum(v["diff"] < 0 for v in sig.values())
        out[f] = s
    return out


def reproduction_check(fam2000):
    """Registered-formula p and Holm p at B = 2,000 versus results.json (exact equality)."""
    R = json.loads((schema.STUDY / "results.json").read_text())["families"]
    mism = []
    for f, rows in fam2000.items():
        if set(rows) != set(R[f]):
            mism.append(f"{f}: comparison keys differ")
            continue
        for k, v in rows.items():
            if v["p_registered_formula"] != R[f][k]["p"] or v["p_holm_registered_formula"] != R[f][k]["p_holm"] \
                    or v["diff"] != R[f][k]["diff"]:
                mism.append(f"{f}|{k}")
    counts = {f: sum(v["p_holm_registered_formula"] < 0.05 for v in rows.values()) for f, rows in fam2000.items()}
    reg = {f: sum(v["p_holm"] < 0.05 for v in R[f].values()) for f in R}
    return {"pass": not mism and counts == reg == {"dm_vs_llm": 20, "tuning": 7, "pairs": 1},
            "mismatches": mism, "counts_recomputed": counts, "counts_results_json": reg}


def report(res):
    B = res["draws"]
    reg, ex = res["summary_registered_formula_B2000"], res["summary_exploratory"]
    L = ["# Study v2.1: resolution of the Holm-corrected bootstrap p-values (exploratory, post hoc)", "",
         "Exploratory, post hoc, written 2026-12-17 in response to review (Stage 3 roadmap REV-17, REV-18). "
         "Not registered; no registered verdict or registered count changes. The registered result is in "
         "`RESULTS.md` / `results.json` (20 of 156 decision-model-versus-LLM comparisons Holm-significant). "
         "Script: `code/v2/holm_resolution21.py`.", "",
         "## Why", "",
         "The registered p-value is 2 × the smaller share of the 2,000 task-clustered bootstrap resamples on either "
         "side of zero. Its smallest non-zero value is 2/2,000 = 0.001, and it is exactly 0 when no resample crosses "
         "zero. Holm over 156 comparisons needs p < 0.05/156 ≈ 0.00032 at its first step (0.05/57 ≈ 0.00088 for the "
         "tuning family), so with 2,000 resamples only comparisons with p = 0 can pass the early steps. Here every "
         f"family is rebuilt exactly as `results21.analyse()` builds it, with B = {B:,} resamples (same seed 21031 "
         "per comparison, so the first 2,000 resamples are the registered ones), and p is computed as "
         "min(1, 2 (b + 1)/(B + 1)), b = the smaller number of resamples on either side of zero. The smallest "
         f"attainable p is then 2/(B + 1) = {2 / (B + 1):.1e}.", "",
         "## Reproduction check (B = 2,000, registered formula)", "",
         f"Recomputed p and Holm p equal `results.json` exactly for every comparison: **{'pass' if res['reproduction_B2000']['pass'] else 'FAIL'}** "
         f"(significant: {res['reproduction_B2000']['counts_recomputed']}).", "",
         "## Counts (Holm < 0.05 within each family)", "",
         "| Family | Comparisons | Registered (B = 2,000) | Exploratory (B = %s, p = 2(b+1)/(B+1)) | Exploratory: favour decision model / LLM |" % f"{B:,}",
         "|---|---:|---:|---:|---|"]
    for f in FAMILIES:
        e = ex[f]
        dirs = (f"{e['favour_decision_model']} / {e['favour_llm']}" if f != "tuning"
                else f"tuned better {e['tuned_better']} / default better {e['default_better']}")
        L.append(f"| {f} | {e['comparisons']} | {reg[f]['significant']} | {e['significant']} | {dirs} |")
    e = ex["dm_vs_llm"]
    L += ["", "Decision model vs LLM, exploratory: by decision " + ", ".join(f"{dp} {n}" for dp, n in e["by_decision"].items())
          + f"; Decision-1 on D2: {e['decision1_on_D2']}; against GPT-6 Sol: {e['against_gpt6_sol']}; "
          f"either: {e['decision1_D2_or_gpt6_sol']}; other: {', '.join(e['other']) or 'none'}.", ""]
    for f in FAMILIES:
        L += [f"### Significant comparisons, {f} (exploratory, B = {B:,})", "",
              "| Comparison | Difference (pts) | p | Holm p | Registered p (B = 2,000) | Registered Holm p |", "|---|---:|---:|---:|---:|---:|"]
        R = res["families_B2000"][f]
        for k, v in ex[f]["list"].items():
            L.append(f"| {k} | {100 * v['diff']:+.2f} | {v['p']:.2e} | {v['p_holm']:.4f} | {R[k]['p_registered_formula']:.3f} | "
                     f"{R[k]['p_holm_registered_formula']:.3f} |")
        L.append("")
    L += ["Difference: first-named minus second-named model (dm_vs_llm: decision model minus LLM; tuning: tuned minus "
          "default; pairs: decision model minus base LLM), balanced accuracy points.", ""]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--draws", type=int, default=100000)
    ap.add_argument("--check-draws", type=int, default=2000, help="also run the B = 2,000 reproduction check")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out-md", default=str(schema.STUDY / "HOLM-RESOLUTION.md"))
    ap.add_argument("--out-json", default=str(schema.STUDY / "HOLM-RESOLUTION.json"))
    a = ap.parse_args(argv)
    t0 = time.time()
    _JOBS.update(build_jobs())
    fam2000 = compute(2000, a.workers)
    check = reproduction_check(fam2000)
    print("reproduction check:", check["pass"], check["counts_recomputed"], flush=True)
    assert check["pass"], check
    famB = fam2000 if a.draws == 2000 else compute(a.draws, a.workers)
    res = {"note": "exploratory, post hoc, written 2026-12-17 in response to review; no registered verdict changes",
           "draws": a.draws, "seed": X.SEED, "p_exploratory_formula": "min(1, 2*(min(#<=0,#>=0)+1)/(len(d)+1))",
           "p_registered_formula": "min(1, 2*min(#<=0,#>=0)/len(d))",
           "holm_step1_threshold": {"dm_vs_llm": 0.05 / 156, "tuning": 0.05 / 57, "pairs": 0.05 / 2},
           "min_nonzero_registered_p_B2000": 2 / 2000, "min_exploratory_p": 2 / (a.draws + 1),
           "reproduction_B2000": check,
           "summary_registered_formula_B2000": summarise(fam2000, "p_registered_formula"),
           "summary_exploratory_B2000": summarise(fam2000, "p_exploratory"),
           "summary_exploratory": summarise(famB, "p_exploratory"),
           "summary_registered_formula_B": summarise(famB, "p_registered_formula"),
           "families_B2000": fam2000, "families": famB, "runtime_s": None}
    res["runtime_s"] = time.time() - t0
    Path(a.out_json).write_text(json.dumps(res, indent=1, sort_keys=True, default=str) + "\n")
    Path(a.out_md).write_text(report(res) + f"\nRuntime: {res['runtime_s']:.0f} s.\n")
    print(Path(a.out_md).read_text()[:3000])


if __name__ == "__main__":
    main()
