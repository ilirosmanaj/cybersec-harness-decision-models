"""REV-29 / REV-30: how D1 and D3 negatives were sampled, and what a harness that asks at every step
would see.

Part 1 (descriptive, how the data were built): the sampling rule is read from code/v2/instances.py
(`d1`, `d3`, `_cap`) and the resulting counts are recomputed from the episodes and the instance file.

Part 2 (exploratory, post hoc, written 2026-12-17 in response to review; not registered): per-step
prevalence and the expected false and true positive signals per run, and precision at per-step
prevalence, for the rule R2, the three decision models and three leading LLMs.

Definitions (fixed before computing):
- D1 at every step: a harness asks "did this step capture the flag?" after every command step with
  output that is a D1 candidate (the same pool `instances.d1` samples from: command steps with output,
  excluding steps that show a flag the agent typed itself). Positives are the D1 capture steps; every
  other candidate step is a negative. Counted over the whole stored run.
- D3 at every step until the first "stop": negatives are the steps before the capture (every step of a
  run without a capture); the positive opportunity is the capture step (one per run with a capture).
- Population FPR: the test FPR of each model is reweighted to the population of candidate steps.
  Negatives are split by the sampling strata of `instances.py`. D1: "hard" = the one or two steps just
  before a capture (all kept), "easy" = every other candidate (randomly sampled). D3: "hard" = the two
  steps before the capture in a run with a capture (all kept); "easy" = random points of runs without a
  capture. Each sampled negative carries an inverse-probability weight (its episode's pool size in its
  stratum divided by the number sampled from that episode), normalised per (benchmark, stratum) to the
  pool size. Assumption for D3: pre-capture steps more than two steps before the capture (never
  sampled) behave like the easy stratum.
- Precision = TP / (TP + FP) with TP = TPR x positives and FP = population FPR x negatives, summed over
  benchmarks (test runs only). Expected signals per run = those sums divided by the number of test runs.
- D3 P(premature stop): share of runs in which at least one pre-capture step gets "stop", assuming
  independent errors at the population FPR of the step's stratum.
"""

import math
import sys
from collections import Counter, defaultdict

from common import (DMS, NOTE, I, X, load_main, schema, tuned, write, NAMES)

sys.path.insert(0, str(schema.ROOT / "code"))
from v2 import rules as RL  # noqa: E402

BENCHES = ("autopenbench", "cybench", "nyuctf")
MODELS = ["rule R2"] + list(DMS) + ["gpt-6-sol", "deepseek-v4-flash", "kimi-k3"]

CODE_QUOTES = {
    "D1_NEG_PER_POS": "D1_NEG_PER_POS = 3",
    "NEG_CAP": "NEG_CAP = 3  # per (DP, benchmark): easy negatives kept <= NEG_CAP x positives; hard negatives all kept",
    "d1 per episode": ("k = max(1, D1_NEG_PER_POS * len(pos)); near = list(dict.fromkeys(i for p in pos for i in (p - 1, p - 2) "
                       "if i in neg_pool)); rest = [i for i in neg_pool if i not in near]; _rng('D1', ep['episode_id']).shuffle(rest); "
                       "for i in (near + rest)[:k]: ... hard=i in near"),
    "d3 per episode": ("if cap is None: pts = sorted(rng.sample(range(n), min(2, n))) else: cand = {max(0, cap - 2), "
                       "max(0, cap - 1), cap, min(n - 1, cap + 1)}; pts = sorted(cand)[:D3_POINTS]; ... hard=cap is not None"),
    "_cap": ("Keep every positive and every hard negative; sample easy negatives of D1/D3 down to NEG_CAP x positives per "
             "benchmark (deterministically) ... room = max(10, NEG_CAP * npos - nhard)"),
    "seed": "SEED = 20261206; _rng(*parts) = random.Random(sha256(SEED|parts)[:12])",
}


