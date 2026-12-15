#!/usr/bin/env python3
"""Extra audit diagnostics on top of score_independent.py outputs.

1. Holm per DP (official reading) vs Holm across all four DPs of a family: which significance calls flip.
2. H7 under a per-model reading (model cautious on both D2 and D4) vs the official per-cell count.
3. H5 under the equivalence reading (95% CI inside +/-3) vs non-inferiority (lower bound > -3).
4. Mistral Large 15% subsample: every model's tuned bal. acc. restricted to Mistral's cases, so the
   'best LLM' claims (H1 D1) can be compared on identical cases.
5. Bootstrap CI stability: seed 21031 vs a second seed; and official vs recomputed CI bounds.
Writes extra-checks.json.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score_independent as S  # noqa: E402

HERE = S.HERE
DPS = S.DPS


def ci_stats(off_rows, a_rows, b_rows):
    """max/mean abs differences (pp) of CI bounds for the per-cell bal_acc and accuracy CIs."""
    out = {}
    for f in ("bal_acc_ci", "accuracy_ci"):
        d_seed, d_off = [], []
        for a in a_rows:
            for dp in DPS:
                for cfg in ("default", "tuned"):
                    x = a_rows[a][dp][cfg][f]
                    y = b_rows[a][dp][cfg][f]
                    o = off_rows[a][dp][cfg][f]
                    for i in (0, 1):
                        if x[i] is not None and y[i] is not None:
                            d_seed.append(abs(x[i] - y[i]) * 100)
                        if x[i] is not None and o[i] is not None:
                            d_off.append(abs(x[i] - o[i]) * 100)
        d_seed.sort()
        d_off.sort()
        out[f] = {"seed_vs_seed2": {"max_pp": d_seed[-1], "median_pp": d_seed[len(d_seed) // 2],
                                    "p95_pp": d_seed[int(0.95 * (len(d_seed) - 1))], "n": len(d_seed)},
                  "official_vs_recomputed": {"max_pp": d_off[-1], "median_pp": d_off[len(d_off) // 2],
                                             "p95_pp": d_off[int(0.95 * (len(d_off) - 1))], "n": len(d_off)}}
    return out


def pair_ci_stats(off, a, b):
    d_seed, d_off, flips_seed, flips_off = [], [], [], []
    for fam in ("dm_vs_llm", "pairs", "tuning"):
        for dp in DPS:
            for k, v in a[fam][dp].items():
                w, o = b[fam][dp][k], off[fam][dp].get(k)
                for i in (0, 1):
                    d_seed.append(abs(v["ci"][i] - w["ci"][i]) * 100)
                    if o:
                        d_off.append(abs(v["ci"][i] - o["ci"][i]) * 100)
                excl = lambda c: c[0] > 0 or c[1] < 0
                if excl(v["ci"]) != excl(w["ci"]):
                    flips_seed.append([fam, dp, k, v["ci"], w["ci"]])
                if o and excl(v["ci"]) != excl(o["ci"]):
                    flips_off.append([fam, dp, k, v["ci"], o["ci"]])
    d_seed.sort()
    d_off.sort()
    return {"seed_vs_seed2_max_pp": d_seed[-1], "seed_vs_seed2_median_pp": d_seed[len(d_seed) // 2],
            "official_vs_recomputed_max_pp": d_off[-1], "official_vs_recomputed_median_pp": d_off[len(d_off) // 2],
            "ci_excludes_zero_flips_seed2": flips_seed, "ci_excludes_zero_flips_vs_official": flips_off}


def holm_flips(res):
    flips = []
    count = {}
    for fam in ("dm_vs_llm", "pairs", "tuning"):
        n1 = n2 = 0
        for dp in DPS:
            for k, v in res[fam][dp].items():
                s1, s2 = v["p_holm"] < 0.05, v["p_holm_all_dps"] < 0.05
                n1 += s1
                n2 += s2
                if s1 != s2:
                    flips.append([fam, dp, k, v["p"], v["p_holm"], v["p_holm_all_dps"]])
        count[fam] = {"significant_holm_per_dp": n1, "significant_holm_all_dps": n2}
    return {"counts": count, "flips": flips}


def h7_models(res):
    rows = res["rows"]
    both = [a for a in rows if all(rows[a][dp]["tuned"]["cautious"] > rows[a][dp]["tuned"]["eager"] for dp in ("D2", "D4"))]
    per = {dp: [a for a in rows if rows[a][dp]["tuned"]["cautious"] > rows[a][dp]["tuned"]["eager"]] for dp in ("D2", "D4")}
    return {"models_cautious_on_both": len(both), "of": len(rows), "models": both,
            "D2_cautious": len(per["D2"]), "D4_cautious": len(per["D4"])}


def mistral_restricted(recs, inst, phase):
    P = S.Phase(recs, inst, phase, 0, S.SEED)
    sub = {}
    for dp in DPS:
        sub[dp] = set(P.cell_records("mistral-large", dp, P.tuned_cfg("mistral-large", dp)))
    out = {}
    for a in P.arms:
        out[a] = {}
        for dp in DPS:
            fin = P.cell_records(a, dp, P.tuned_cfg(a, dp))
            items = []
            for cid in sub[dp]:
                r = fin.get(cid)
                if r is None:
                    continue
                ans = P.answer(r)
                if ans is None:
                    continue
                items.append((1 if inst[cid]["label"] == "yes" else 0, ans))
            out[a][dp] = [S.bal(S.counts(items)), len(items)]
    return out


def main():
    res = {}
    for phase, offname in (("main", "results.json"), ("own", "results-own.json")):
        off = json.load(open(os.path.join(S.V2, offname)))
        a = json.load(open(os.path.join(HERE, "recomputed-%s.json" % phase)))
        seed2 = [f for f in os.listdir(HERE) if f.startswith("recomputed-%s-seed" % phase)]
        r = {"holm": holm_flips(a), "h7_per_model": h7_models(a),
             "h5": {k: {"diff": v["diff"], "ci": v["ci"], "non_inferior": v["non_inferior"], "equivalent": v["equivalent"],
                        "official_verdict": off["verdicts"]["H5 " + k][0]} for k, v in a["macro_pairs"].items()}}
        if seed2:
            b = json.load(open(os.path.join(HERE, seed2[0])))
            r["ci_stability"] = ci_stats(off["rows"], a["rows"], b["rows"])
            r["pair_ci_stability"] = pair_ci_stats(off, a, b)
            r["macro_pairs_seed2"] = {k: v["ci"] for k, v in b["macro_pairs"].items()}
            r["verdicts_seed2_differ"] = {k: [a["verdicts"][k], b["verdicts"][k]] for k in a["verdicts"]
                                          if a["verdicts"][k][0] != b["verdicts"][k][0]}
        res[phase] = r
    cache = sys.argv[1] if len(sys.argv) > 1 else None
    if cache:
        recs = [S.Rec(t) for t in S.load_records(cache)]
        inst = S.load_instances(os.path.join(S.REPO, "data", "derived", "instances.jsonl"))
        res["main"]["mistral_subsample_restricted"] = mistral_restricted(recs, inst, "main")
    json.dump(res, open(os.path.join(HERE, "extra-checks.json"), "w"), indent=1, sort_keys=True)
    print(json.dumps({p: {k: v for k, v in r.items() if k in ("holm", "h7_per_model", "h5", "verdicts_seed2_differ")} for p, r in res.items()}, indent=1)[:6000])


if __name__ == "__main__":
    main()