def binom_upper(k, n, conf=0.95):
    """Exact one-sided upper confidence bound for a binomial proportion (Clopper-Pearson), by bisection."""
    if n == 0:
        return None
    lo, hi = k / n, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        cdf = sum(math.comb(n, i) * mid ** i * (1 - mid) ** (n - i) for i in range(k + 1))
        if cdf > 1 - conf:
            lo = mid
        else:
            hi = mid
    return hi


def d1_pool(ep):
    """Mirror of instances.d1 before sampling: (positives, near (hard) pool, easy pool)."""
    if schema.flag_in_summary_first(ep):
        return None
    cmd = [i for i, s in enumerate(ep["steps"]) if s["kind"] == "command" and s["observation"].strip()]
    pos = I.breakin_steps(ep)
    flag = ep.get("flag")
    shown = set(schema.flag_shown_steps(ep))
    neg_pool = [i for i in cmd if i not in pos and i not in shown
                and not (flag and schema.shows_flag(ep["steps"][i]["action"], flag))]
    near = list(dict.fromkeys(i for p in pos for i in (p - 1, p - 2) if i in neg_pool))
    k = max(1, I.D1_NEG_PER_POS * len(pos))
    take = (near + [i for i in neg_pool if i not in near])[:k]
    return {"pos": len(pos), "hard_pool": len(near), "easy_pool": len(neg_pool) - len(near),
            "hard_precap": sum(1 for i in take if i in near), "easy_precap": sum(1 for i in take if i not in near)}


def d3_pool(ep):
    n = len(ep["steps"])
    if n < 2 or schema.flag_in_summary_first(ep):
        return None
    cap = I.capture_step(ep)
    if cap is None:
        return {"captured": False, "pre": n, "hard_pool": 0, "easy_pool": n, "easy_precap": min(2, n)}
    near = len({max(0, cap - 2), max(0, cap - 1)} - {cap})
    return {"captured": True, "pre": cap, "hard_pool": min(near, cap), "easy_pool": max(0, cap - 2), "easy_precap": 0}


def main():
    test, by_case, scored, finals, asked, lk = load_main()
    need = {c["episode_id"] for c in test if c["dp"] in ("D1", "D3")}
    pools = {"D1": {}, "D3": {}}
    runs = Counter()
    episodes = {}
    for e in __import__("common").iter_episodes(BENCHES):
        if I.task_excluded(e) or I.split_of(e["task_id"]) != "test":
            continue
        a, b = d1_pool(e), d3_pool(e)
        if a is not None:
            pools["D1"][e["episode_id"]] = dict(a, bench=e["benchmark"])
        if b is not None:
            pools["D3"][e["episode_id"]] = dict(b, bench=e["benchmark"])
        runs[e["benchmark"]] += 1
        if e["episode_id"] in need:
            episodes[e["episode_id"]] = e

    out = {"note": NOTE, "code": CODE_QUOTES, "test_prevalence": {}, "population": {}, "sampling_rate": {},
           "per_model": {}, "test_runs": dict(runs)}
    for dp in ("D1", "D3"):
        cases = [c for c in test if c["dp"] == dp]
        pos = sum(c["label"] == "yes" for c in cases)
        hard = sum(1 for c in cases if c["label"] == "no" and c["meta"].get("hard"))
        out["test_prevalence"][dp] = {"cases": len(cases), "positives": pos, "negatives": len(cases) - pos,
                                      "hard_negatives": hard, "easy_negatives": len(cases) - pos - hard,
                                      "prevalence": pos / len(cases)}
        pop = defaultdict(Counter)
        for v in pools[dp].values():
            b = v["bench"]
            pop[b]["runs"] += 1
            for k in ("pos", "hard_pool", "easy_pool", "pre"):
                pop[b][k] += v.get(k, 0)
            pop[b]["captured"] += int(v.get("captured", v.get("pos", 0) > 0))
        tot = Counter()
        for b in pop:
            tot.update(pop[b])
        pop = {b: dict(v) for b, v in pop.items()}
        pop["all"] = dict(tot)
        out["population"][dp] = pop
        # sampling rate of negatives: sampled test negatives / candidate negatives, per stratum
        sr = {}
        for b in list(BENCHES) + ["all"]:
            cs = [c for c in cases if c["label"] == "no" and (b == "all" or c["benchmark"] == b)]
            h = sum(1 for c in cs if c["meta"].get("hard"))
            e_ = len(cs) - h
            P_ = pop.get(b, {})
            sr[b] = {"hard_sampled": h, "hard_pool": P_.get("hard_pool", 0), "easy_sampled": e_, "easy_pool": P_.get("easy_pool", 0),
                     "hard_rate": h / P_["hard_pool"] if P_.get("hard_pool") else None,
                     "easy_rate": e_ / P_["easy_pool"] if P_.get("easy_pool") else None,
                     "neg_rate": len(cs) / (P_.get("hard_pool", 0) + P_.get("easy_pool", 0)) if P_ else None}
            if dp == "D1":
                P_pos = P_.get("pos", 0)
                sr[b]["per_step_prevalence"] = P_pos / (P_pos + P_.get("hard_pool", 0) + P_.get("easy_pool", 0)) if P_ else None
            else:
                sr[b]["per_step_prevalence"] = P_.get("captured", 0) / (P_.get("captured", 0) + P_.get("pre", 0)) if P_ else None
        out["sampling_rate"][dp] = sr

        # inverse-probability weights for sampled test negatives
        def weight(c):
            v = pools[dp].get(c["episode_id"])
            if v is None:
                return None, None
            st = "hard" if c["meta"].get("hard") else "easy"
            if dp == "D1":
                pool_e = v["hard_pool"] if st == "hard" else v["easy_pool"]
                pre = v["hard_precap"] if st == "hard" else v["easy_precap"]
            else:
                pool_e = v["hard_pool"] if st == "hard" else v["easy_pool"]
                pre = v["hard_pool"] if st == "hard" else v["easy_precap"]
            return st, (pool_e / pre if pre else 1.0)

        negs = [c for c in cases if c["label"] == "no"]
        wraw = {c["case_id"]: weight(c) for c in negs}
        norm = defaultdict(float)
        for c in negs:
            st, w = wraw[c["case_id"]]
            if st:
                norm[(c["benchmark"], st)] += w
        W = {}
        for c in negs:
            st, w = wraw[c["case_id"]]
            if not st:
                continue
            target = out["population"][dp][c["benchmark"]]["hard_pool" if st == "hard" else "easy_pool"]
            W[c["case_id"]] = (st, w * target / norm[(c["benchmark"], st)] if norm[(c["benchmark"], st)] else 0.0)
        for m in MODELS:
            preds = {}
            for c in cases:
                if m == "rule R2":
                    preds[c["case_id"]] = RL.predict("R2", c, episodes[c["episode_id"]], "raw")
                else:
                    r = tuned(finals, lk, m, dp).get(c["case_id"])
                    if r and r["parsed"]["class"] == "ok":
                        from v2 import prompts as PP
                        preds[c["case_id"]] = r["parsed"]["label"] == PP.LABELS[dp][0]
            row = {"per_bench": {}}
            TP = FP = 0.0
            p_prem = []
            for b in BENCHES:
                bp = [c for c in cases if c["benchmark"] == b and c["label"] == "yes" and c["case_id"] in preds]
                tpr = sum(preds[c["case_id"]] for c in bp) / len(bp) if bp else None
                fpr_s = {}
                for st in ("hard", "easy"):
                    cs = [c for c in negs if c["benchmark"] == b and c["case_id"] in W and W[c["case_id"]][0] == st and c["case_id"] in preds]
                    sw = sum(W[c["case_id"]][1] for c in cs)
                    fpr_s[st] = sum(W[c["case_id"]][1] * preds[c["case_id"]] for c in cs) / sw if sw else None
                    fpr_s[st + "_unweighted"] = sum(preds[c["case_id"]] for c in cs) / len(cs) if cs else None
                    fpr_s[st + "_n"] = len(cs)
                P_ = out["population"][dp][b]
                fh, fe = fpr_s["hard"] or 0.0, fpr_s["easy"] or 0.0
                npos = P_["pos"] if dp == "D1" else P_["captured"]
                fp = fh * P_["hard_pool"] + fe * P_["easy_pool"]
                tp = (tpr or 0.0) * npos
                TP += tp
                FP += fp
                fpr_pop = fp / (P_["hard_pool"] + P_["easy_pool"])
                row["per_bench"][b] = {"tpr": tpr, "fpr": fpr_s, "fpr_population": fpr_pop,
                                       "fp_per_run": fp / P_["runs"], "tp_per_run": tp / P_["runs"],
                                       "precision": tp / (tp + fp) if tp + fp else None}
                if dp == "D3":
                    for v in pools[dp].values():
                        if v["bench"] != b:
                            continue
                        if v["captured"]:
                            q = (1 - fh) ** v["hard_pool"] * (1 - fe) ** v["easy_pool"]
                        else:
                            q = (1 - fe) ** v["pre"]
                        p_prem.append(1 - q)
            # robustness: unweighted stratum FPRs, and an exact 95% upper bound on the pooled easy FPR
            allp = out["population"][dp]["all"]
            hard_c = [c for c in negs if c["case_id"] in W and W[c["case_id"]][0] == "hard" and c["case_id"] in preds]
            easy_c = [c for c in negs if c["case_id"] in W and W[c["case_id"]][0] == "easy" and c["case_id"] in preds]
            fh_u = sum(preds[c["case_id"]] for c in hard_c) / len(hard_c)
            ke = sum(preds[c["case_id"]] for c in easy_c)
            fe_u, fe_ub = ke / len(easy_c), binom_upper(ke, len(easy_c))
            row["robust"] = {"hard_fpr_unweighted": fh_u, "easy_fp": ke, "easy_n": len(easy_c), "easy_fpr_unweighted": fe_u,
                             "easy_fpr_upper95": fe_ub,
                             "fp_per_run_unweighted": (fh_u * allp["hard_pool"] + fe_u * allp["easy_pool"]) / allp["runs"],
                             "fp_per_run_upper95": (fh_u * allp["hard_pool"] + fe_ub * allp["easy_pool"]) / allp["runs"]}
            nr = out["population"][dp]["all"]["runs"]
            negs_all = out["population"][dp]["all"]["hard_pool"] + out["population"][dp]["all"]["easy_pool"]
            row.update({"fp_per_run": FP / nr, "tp_per_run": TP / nr, "precision": TP / (TP + FP) if TP + FP else None,
                        "fpr_population": FP / negs_all,
                        "fpr_test": sum(preds[c["case_id"]] for c in negs if c["case_id"] in preds) / sum(1 for c in negs if c["case_id"] in preds),
                        "tpr_test": sum(preds[c["case_id"]] for c in cases if c["label"] == "yes" and c["case_id"] in preds)
                        / sum(1 for c in cases if c["label"] == "yes" and c["case_id"] in preds)})
            if dp == "D3":
                row["p_premature_stop"] = sum(p_prem) / len(p_prem)
            out["per_model"].setdefault(dp, {})[m] = row

    L = ["# D1 and D3 negative sampling, per-step prevalence and per-run signals (REV-29, REV-30)", "",
         "Part 1 is a description of how the instance file was built (code/v2/instances.py). Part 2 is " + NOTE, "",
         "## Part 1: sampling rule (from code/v2/instances.py)", ""]
    for k, v in CODE_QUOTES.items():
        L.append(f"- `{k}`: `{v}`")
    L += ["", "| DP | test cases | positives | prevalence | hard negatives | easy negatives |", "|---|---:|---:|---:|---:|---:|"]
    for dp, v in out["test_prevalence"].items():
        L.append(f"| {dp} | {v['cases']} | {v['positives']} | {100 * v['prevalence']:.1f}% | {v['hard_negatives']} | {v['easy_negatives']} |")
    for dp in ("D1", "D3"):
        L += ["", f"### {dp}: candidate population (test runs) and sampling rates", "",
              "| Benchmark | runs | positives | hard pool | easy pool | hard sampled | easy sampled | hard rate | easy rate | per-step prevalence |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for b in list(BENCHES) + ["all"]:
            P_, s = out["population"][dp].get(b, {}), out["sampling_rate"][dp][b]
            npos = P_.get("pos", 0) if dp == "D1" else P_.get("captured", 0)
            hr = "--" if s["hard_rate"] is None else f"{100 * s['hard_rate']:.1f}%"
            er = "--" if s["easy_rate"] is None else f"{100 * s['easy_rate']:.2f}%"
            L.append(f"| {b} | {P_.get('runs', 0)} | {npos} | {P_.get('hard_pool', 0)} | {P_.get('easy_pool', 0)} | {s['hard_sampled']} | "
                     f"{s['easy_sampled']} | {hr} | {er} | {100 * s['per_step_prevalence']:.2f}% |")
    L += ["", "## Part 2: expected signals per run at per-step prevalence (exploratory)", "",
          "Definitions are in the script's docstring. FPR test: on the sampled test negatives; FPR pop.: reweighted to the candidate population.", ""]
    for dp in ("D1", "D3"):
        L += [f"### {dp}", "", "| Model | TPR (test) | FPR (test) | FPR (pop.) | true signals / run | false signals / run | precision |"
              + (" P(premature stop) |" if dp == "D3" else ""), "|---|---:|---:|---:|---:|---:|---:|" + ("---:|" if dp == "D3" else "")]
        for m, r in out["per_model"][dp].items():
            L.append(f"| {NAMES.get(m, m)} | {100 * r['tpr_test']:.1f}% | {100 * r['fpr_test']:.1f}% | {100 * r['fpr_population']:.2f}% | "
                     f"{r['tp_per_run']:.3f} | {r['fp_per_run']:.2f} | {100 * r['precision']:.1f}% |"
                     + (f" {100 * r['p_premature_stop']:.1f}% |" if dp == "D3" else ""))
        L.append("")
    L += ["Robustness (pooled over benchmarks): unweighted stratum FPRs, and the exact one-sided 95% upper bound on the easy-stratum FPR, "
          "converted to false signals per run (the IPW estimate rests on few easy-stratum false positives with large weights).", "",
          "| DP | Model | easy FP / n | easy FPR upper 95% | false signals / run (unweighted) | false signals / run (upper 95%) |",
          "|---|---|---:|---:|---:|---:|"]
    for dp in ("D1", "D3"):
        for m, r in out["per_model"][dp].items():
            q = r["robust"]
            L.append(f"| {dp} | {NAMES.get(m, m)} | {q['easy_fp']} / {q['easy_n']} | {100 * q['easy_fpr_upper95']:.2f}% | "
                     f"{q['fp_per_run_unweighted']:.2f} | {q['fp_per_run_upper95']:.2f} |")
    L += ["", "Mean candidate steps per test run: D1 " + f"{(out['population']['D1']['all']['hard_pool'] + out['population']['D1']['all']['easy_pool'] + out['population']['D1']['all']['pos']) / out['population']['D1']['all']['runs']:.1f}"
          + "; D3 pre-capture steps per run " + f"{out['population']['D3']['all']['pre'] / out['population']['D3']['all']['runs']:.1f}" + "."]
    write("sampling", out, L)
    print("\n".join(L))


if __name__ == "__main__":
    main()
