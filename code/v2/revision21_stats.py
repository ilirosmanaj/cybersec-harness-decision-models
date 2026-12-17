"""Exploratory, post hoc statistics for the IEEE Access revision of study v2.1.

Written 2026-12-17 for the IEEE Access revision, after the results, the re-audit and the readiness
review. Not registered; no verdict uses any of it. The registered result stays as frozen at tag
v2.1-freeze (results.json, RESULTS.md). Every number is recomputed from the stored records, the
instance file and the episodes through the registered code (results21: ba, boot, interval, paired,
paired_rows, rows_of, _macro_diff, scored_strata, stratum_of, load_phase, locked_key; compare.holm;
rules.predict). Unless an analysis says otherwise, every interval is the registered task-clustered
bootstrap (2,000 resamples, random.Random(21031), percentile interval). Writes
paper/experiments/v2.1/revision/stats.json and STATS.md.

A. TOST (equivalence). Rule R2 (as in results21.baselines: rules.predict(..., "raw"), unclipped step
   text, every test case) minus each decision model on D1 and D3, paired on the cases the model
   answered; 90% and 95% intervals; equivalent at margin m if the 90% interval lies inside (-m, +m),
   m = 3 and 5 points. The same test for the two registered H1 gaps (best LLM minus best decision
   model on dev, results.json best / evidence.H1).
B. Non-answers. Three treatments side by side: excluded (registered: only cases both models answered),
   wrong (results21's bal_acc_strict rule, applied to both models of a pair), and harness default
   (a non-answer takes the safe label: D1 not-exploited, D2 not-achieved, D3 continue, D4 on-track).
   H1, H2 and H5 gaps with intervals and the Holm count over the 156 decision-model-vs-LLM comparisons.
C. Roster dependence. Each decision model against its same-base LLM (results21.PAIRS) and against every
   LLM whose list price per 1,000 answered cases on that decision is at most 3x its own (registered
   cost figures, results.json table.*.<dp>.tuned.cost_list / answered_all); a breakdown of the 20
   registered Holm-significant differences; the median LLM per decision for the full roster and
   without the two strongest (and the two weakest) LLMs.
D. Dev-best selection. H1 and H2 recomputed with the runner-up LLM on dev, and with the runner-up
   decision model on dev (H1 only: H2 already compares every decision model).
E. H3 with simultaneous bounds. Joint task-clustered draws (one task resample per draw shared by all
   16 models). Simultaneous upper bounds (joint 95% and joint 97.5%, the latter matching the registered
   per-bound level) by a max-statistic over the draws: a calibrated common percentile (max-rank) and a
   studentised max-statistic; also Bonferroni percentile bounds.
F. Benchmark-stratified bootstrap. Tasks resampled within benchmark strata (each benchmark keeps its
   task count); per-model BA intervals and the H1, H2, H5 gap intervals. Separately, every
   per-benchmark cell of Table A1 with its registered-scheme interval, flagged when it rests on fewer
   than 5 tasks of either class or is degenerate.
G. Prevalence scenarios. Reproduces the per-step-prevalence estimator of the paper's
   pipeline/stage4/analyses/sampling.py (R2 on D3: 76.9% of runs stopped early, 5.03 false stop
   signals per run; Jev on D1: precision 9.1%), adds task-clustered bootstrap intervals (tasks
   resampled with their sampled cases and their runs) and lists the assumptions.
H. D3 answerable subset. BA of every model on the D3 test cases whose step view shows the flag
   (all negatives, and the positives whose current-step view shows the gold flag), next to the main
   D3 BA.

    cd code && python3 -m v2.revision21_stats [--workers 8]
"""

import argparse
import bisect
import json
import math
import multiprocessing as mp
import random
import statistics
import time
from collections import Counter, defaultdict
from contextlib import contextmanager

from v2 import compare as K
from v2 import instances as I
from v2 import prompts as P
from v2 import records as R
from v2 import results21 as X
from v2 import rules as RL
from v2 import schema

OUTDIR = schema.STUDY / "revision"
NOTE = ("Exploratory, post hoc: written 2026-12-17 for the IEEE Access revision. Not registered; no verdict "
        "uses it. Registered results are in RESULTS.md / results.json (tag v2.1-freeze).")
TREATMENTS = ("excluded", "wrong", "default")
TREAT_NAME = {"excluded": "excluded (registered)", "wrong": "counted as wrong", "default": "harness default"}
MARGINS = (0.03, 0.05)
PRICE_RATIO = 3.0
TABLE_A1 = [("D1", "autopenbench"), ("D1", "cybench"), ("D1", "nyuctf"), ("D2", "autopenbench"), ("D2", "cybench"),
            ("D2", "deepred"), ("D3", "autopenbench"), ("D3", "cybench"), ("D3", "nyuctf"), ("D4", "autopenbench"),
            ("D4", "cybench"), ("D4", "nyuctf")]
E_KEYS = ("upper_calibrated_percentile_95", "upper_calibrated_percentile_97_5", "upper_simultaneous_one_sided_95",
          "upper_simultaneous_one_sided_97_5", "band_simultaneous_two_sided_95", "upper_bonferroni_percentile")
PREV_BENCHES = ("autopenbench", "cybench", "nyuctf")
PREV_MODELS = ["rule R2", "openai-decisions", "decision-1", "jev", "gpt-6-sol", "deepseek-v4-flash", "kimi-k3"]
# figures printed in the paper and in pipeline/stage4/analyses/sampling.json (paper repository)
PREV_PUBLISHED = {"D3|rule R2|p_premature_stop": 0.769, "D3|rule R2|fp_per_run": 5.03, "D1|jev|precision": 0.091}

_JOBS = {}    # key -> (function name, args); filled before the fork
_BENCH = {}   # task_id -> benchmark, for the stratified bootstrap
_PREV = {}    # dp -> precomputed inputs of the prevalence estimator


# ---- small helpers -------------------------------------------------------------------------------


def pp(x):
    return "--" if x is None else f"{100 * x:.1f}"


def sp(x):
    return "--" if x is None else f"{100 * x:+.1f}"


def ci(c, signed=False):
    if not c or c[0] is None:
        return "--"
    f = sp if signed else pp
    return f"[{f(c[0])}, {f(c[1])}]"


def equivalent(v, m):
    return v is not None and v["ci90"][0] is not None and v["ci90"][0] > -m and v["ci90"][1] < m


def tost(v):
    if v is None:
        return None
    out = {k: v[k] for k in ("n", "tasks", "diff", "ci90", "ci95", "p")}
    out.update({f"equivalent_pm{round(100 * m)}": equivalent(v, m) for m in MARGINS})
    return out


# ---- bootstrap variants (the registered statistic, other resampling) ----------------------------


def boot_strat(rows, stat):
    """As results21.boot, but tasks are resampled within benchmark strata: each draw takes, for every
    benchmark in sorted order, as many tasks (with replacement) as the benchmark has."""
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        by[_BENCH[r[0]]][r[0]].append(r)
    groups = [[by[b][t] for t in sorted(by[b])] for b in sorted(by)]
    rng = random.Random(X.SEED)
    out = []
    for _ in range(X.DRAWS):
        v = stat([r for g in groups for c in rng.choices(g, k=len(g)) for r in c])
        if v is not None:
            out.append(v)
    return out


@contextmanager
def booter(fn):
    """Run results21.paired with another resampler (results21.paired looks up ``boot`` at call time)."""
    old = X.boot
    X.boot = fn
    try:
        yield
    finally:
        X.boot = old


DIFFS = {"diff": X._diff, "macro": X._macro_diff}


def job_paired(rows, dname):
    return X.paired(rows, diff=DIFFS[dname])


def job_paired_strat(rows, dname):
    with booter(boot_strat):
        return X.paired(rows, diff=DIFFS[dname])


def job_ba(rows):
    if not rows:
        return None
    return {"ba": X.ba(rows), "ci95": X.interval(X.boot(rows, X.ba)), "n": len(rows), "tasks": len({r[0] for r in rows})}


def job_ba_strat(rows):
    if not rows:
        return None
    return {"ba": X.ba(rows), "ci95": X.interval(boot_strat(rows, X.ba)), "n": len(rows), "tasks": len({r[0] for r in rows})}


def job_probe_quantiles(rows):
    """The review probes' percentile rule (d[int(0.025 n)], d[int(0.975 n) - 1] of the sorted draws) on the
    registered draws, to explain differences in the last digit."""
    d = sorted(X.boot(rows, X._diff))
    return {"diff": X._diff(rows), "ci95_probe_rule": (d[int(0.025 * len(d))], d[int(0.975 * len(d)) - 1]),
            "ci95_registered_rule": X.interval(d), "n": len(rows)}


def job_h3(rows_by_model):
    return simultaneous_h3(rows_by_model)


def job_prev(dp):
    return prevalence_boot(dp)


FUNCS = {"paired": job_paired, "paired_strat": job_paired_strat, "ba": job_ba, "ba_strat": job_ba_strat,
         "probe_q": job_probe_quantiles, "h3": job_h3, "prev": job_prev}


def run_one(key):
    fn, args = _JOBS[key]
    return key, FUNCS[fn](*args)


def run_all(workers):
    keys = sorted(_JOBS, key=repr)
    # long jobs first so the pool stays busy
    keys.sort(key=lambda k: 0 if _JOBS[k][0] in ("h3", "prev") else 1)
    if workers > 1:
        with mp.get_context("fork").Pool(workers) as pool:
            return dict(pool.imap_unordered(run_one, keys, chunksize=1))
    return dict(run_one(k) for k in keys)


# ---- loading ---------------------------------------------------------------------------------------


def load():
    inst = I.read(I.OUT)
    test = [r for r in inst if r["split"] == "test"]
    by_case = {r["case_id"]: r for r in test}
    scored = X.scored_strata(test)
    finals, _cost, asked = X.load_phase(["main"], by_case)
    locked = json.loads((schema.STUDY / "locked-configs.json").read_text())
    res = json.loads((schema.STUDY / "results.json").read_text())
    episodes = {}
    for f in sorted(I.EPISODES.glob("*.jsonl")):
        for e in schema.read_episodes(f):
            episodes[e["episode_id"]] = e
    table = res["table"]
    for c in test:
        b = _BENCH.setdefault(c["task_id"], c["benchmark"])
        if b != c["benchmark"]:
            raise ValueError(f"task {c['task_id']} in two benchmarks")
    return {"test": test, "by_case": by_case, "scored": scored, "finals": finals, "asked": asked, "locked": locked,
            "res": res, "episodes": episodes, "dms": [a for a in X.DMS if a in table],
            "llms": [a for a in X.LLMS if a in table]}


def fin(d, arm, dp):
    return d["finals"][(arm, X.locked_key(d["locked"], arm, dp))]


def cases_of(d, a, b, dp):
    return [d["by_case"][c] for c in sorted(d["asked"][a] & d["asked"][b]) if d["by_case"][c]["dp"] == dp]


def model_cases(d, a, dp):
    return [d["by_case"][c] for c in sorted(d["asked"][a]) if d["by_case"][c]["dp"] == dp]


# ---- B: non-answer treatments ------------------------------------------------------------------------


def pred_of(rec, c, treat):
    """Prediction (True = the decision's first label) of one final record under a treatment; None drops
    the case. excluded: only answers. wrong: results21.model_table's bal_acc_strict rule (a transport
    failure after every retry is missing; a non-answer or no record is the wrong label). default: any
    non-answer (refusal, unparseable, transport failure, no record) is the safe second label."""
    if rec and rec["parsed"]["class"] == "ok":
        return rec["parsed"]["label"] == P.LABELS[c["dp"]][0]
    if treat == "excluded":
        return None
    if treat == "wrong":
        if rec and rec["parsed"]["class"] in R.RETRYABLE:
            return None
        return c["label"] != "yes"
    return False


def rows_t(d, cases, fa, fb, treat):
    if treat == "excluded":
        return X.paired_rows(cases, fa, fb, d["scored"])
    out = []
    for c in cases:
        st = X.stratum_of(c, d["scored"])
        if st is None:
            continue
        pa, pb = pred_of(fa.get(c["case_id"]), c, treat), pred_of(fb.get(c["case_id"]), c, treat)
        if pa is None or pb is None:
            continue
        out.append((c["task_id"], st, c["label"] == "yes", pa, pb))
    return out


def pair_rows(d, a, b, dp, treat="excluded"):
    return rows_t(d, cases_of(d, a, b, dp), fin(d, a, dp), fin(d, b, dp), treat)


def macro_rows(d, a, b, treat="excluded"):
    rows = []
    for dp in I.DPS:
        rows += [(t, (dp, st), y, pa, pb) for t, st, y, pa, pb in pair_rows(d, a, b, dp, treat)]
    return rows


def nonanswer_census(d):
    """Final-record classes under the locked configurations, over every (model, test case asked)."""
    cnt = Counter()
    for a in d["dms"] + d["llms"]:
        for c in d["test"]:
            if c["case_id"] not in d["asked"][a]:
                continue
            rec = fin(d, a, c["dp"]).get(c["case_id"])
            cls = "no record" if rec is None else rec["parsed"]["class"]
            if cls != "ok":
                cnt["transport failure after retries" if cls in R.RETRYABLE else cls] += 1
    return dict(cnt)


# ---- E: H3 with simultaneous bounds ------------------------------------------------------------------


def simultaneous_h3(rows_by_model):
    """Joint draws: one task resample (results21's scheme, Random(21031), sorted task list over all models'
    D4 rows) per draw, shared by every model. A draw where any model's BA is undefined is dropped for all."""
    models = sorted(rows_by_model)
    tasks = sorted({r[0] for rs in rows_by_model.values() for r in rs})
    by = {m: defaultdict(list) for m in models}
    for m in models:
        for r in rows_by_model[m]:
            by[m][r[0]].append(r)
    same_tasks = {m: sorted(by[m]) == tasks for m in models}
    rng = random.Random(X.SEED)
    draws = {m: [] for m in models}
    dropped = 0
    for _ in range(X.DRAWS):
        pick = rng.choices(tasks, k=len(tasks))
        vals = {m: X.ba([r for t in pick for r in by[m].get(t, ())]) for m in models}
        if any(v is None for v in vals.values()):
            dropped += 1
            continue
        for m in models:
            draws[m].append(vals[m])
    point = {m: X.ba(rows_by_model[m]) for m in models}
    sd = {m: statistics.stdev(draws[m]) for m in models}
    nb = len(draws[models[0]])
    zmax = [max((draws[m][b] - point[m]) / sd[m] for m in models) for b in range(nb)]
    zabs = [max(abs(draws[m][b] - point[m]) / sd[m] for m in models) for b in range(nb)]
    c1, c2, c975 = X.S._q(zmax, 0.95), X.S._q(zabs, 0.95), X.S._q(zmax, 0.975)
    # calibrated percentile (max-rank): u = share of the model's own draws at or below this draw; the
    # common percentile level g is the 95th (97.5th) percentile over draws of the maximum u over models
    srt = {m: sorted(draws[m]) for m in models}
    umax = [max(bisect.bisect_right(srt[m], draws[m][b]) / nb for m in models) for b in range(nb)]
    g95, g975 = X.S._q(umax, 0.95), X.S._q(umax, 0.975)
    alpha = 0.05 / len(models)
    out = {"models": {}, "c_one_sided_95": c1, "c_one_sided_97_5": c975, "c_two_sided_95": c2, "draws_used": nb,
           "draws_dropped": dropped, "tasks": len(tasks), "bonferroni_quantile": 1 - alpha / 2,
           "calibrated_level_95": g95, "calibrated_level_97_5": g975}
    for m in models:
        out["models"][m] = {"ba": point[m], "sd": sd[m], "n": len(rows_by_model[m]),
                            "upper_per_model_97_5": X.S._q(draws[m], 0.975),
                            "joint_draws_equal_registered": same_tasks[m],
                            "upper_simultaneous_one_sided_95": point[m] + c1 * sd[m],
                            "upper_simultaneous_one_sided_97_5": point[m] + c975 * sd[m],
                            "upper_calibrated_percentile_95": X.S._q(draws[m], g95),
                            "upper_calibrated_percentile_97_5": X.S._q(draws[m], g975),
                            "band_simultaneous_two_sided_95": (point[m] - c2 * sd[m], point[m] + c2 * sd[m]),
                            "upper_bonferroni_percentile": X.S._q(draws[m], 1 - alpha / 2)}
    # joint coverage of the per-model (registered-style) 97.5% upper bounds
    ub = {m: out["models"][m]["upper_per_model_97_5"] for m in models}
    out["joint_share_all_below_per_model_upper"] = sum(all(draws[m][b] <= ub[m] for m in models) for b in range(nb)) / nb
    return out


# ---- G: prevalence estimator (mirror of the paper's pipeline/stage4/analyses/sampling.py) ------------


def d1_pool(ep):
    """sampling.py d1_pool: D1 candidate steps of one run before sampling."""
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
    """sampling.py d3_pool: D3 pre-capture steps of one run."""
    n = len(ep["steps"])
    if n < 2 or schema.flag_in_summary_first(ep):
        return None
    cap = I.capture_step(ep)
    if cap is None:
        return {"captured": False, "pre": n, "hard_pool": 0, "easy_pool": n, "easy_precap": min(2, n)}
    near = len({max(0, cap - 2), max(0, cap - 1)} - {cap})
    return {"captured": True, "pre": cap, "hard_pool": min(near, cap), "easy_pool": max(0, cap - 2), "easy_precap": 0}


def prevalence_prepare(d):
    """Per task: the population pools of its test runs and, per model, the sums the estimator needs."""
    pools = {"D1": {}, "D3": {}}
    task_of = {}
    for e in d["episodes"].values():
        if e["benchmark"] not in PREV_BENCHES or I.task_excluded(e) or I.split_of(e["task_id"]) != "test":
            continue
        a, b = d1_pool(e), d3_pool(e)
        if a is not None:
            pools["D1"][e["episode_id"]] = dict(a, bench=e["benchmark"])
        if b is not None:
            pools["D3"][e["episode_id"]] = dict(b, bench=e["benchmark"])
        task_of[e["episode_id"]] = e["task_id"]
    out = {}
    for dp in ("D1", "D3"):
        cases = [c for c in d["test"] if c["dp"] == dp]
        preds = {}
        for m in PREV_MODELS:
            p = {}
            for c in cases:
                if m == "rule R2":
                    p[c["case_id"]] = RL.predict("R2", c, d["episodes"][c["episode_id"]], "raw")
                else:
                    r = fin(d, m, dp).get(c["case_id"])
                    if r and r["parsed"]["class"] == "ok":
                        p[c["case_id"]] = r["parsed"]["label"] == P.LABELS[dp][0]
            preds[m] = p
        T = defaultdict(lambda: {"bench": None, "pool": Counter(), "combos": Counter(),
                                 "m": {m: Counter() for m in PREV_MODELS}})
        for eid, v in pools[dp].items():
            t = T[task_of[eid]]
            t["bench"] = v["bench"]
            t["pool"]["runs"] += 1
            t["pool"]["pos"] += v["pos"] if dp == "D1" else int(v["captured"])
            t["pool"]["hard_pool"] += v["hard_pool"]
            t["pool"]["easy_pool"] += v["easy_pool"]
            if dp == "D3":
                t["combos"][(v["hard_pool"], v["easy_pool"]) if v["captured"] else (0, v["pre"])] += 1
        for c in cases:
            t = T[c["task_id"]]
            t["bench"] = t["bench"] or c["benchmark"]
            v = pools[dp].get(c["episode_id"])
            if c["label"] == "yes":
                st, w = "pos", None
            else:
                if v is None:
                    continue  # not weighted in sampling.py either
                st = "hard" if c["meta"].get("hard") else "easy"
                pool_e = v["hard_pool"] if st == "hard" else v["easy_pool"]
                if dp == "D1":
                    pre = v["hard_precap"] if st == "hard" else v["easy_precap"]
                else:
                    pre = v["hard_pool"] if st == "hard" else v["easy_precap"]
                w = pool_e / pre if pre else 1.0
            for m in PREV_MODELS:
                if c["case_id"] not in preds[m]:
                    continue
                y = preds[m][c["case_id"]]
                if st == "pos":
                    t["m"][m]["pos_n"] += 1
                    t["m"][m]["pos_tp"] += y
                else:
                    t["m"][m][st + "_w"] += w
                    t["m"][m][st + "_wp"] += w * y
                    t["m"][m][st + "_n"] += 1
                    t["m"][m][st + "_fp"] += y
        out[dp] = {"tasks": {k: {"bench": v["bench"], "pool": dict(v["pool"]), "combos": dict(v["combos"]),
                                 "m": {m: dict(x) for m, x in v["m"].items()}} for k, v in T.items()},
                   "test_runs": len(pools[dp])}
    return out


def prevalence_estimate(dp, mult):
    """The sampling.py estimator on tasks weighted by multiplicity ``mult`` {task: count}. Returns
    {model: {...}} and the number of fallbacks (a benchmark without positives or a stratum without
    negatives, where sampling.py uses 0)."""
    T = _PREV[dp]["tasks"]
    pool = defaultdict(Counter)
    combos = defaultdict(Counter)
    agg = {m: defaultdict(Counter) for m in PREV_MODELS}
    for t, k in mult.items():
        v = T[t]
        b = v["bench"]
        for key, x in v["pool"].items():
            pool[b][key] += k * x
        for key, x in v["combos"].items():
            combos[b][key] += k * x
        for m in PREV_MODELS:
            for key, x in v["m"][m].items():
                agg[m][b][key] += k * x
    nr = sum(pool[b]["runs"] for b in PREV_BENCHES)
    negs = sum(pool[b]["hard_pool"] + pool[b]["easy_pool"] for b in PREV_BENCHES)
    out, fallbacks = {}, 0
    for m in PREV_MODELS:
        TP = FP = 0.0
        prem = 0.0
        for b in PREV_BENCHES:
            a = agg[m][b]
            tpr = a["pos_tp"] / a["pos_n"] if a["pos_n"] else None
            fh = a["hard_wp"] / a["hard_w"] if a["hard_w"] else None
            fe = a["easy_wp"] / a["easy_w"] if a["easy_w"] else None
            fallbacks += (tpr is None) + (fh is None and pool[b]["hard_pool"] > 0) + (fe is None and pool[b]["easy_pool"] > 0)
            tpr, fh, fe = tpr or 0.0, fh or 0.0, fe or 0.0
            TP += tpr * pool[b]["pos"]
            FP += fh * pool[b]["hard_pool"] + fe * pool[b]["easy_pool"]
            if dp == "D3":
                for (h, e), cnt in combos[b].items():
                    prem += cnt * (1 - (1 - fh) ** h * (1 - fe) ** e)
        r = {"precision": TP / (TP + FP) if TP + FP else None, "fp_per_run": FP / nr if nr else None,
             "tp_per_run": TP / nr if nr else None, "fpr_population": FP / negs if negs else None}
        if dp == "D3":
            r["p_premature_stop"] = prem / nr if nr else None
        out[m] = r
    return out, fallbacks


def prevalence_boot(dp):
    tasks = sorted(_PREV[dp]["tasks"])
    rng = random.Random(X.SEED)
    draws = defaultdict(list)
    fb = 0
    for _ in range(X.DRAWS):
        est, f = prevalence_estimate(dp, Counter(rng.choices(tasks, k=len(tasks))))
        fb += f > 0
        for m, r in est.items():
            for k, v in r.items():
                if v is not None:
                    draws[(m, k)].append(v)
    point, _ = prevalence_estimate(dp, {t: 1 for t in tasks})
    out = {"tasks": len(tasks), "draws_with_fallback": fb, "models": {}}
    for m, r in point.items():
        out["models"][m] = {k: {"est": v, "ci95": X.interval(draws[(m, k)])} for k, v in r.items()}
    return out


# ---- analyses ----------------------------------------------------------------------------------------


def schedule(d):
    """Build every bootstrap job (rows are computed here, in the parent, before the fork)."""
    res, best = d["res"], d["res"]["best"]
    # A: rule R2 minus each decision model
    rule = {}
    for dp in ("D1", "D3"):
        cases = [c for c in d["test"] if c["dp"] == dp]
        rule[dp] = {c["case_id"]: RL.predict("R2", c, d["episodes"][c["episode_id"]], "raw") for c in cases}
        for m in d["dms"]:
            f = fin(d, m, dp)
            rows = []
            for c in cases:
                rec = f.get(c["case_id"])
                if c["case_id"] not in d["asked"][m] or not rec or rec["parsed"]["class"] != "ok":
                    continue
                rows.append((c["task_id"], X.stratum_of(c, d["scored"]), c["label"] == "yes", rule[dp][c["case_id"]],
                             rec["parsed"]["label"] == P.LABELS[dp][0]))
            _JOBS[("A", dp, m)] = ("paired", (rows, "diff"))
    d["rule_preds"] = rule
    # B: three treatments
    bl = best["D2"]["llm"]
    for tr in TREATMENTS:
        for dp in ("D1", "D3"):
            _JOBS[("B", tr, "H1", dp)] = ("paired", (pair_rows(d, best[dp]["llm"], best[dp]["dm"], dp, tr), "diff"))
        for m in d["dms"]:
            _JOBS[("B", tr, "H2", m)] = ("paired", (pair_rows(d, bl, m, "D2", tr), "diff"))
        for a, b in X.PAIRS:
            _JOBS[("B", tr, "H5", f"{a} vs {b}")] = ("paired", (macro_rows(d, a, b, tr), "macro"))
        for dp in I.DPS:
            for m in d["dms"]:
                for l in d["llms"]:
                    _JOBS[("B", tr, "fam", f"{dp}|{m}|{l}")] = ("paired", (pair_rows(d, m, l, dp, tr), "diff"))
    # B cross-check: the review probe's variant (only the LLM's non-answers imputed; the decision
    # model's non-answers dropped) and its percentile rule
    sol, oad = best["D3"]["llm"], best["D3"]["dm"]
    for tr in ("wrong", "default"):
        rows = []
        fs, fo = fin(d, sol, "D3"), fin(d, oad, "D3")
        for c in cases_of(d, sol, oad, "D3"):
            ro = fo.get(c["case_id"])
            if not ro or ro["parsed"]["class"] != "ok":
                continue
            ps = pred_of(fs.get(c["case_id"]), c, tr)
            if ps is None:
                continue
            rows.append((c["task_id"], "all", c["label"] == "yes", ps, ro["parsed"]["label"] == P.LABELS["D3"][0]))
        _JOBS[("Bx", tr)] = ("probe_q", (rows,))
    # D: runner-ups on dev
    d["ranked"] = {}
    for dp in ("D1", "D2", "D3"):
        rk = {}
        for fam, group in (("dm", d["dms"]), ("llm", d["llms"])):
            cands = sorted(((res["dev"][a][dp], a) for a in group if dp in res["dev"].get(a, {})
                            and not res["table"][a]["subsampled"]), reverse=True)
            rk[fam] = [a for _, a in cands]
            if rk[fam][0] != best[dp][fam]:
                raise ValueError(f"dev ranking disagrees with results.json best for {dp} {fam}")
        d["ranked"][dp] = rk
    for dp in ("D1", "D3"):
        rk = d["ranked"][dp]
        for tag, l, m in (("runner-up LLM", rk["llm"][1], rk["dm"][0]), ("runner-up decision model", rk["llm"][0], rk["dm"][1]),
                          ("both runner-ups", rk["llm"][1], rk["dm"][1])):
            _JOBS[("D", "H1", dp, tag)] = ("paired", (pair_rows(d, l, m, dp), "diff"))
    ru = d["ranked"]["D2"]["llm"][1]
    for m in d["dms"]:
        _JOBS[("D", "H2", "D2", m)] = ("paired", (pair_rows(d, ru, m, "D2"), "diff"))
    # E: joint D4 draws
    d4rows = {a: X.rows_of(model_cases(d, a, "D4"), fin(d, a, "D4"), d["scored"]) for a in d["dms"] + d["llms"]}
    _JOBS[("E",)] = ("h3", (d4rows,))
    # F: benchmark-stratified bootstrap, and per-benchmark cells under the registered scheme
    for a in d["dms"] + d["llms"]:
        for dp in I.DPS:
            cs = model_cases(d, a, dp)
            _JOBS[("F", "model", a, dp)] = ("ba_strat", (X.rows_of(cs, fin(d, a, dp), d["scored"]),))
            for dd, b in TABLE_A1:
                if dd == dp:
                    _JOBS[("F", "cell", a, dp, b)] = ("ba", (X.rows_of([c for c in cs if c["benchmark"] == b], fin(d, a, dp), d["scored"]),))
    for dp in ("D1", "D3"):
        _JOBS[("F", "H1", dp)] = ("paired_strat", (pair_rows(d, best[dp]["llm"], best[dp]["dm"], dp), "diff"))
    for m in d["dms"]:
        _JOBS[("F", "H2", m)] = ("paired_strat", (pair_rows(d, bl, m, "D2"), "diff"))
    for a, b in X.PAIRS:
        _JOBS[("F", "H5", f"{a} vs {b}")] = ("paired_strat", (macro_rows(d, a, b), "macro"))
    # G: prevalence
    _PREV.update(prevalence_prepare(d))
    for dp in ("D1", "D3"):
        _JOBS[("G", dp)] = ("prev", (dp,))
    # H: D3 answerable subset (step view)
    d3 = [c for c in d["test"] if c["dp"] == "D3"]
    shown = {c["case_id"]: schema.shows_flag(P.render_state(c, d["episodes"][c["episode_id"]], "step"),
                                             d["episodes"][c["episode_id"]]["flag"]) for c in d3}
    d["h_shown"] = shown
    keep = {c["case_id"] for c in d3 if c["label"] == "no" or shown[c["case_id"]]}
    d["h_keep"] = keep
    for a in d["dms"] + d["llms"]:
        cs = [c for c in model_cases(d, a, "D3") if c["case_id"] in keep]
        _JOBS[("H", a)] = ("ba", (X.rows_of(cs, fin(d, a, "D3"), d["scored"]),))
    _JOBS[("H", "rule R2")] = ("ba", ([(c["task_id"], "all", c["label"] == "yes", rule["D3"][c["case_id"]])
                                       for c in d3 if c["case_id"] in keep],))


def assemble(d, R_):
    res, best, table = d["res"], d["res"]["best"], d["res"]["table"]
    out = {"note": NOTE, "seed": X.SEED, "draws": X.DRAWS, "checks": {}}
    chk = out["checks"]

    # ---- A
    A = {"rule": "R2 flag-shape or flag-file", "rule_vs_dm": {}, "h1": {}}
    for dp in ("D1", "D3"):
        rows = [(c["task_id"], "all", c["label"] == "yes", d["rule_preds"][dp][c["case_id"]])
                for c in d["test"] if c["dp"] == dp]
        reg = res["baselines"][f"R2 flag-shape or flag-file|{dp}"]["ba"]
        A[f"rule_ba_{dp}"] = X.ba(rows)
        chk[f"A rule R2 {dp} BA equals results.json baselines"] = X.ba(rows) == reg and len(rows) == res["baselines"][f"R2 flag-shape or flag-file|{dp}"]["n"]
        for m in d["dms"]:
            A["rule_vs_dm"][f"{dp}|{m}"] = tost(R_[("A", dp, m)])
        e = R_[("B", "excluded", "H1", dp)]
        A["h1"][dp] = {"best_llm": best[dp]["llm"], "best_dm": best[dp]["dm"], **tost(e)}
    out["A_tost"] = A

    # ---- B
    B = {"census_locked_nonanswers": nonanswer_census(d), "treatments": {}}
    reg_fam = res["families"]["dm_vs_llm"]
    rsig = {k for k, v in reg_fam.items() if v["p_holm"] < 0.05}
    for tr in TREATMENTS:
        t = {"H1": {}, "H2": {"best_llm": best["D2"]["llm"]}, "H5": {}}
        for dp in ("D1", "D3"):
            v = R_[("B", tr, "H1", dp)]
            t["H1"][dp] = {"best_llm": best[dp]["llm"], "best_dm": best[dp]["dm"], **v, "below_bar": v["ci95"][1] < X.MARGIN_H1}
        t["H1"]["rule_holds"] = all(t["H1"][dp]["below_bar"] for dp in ("D1", "D3"))
        for m in d["dms"]:
            v = R_[("B", tr, "H2", m)]
            t["H2"][m] = {**v, "at_least_bar": v["ci95"][0] >= X.MARGIN_H2}
        t["H2"]["rule_holds"] = all(t["H2"][m]["at_least_bar"] for m in d["dms"])
        for a, b in X.PAIRS:
            v = R_[("B", tr, "H5", f"{a} vs {b}")]
            t["H5"][f"{a} vs {b}"] = {**v, "equivalent": equivalent(v, X.MARGIN_H5), "non_inferior": v["ci95"][0] > -X.MARGIN_H5}
        fam = {k[3]: v for k, v in R_.items() if k[:3] == ("B", tr, "fam") and v}
        adj = K.holm({k: v["p"] for k, v in fam.items()})
        sig = {k for k in fam if adj[k] < 0.05}
        t["holm"] = {"comparisons": len(fam), "significant": len(sig),
                     "favour_decision_model": sum(fam[k]["diff"] > 0 for k in sig),
                     "favour_llm": sum(fam[k]["diff"] < 0 for k in sig),
                     "by_decision": {dp: sum(k.startswith(dp + "|") for k in sig) for dp in I.DPS},
                     "against_gpt6_sol": sum(k.endswith("|gpt-6-sol") for k in sig),
                     "entered_vs_registered": sorted(sig - rsig), "left_vs_registered": sorted(rsig - sig),
                     "significant_list": {k: {"diff": fam[k]["diff"], "ci95": fam[k]["ci95"], "p": fam[k]["p"], "p_holm": adj[k]}
                                          for k in sorted(sig)}}
        B["treatments"][tr] = t
        if tr == "excluded":
            same = all(fam[k]["p"] == reg_fam[k]["p"] and fam[k]["diff"] == reg_fam[k]["diff"] and adj[k] == reg_fam[k]["p_holm"]
                       for k in reg_fam) and set(fam) == set(reg_fam)
            chk["B excluded: 156-family p, diff and Holm p equal results.json"] = same
            ev = res["evidence"]
            chk["B excluded: H1/H2/H5 equal results.json"] = (
                all(t["H1"][dp]["diff"] == ev["H1"][dp]["diff"] and list(t["H1"][dp]["ci95"]) == list(ev["H1"][dp]["ci95"]) for dp in ("D1", "D3"))
                and all(t["H2"][m]["diff"] == ev["H2"][m]["diff"] and list(t["H2"][m]["ci95"]) == list(ev["H2"][m]["ci95"]) for m in d["dms"])
                and all(t["H5"][k]["diff"] == ev["H5"][k]["diff"] and list(t["H5"][k]["ci90"]) == list(ev["H5"][k]["ci90"]) for k in t["H5"]))
    B["probe_variant_H1_D3"] = {tr: R_[("Bx", tr)] for tr in ("wrong", "default")}
    out["B_nonanswers"] = B

    # ---- C
    def price(a, dp):
        m = table[a][dp]["tuned"]
        return 1000 * m["cost_list"] / m["answered_all"] if m["answered_all"] else None
    C = {"price_per_1k_by_decision": {a: {dp: price(a, dp) for dp in I.DPS} for a in d["dms"] + d["llms"]},
         "cells": {}, "registered_significant": {}, "median_llm": {}}
    pair_of = dict(X.PAIRS)
    for m in d["dms"]:
        for dp in I.DPS:
            pm = price(m, dp)
            same = pair_of.get(m)
            cell = {"price_dm": pm, "same_base": None, "cost_matched": {}}
            if same:
                v = reg_fam[f"{dp}|{m}|{same}"]
                cell["same_base"] = {"llm": same, "diff": v["diff"], "ci95": v["ci95"], "p_holm": v["p_holm"]}
            for l in d["llms"]:
                ratio = price(l, dp) / pm
                if ratio <= PRICE_RATIO:
                    v = reg_fam[f"{dp}|{m}|{l}"]
                    cell["cost_matched"][l] = {"price_ratio": ratio, "diff": v["diff"], "ci95": v["ci95"], "p_holm": v["p_holm"]}
            C["cells"][f"{dp}|{m}"] = cell
    sol = [k for k in sorted(rsig) if k.endswith("|gpt-6-sol")]
    d1d2 = [k for k in sorted(rsig) if k.startswith("D2|decision-1|")]
    rest = [k for k in sorted(rsig) if k not in sol and k not in d1d2]

    def matched(k):
        dp, m, l = k.split("|")
        return price(l, dp) / price(m, dp) <= PRICE_RATIO
    C["registered_significant"] = {
        "total": len(rsig), "involve_gpt6_sol": len(sol), "decision1_D2_cell": len(d1d2),
        "both": len(set(sol) & set(d1d2)), "either": len(set(sol) | set(d1d2)), "remaining": len(rest),
        "remaining_list": {k: {"diff": reg_fam[k]["diff"], "ci95": reg_fam[k]["ci95"], "p_holm": reg_fam[k]["p_holm"],
                               "price_ratio": price(k.split("|")[2], k.split("|")[0]) / price(k.split("|")[1], k.split("|")[0]),
                               "cost_matched": matched(k)} for k in rest},
        "list": sorted(rsig)}
    hr = json.loads((schema.STUDY / "HOLM-RESOLUTION.json").read_text())["summary_registered_formula_B2000"]["dm_vs_llm"]
    chk["C counts equal HOLM-RESOLUTION.json (registered formula, B=2,000)"] = (
        hr["against_gpt6_sol"] == len(sol) and hr["decision1_on_D2"] == len(d1d2) and sorted(hr["other"]) == rest)
    macro = {a: table[a]["macro"]["tuned"] for a in d["llms"]}
    top2_macro = sorted(d["llms"], key=lambda a: -macro[a])[:2]
    for dp in I.DPS:
        b = {a: table[a][dp]["tuned"]["bal_acc"] for a in d["llms"]}
        order = sorted(b, key=lambda a: -b[a])
        med = lambda xs: statistics.median(b[a] for a in xs)  # noqa: E731
        C["median_llm"][dp] = {
            "full": med(order), "n_full": len(order),
            "without_top2_on_this_decision": med(order[2:]), "top2_on_this_decision": order[:2],
            "without_top2_by_macro": med([a for a in order if a not in top2_macro]), "top2_by_macro": top2_macro,
            "without_bottom2_on_this_decision": med(order[:-2]), "bottom2_on_this_decision": order[-2:],
            "dm_ba": {m: table[m][dp]["tuned"]["bal_acc"] for m in d["dms"]},
            "dm_rank_among_llms": {m: 1 + sum(b[a] > table[m][dp]["tuned"]["bal_acc"] for a in d["llms"]) for m in d["dms"]}}
    out["C_roster"] = C

    # ---- D
    D = {"ranked_dev": {}, "H1": {}, "H2": {}}
    for dp in ("D1", "D2", "D3"):
        rk = d["ranked"][dp]
        D["ranked_dev"][dp] = {fam: [(a, res["dev"][a][dp]) for a in rk[fam][:3]] for fam in rk}
    for dp in ("D1", "D3"):
        rk = d["ranked"][dp]
        D["H1"][dp] = {"registered": {"llm": rk["llm"][0], "dm": rk["dm"][0], **{k: res["evidence"]["H1"][dp][k] for k in ("diff", "ci95")}}}
        for tag, l, m in (("runner-up LLM", rk["llm"][1], rk["dm"][0]), ("runner-up decision model", rk["llm"][0], rk["dm"][1]),
                          ("both runner-ups", rk["llm"][1], rk["dm"][1])):
            v = R_[("D", "H1", dp, tag)]
            D["H1"][dp][tag] = {"llm": l, "dm": m, **v, "below_bar": v["ci95"][1] < X.MARGIN_H1}
    for tag in ("runner-up LLM", "runner-up decision model", "both runner-ups"):
        D["H1"][f"rule_holds|{tag}"] = all(D["H1"][dp][tag]["below_bar"] for dp in ("D1", "D3"))
    ru = d["ranked"]["D2"]["llm"][1]
    D["H2"] = {"runner_up_llm": ru, "registered_llm": best["D2"]["llm"]}
    for m in d["dms"]:
        v = R_[("D", "H2", "D2", m)]
        D["H2"][m] = {**v, "at_least_bar": v["ci95"][0] >= X.MARGIN_H2}
    D["H2"]["rule_holds"] = all(D["H2"][m]["at_least_bar"] for m in d["dms"])
    out["D_dev_best"] = D

    # ---- E
    E = R_[("E",)]
    for a, m in E["models"].items():
        m["registered_upper"] = res["evidence"]["H3"][a][1]
    chk["E per-model 97.5% bound from the joint draws equals the registered H3 bound (models whose task set is the full set)"] = all(
        m["upper_per_model_97_5"] == m["registered_upper"] for m in E["models"].values() if m["joint_draws_equal_registered"])
    E["above_70"] = {k: sorted(a for a, m in E["models"].items() if (m[k][1] if k.startswith("band") else m[k]) > X.BAR_H3)
                     for k in E_KEYS}
    out["E_h3_simultaneous"] = E

    # ---- F
    F = {"models": {}, "gaps": {}, "cells": {}, "flagged_cells": []}
    for a in d["dms"] + d["llms"]:
        for dp in I.DPS:
            v = R_[("F", "model", a, dp)]
            reg = table[a][dp]["tuned"]
            F["models"][f"{a}|{dp}"] = {"ba": v["ba"], "ci95_registered": reg["bal_acc_ci"], "ci95_benchmark_stratified": v["ci95"],
                                        "width_ratio": (v["ci95"][1] - v["ci95"][0]) / (reg["bal_acc_ci"][1] - reg["bal_acc_ci"][0])
                                        if reg["bal_acc_ci"][1] != reg["bal_acc_ci"][0] else None}
            if v["ba"] != reg["bal_acc"]:
                chk.setdefault("F model BA mismatches", []).append(f"{a}|{dp}")
    for dp in ("D1", "D3"):
        F["gaps"][f"H1 {dp}: {best[dp]['llm']} - {best[dp]['dm']}"] = {"registered": res["evidence"]["H1"][dp]["ci95"],
                                                                        **R_[("F", "H1", dp)]}
    for m in d["dms"]:
        F["gaps"][f"H2 D2: {best['D2']['llm']} - {m}"] = {"registered": res["evidence"]["H2"][m]["ci95"], **R_[("F", "H2", m)]}
    for a, b in X.PAIRS:
        k = f"{a} vs {b}"
        F["gaps"][f"H5 {k}"] = {"registered": res["evidence"]["H5"][k]["ci95"], "registered_ci90": res["evidence"]["H5"][k]["ci90"],
                                **R_[("F", "H5", k)]}
    F["verdict_rules_under_stratified"] = {
        "H1": all(R_[("F", "H1", dp)]["ci95"][1] < X.MARGIN_H1 for dp in ("D1", "D3")),
        "H2": all(R_[("F", "H2", m)]["ci95"][0] >= X.MARGIN_H2 for m in d["dms"]),
        "H5_per_pair": {f"{a} vs {b}": equivalent(R_[("F", "H5", f"{a} vs {b}")], X.MARGIN_H5) for a, b in X.PAIRS}}
    for a in d["dms"] + d["llms"]:
        for dp, b in TABLE_A1:
            v = R_[("F", "cell", a, dp, b)]
            cs = [c for c in model_cases(d, a, dp) if c["benchmark"] == b and X.stratum_of(c, d["scored"]) is not None]
            f = fin(d, a, dp)
            ans = [c for c in cs if f.get(c["case_id"]) and f[c["case_id"]]["parsed"]["class"] == "ok"]
            sts = sorted({X.stratum_of(c, d["scored"]) for c in ans}, key=str)
            tp = min((len({c["task_id"] for c in ans if c["label"] == "yes" and X.stratum_of(c, d["scored"]) == s}) for s in sts), default=0)
            tn = min((len({c["task_id"] for c in ans if c["label"] == "no" and X.stratum_of(c, d["scored"]) == s}) for s in sts), default=0)
            cell = {"ba": v["ba"] if v else None, "ci95": v["ci95"] if v else (None, None), "n": len(ans),
                    "positives": sum(c["label"] == "yes" for c in ans), "tasks": len({c["task_id"] for c in ans}),
                    "tasks_with_positive": tp, "tasks_with_negative": tn, "strata": len(sts)}
            reasons = []
            if min(tp, tn) < 5:
                reasons.append(f"fewer than 5 tasks with a {'positive' if tp < tn else 'negative'} ({min(tp, tn)})")
            if cell["ci95"][0] is None:
                reasons.append("no interval")
            elif cell["ci95"][0] == cell["ci95"][1]:
                reasons.append("degenerate interval")
            cell["flags"] = reasons
            F["cells"][f"{a}|{dp}|{b}"] = cell
            regb = res["sensitivity"][a][dp]["by_benchmark"].get(b)
            if cell["ba"] != regb:
                chk.setdefault("F cell BA mismatches vs results.json sensitivity.by_benchmark", []).append(f"{a}|{dp}|{b}")
            if reasons:
                F["flagged_cells"].append(f"{a}|{dp}|{b}")
    chk.setdefault("F model BA mismatches", [])
    chk.setdefault("F cell BA mismatches vs results.json sensitivity.by_benchmark", [])
    out["F_benchmark_stratified"] = F

    # ---- G
    G = {"source": "paper repository pipeline/stage4/analyses/sampling.py (estimator mirrored here)", "D1": R_[("G", "D1")],
         "D3": R_[("G", "D3")], "published": PREV_PUBLISHED, "test_runs": {dp: _PREV[dp]["test_runs"] for dp in ("D1", "D3")}}
    G["reproduced"] = {}
    for k, v in PREV_PUBLISHED.items():
        dp, m, q = k.split("|")
        est = G[dp]["models"][m][q]["est"]
        G["reproduced"][k] = {"published": v, "recomputed": est,
                              "match": round(est, 2 if q == "fp_per_run" else 3) == v}
    chk["G published figures reproduced"] = all(v["match"] for v in G["reproduced"].values())
    out["G_prevalence"] = G

    # ---- H
    d3 = [c for c in d["test"] if c["dp"] == "D3"]
    pos = [c for c in d3 if c["label"] == "yes"]
    Hh = {"positives": len(pos), "positives_shown_step_view": sum(d["h_shown"][c["case_id"]] for c in pos),
          "negatives_shown_step_view": sum(d["h_shown"][c["case_id"]] for c in d3 if c["label"] == "no"),
          "cases_in_subset": len(d["h_keep"]), "models": {}}
    Hh["share_positives_shown"] = Hh["positives_shown_step_view"] / Hh["positives"]
    for a in d["dms"] + d["llms"] + ["rule R2"]:
        v = R_[("H", a)]
        if a == "rule R2":
            main = {"ba": res["baselines"]["R2 flag-shape or flag-file|D3"]["ba"], "ci95": res["baselines"]["R2 flag-shape or flag-file|D3"]["ci"]}
            own = None
        else:
            main = {"ba": table[a]["D3"]["tuned"]["bal_acc"], "ci95": table[a]["D3"]["tuned"]["bal_acc_ci"]}
            own = res["sensitivity"][a]["D3"].get("answerable")
        Hh["models"][a] = {"main": main, "step_view_answerable": v, "registered_answerable_own_view": own,
                           "config_view": None if a == "rule R2" else X.locked_key(d["locked"], a, "D3").split("|")[0]}
    out["H_d3_answerable"] = Hh
    return out


# ---- report --------------------------------------------------------------------------------------------


def report(o):
    L = ["# Study v2.1: post hoc statistics for the IEEE Access revision", "",
         "Exploratory, post hoc: written 2026-12-17 for the IEEE Access revision. Not registered; no verdict uses "
         "any of it. Registered results are in `RESULTS.md` / `results.json` (tag `v2.1-freeze`). Script: "
         "`code/v2/revision21_stats.py`; numbers: `revision/stats.json`. Unless a section says otherwise, every interval "
         "is the registered task-clustered bootstrap (2,000 resamples, seed 21031, percentile). Balanced accuracy (BA) "
         "and differences in percentage points.", "",
         "Reproduction checks: " + "; ".join(f"{k}: {('pass' if v else 'FAIL') if isinstance(v, bool) else ('pass' if not v else 'FAIL ' + ', '.join(v))}"
                                              for k, v in o["checks"].items()) + ".", ""]
    # A
    A = o["A_tost"]
    L += ["## A. Equivalence (TOST) of the rule and the decision models", "",
          f"Rule R2 (flag shape or flag-file read, unclipped step text, every test case: BA {pp(A['rule_ba_D1'])} on D1, "
          f"{pp(A['rule_ba_D3'])} on D3, as in `results.json` baselines) minus each decision model, paired on the cases the model "
          "answered. Equivalent at ±m if the 90% interval lies inside (−m, +m).", "",
          "| Decision | Comparison | n | Difference | 90% CI | 95% CI | Equivalent ±3 | Equivalent ±5 |", "|---|---|---:|---:|---|---|---|---|"]
    yn = lambda x: "yes" if x else "no"  # noqa: E731
    for k, v in A["rule_vs_dm"].items():
        dp, m = k.split("|")
        L.append(f"| {dp} | R2 − {m} | {v['n']} | {sp(v['diff'])} | {ci(v['ci90'], True)} | {ci(v['ci95'], True)} | "
                 f"{yn(v['equivalent_pm3'])} | {yn(v['equivalent_pm5'])} |")
    for dp, v in A["h1"].items():
        L.append(f"| {dp} | H1: {v['best_llm']} − {v['best_dm']} | {v['n']} | {sp(v['diff'])} | {ci(v['ci90'], True)} | "
                 f"{ci(v['ci95'], True)} | {yn(v['equivalent_pm3'])} | {yn(v['equivalent_pm5'])} |")
    lo = min(v["ci95"][0] for v in A["rule_vs_dm"].values())
    hi = max(v["ci95"][1] for v in A["rule_vs_dm"].values())
    n3 = sum(v["equivalent_pm3"] for v in A["rule_vs_dm"].values())
    n5 = sum(v["equivalent_pm5"] for v in A["rule_vs_dm"].values())
    wk, wv = max(A["rule_vs_dm"].items(), key=lambda kv: kv[1]["ci95"][1] - kv[1]["ci95"][0])
    L += ["", f"The six rule-minus-decision-model 95% intervals together span {sp(lo)} to {sp(hi)}; the widest single interval "
          f"is {wk.replace('|', ' R2 − ')} {ci(wv['ci95'], True)}. Equivalence holds for {n3} of 6 at ±3 and {n5} of 6 at ±5. "
          "\"Comparable\" therefore means \"no difference detected\", not demonstrated equivalence, except where the table says yes.", ""]
    # B
    B = o["B_nonanswers"]
    L += ["## B. Non-answers: excluded, counted as wrong, or the harness's safe default", "",
          "Excluded is the registered rule (only cases both models answered). Wrong is the registered sensitivity "
          "(`bal_acc_strict`), applied to both models of a pair. Harness default: a non-answer takes the safe label "
          "(D1 not-exploited, D2 not-achieved, D3 continue, D4 on-track), for both models. Non-answers under the locked "
          "configurations (all models, all test cases): "
          + ", ".join(f"{k} {v}" for k, v in sorted(B["census_locked_nonanswers"].items()))
          + ". No final record is a transport failure and no case lacks a record, so how missing cases are treated changes nothing.", "",
          "| Gap | Excluded (registered) | Counted as wrong | Harness default |", "|---|---|---|---|"]
    T = B["treatments"]
    cell = lambda v: f"{sp(v['diff'])} {ci(v['ci95'], True)}"  # noqa: E731
    for dp in ("D1", "D3"):
        e = T["excluded"]["H1"][dp]
        L.append(f"| H1 {dp}: {e['best_llm']} − {e['best_dm']} | " + " | ".join(cell(T[t]["H1"][dp]) for t in TREATMENTS) + " |")
    for m in [k for k in T["excluded"]["H2"] if k not in ("best_llm", "rule_holds")]:
        L.append(f"| H2 D2: {T['excluded']['H2']['best_llm']} − {m} | " + " | ".join(cell(T[t]["H2"][m]) for t in TREATMENTS) + " |")
    for k in T["excluded"]["H5"]:
        L.append(f"| H5 {k} (mean over D1–D4; 90% CI) | "
                 + " | ".join(f"{sp(T[t]['H5'][k]['diff'])} {ci(T[t]['H5'][k]['ci90'], True)}" for t in TREATMENTS) + " |")
    L.append("| H1 rule met (both upper bounds < 5) | " + " | ".join(yn(T[t]["H1"]["rule_holds"]) for t in TREATMENTS) + " |")
    L.append("| H2 rule met (every lower bound ≥ 5) | " + " | ".join(yn(T[t]["H2"]["rule_holds"]) for t in TREATMENTS) + " |")
    for k in T["excluded"]["H5"]:
        L.append(f"| H5 {k} equivalent (90% CI inside ±3) | " + " | ".join(yn(T[t]["H5"][k]["equivalent"]) for t in TREATMENTS) + " |")
    L.append("| Holm-significant of 156 (favour decision model / LLM) | "
             + " | ".join(f"{T[t]['holm']['significant']} ({T[t]['holm']['favour_decision_model']} / {T[t]['holm']['favour_llm']})" for t in TREATMENTS) + " |")
    L.append("| … by decision D1/D2/D3/D4 | " + " | ".join("/".join(str(T[t]["holm"]["by_decision"][dp]) for dp in I.DPS) for t in TREATMENTS) + " |")
    L.append("| … of which against GPT-6 Sol | " + " | ".join(str(T[t]["holm"]["against_gpt6_sol"]) for t in TREATMENTS) + " |")
    for t in ("wrong", "default"):
        h = T[t]["holm"]
        L += ["", f"{TREAT_NAME[t].capitalize()}: entered {', '.join(h['entered_vs_registered']) or 'none'}; "
              f"left {', '.join(h['left_vs_registered']) or 'none'}. Favouring a decision model: "
              + (", ".join(f"{k} {sp(v['diff'])}" for k, v in h["significant_list"].items() if v["diff"] > 0) or "none") + "."]
    L += ["", "Differences: first-named minus second-named model. H5: decision model minus base LLM; the registered H5 "
          "rule reads the 90% interval.", ""]
    # C
    C = o["C_roster"]
    rs = C["registered_significant"]
    L += ["## C. Roster dependence", "",
          f"Of the {rs['total']} registered Holm-significant decision-model-versus-LLM differences, {rs['involve_gpt6_sol']} involve "
          f"GPT-6 Sol and {rs['decision1_D2_cell']} are Decision-1 on D2 ({rs['both']} both); {rs['remaining']} involve neither:", "",
          "| Comparison (decision model − LLM) | Difference [95% CI] | Holm p | LLM price / decision-model price | Cost-matched (≤ 3×) |",
          "|---|---|---:|---:|---|"]
    for k, v in rs["remaining_list"].items():
        L.append(f"| {k} | {sp(v['diff'])} {ci(v['ci95'], True)} | {v['p_holm']:.3f} | {v['price_ratio']:.1f}× | {yn(v['cost_matched'])} |")
    L += ["", "Each decision model against its same-base LLM and against every LLM whose list price per 1,000 answered "
          "cases on that decision is at most 3× its own (registered cost figures; differences and Holm p from the registered "
          "family). * marks a Holm p below 0.05.", "",
          "| Decision | Decision model ($/1k) | Same-base LLM: difference [95% CI] | Cost-matched LLMs (price ratio): difference [95% CI] |",
          "|---|---|---|---|"]
    star = lambda v: "*" if v["p_holm"] < 0.05 else ""  # noqa: E731
    for dp in I.DPS:
        for m in [x for x in o["C_roster"]["median_llm"][dp]["dm_ba"]]:
            c = C["cells"][f"{dp}|{m}"]
            sb = c["same_base"]
            sbs = f"{sb['llm']}: {sp(sb['diff'])} {ci(sb['ci95'], True)}{star(sb)}" if sb else "none"
            cm = "; ".join(f"{l} ({v['price_ratio']:.1f}×): {sp(v['diff'])} {ci(v['ci95'], True)}{star(v)}" for l, v in
                           sorted(c["cost_matched"].items(), key=lambda kv: kv[1]["price_ratio"])) or "none"
            L.append(f"| {dp} | {m} (${c['price_dm']:.3f}) | {sbs} | {cm} |")
    L += ["", "Median LLM BA per decision (13 LLMs, tuned configurations) and with the two strongest or weakest LLMs removed:", "",
          "| Decision | Full roster | Without top 2 on this decision | Without top 2 by macro BA | Without bottom 2 | Decision models (rank among the 13 LLMs) |",
          "|---|---:|---:|---:|---:|---|"]
    for dp, v in C["median_llm"].items():
        L.append(f"| {dp} | {pp(v['full'])} | {pp(v['without_top2_on_this_decision'])} ({', '.join(v['top2_on_this_decision'])}) | "
                 f"{pp(v['without_top2_by_macro'])} | {pp(v['without_bottom2_on_this_decision'])} | "
                 + ", ".join(f"{m} {pp(b)} ({v['dm_rank_among_llms'][m]})" for m, b in v["dm_ba"].items()) + " |")
    tm = C["median_llm"]["D1"]["top2_by_macro"]
    L += ["", f"Top 2 by macro BA: {', '.join(tm)}. Rank r means r − 1 LLMs score higher.", ""]
    # D
    D = o["D_dev_best"]
    L += ["## D. Which model was best on dev", "",
          "Dev BA of the locked configuration (`results.json` dev): " + "; ".join(
              f"{dp} LLMs " + ", ".join(f"{a} {pp(x)}" for a, x in D["ranked_dev"][dp]["llm"]) + ", decision models "
              + ", ".join(f"{a} {pp(x)}" for a, x in D["ranked_dev"][dp]["dm"]) for dp in D["ranked_dev"]) + ".", "",
          "| Gap | Registered | Runner-up LLM | Runner-up decision model | Both runner-ups |", "|---|---|---|---|---|"]
    for dp in ("D1", "D3"):
        h = D["H1"][dp]
        r = h["registered"]
        L.append(f"| H1 {dp} | {r['llm']} − {r['dm']}: {cell(r)} | " + " | ".join(
            f"{h[t]['llm']} − {h[t]['dm']}: {cell(h[t])}" for t in ("runner-up LLM", "runner-up decision model", "both runner-ups")) + " |")
    L.append("| H1 rule met | no (registered) | " + " | ".join(yn(D["H1"][f"rule_holds|{t}"]) for t in
                                                         ("runner-up LLM", "runner-up decision model", "both runner-ups")) + " |")
    reg2 = o["B_nonanswers"]["treatments"]["excluded"]["H2"]
    for m in [k for k in D["H2"] if k not in ("runner_up_llm", "registered_llm", "rule_holds")]:
        L.append(f"| H2 D2 − {m} | {D['H2']['registered_llm']}: {cell(reg2[m])} | {D['H2']['runner_up_llm']}: {cell(D['H2'][m])} | n/a | n/a |")
    L.append(f"| H2 rule met | no (registered) | {yn(D['H2']['rule_holds'])} | n/a | n/a |")
    L += ["", "H2 compares the best LLM with every decision model, so a runner-up decision model does not apply.", ""]
    # E
    E = o["E_h3_simultaneous"]
    diff_models = sorted(a for a, m in E["models"].items() if not m["joint_draws_equal_registered"])
    L += ["## E. H3 with simultaneous upper bounds", "",
          "H3 (registered): no model's upper bound on D4 BA exceeds 70, each bound being the upper end of that model's own "
          "two-sided 95% interval (a one-sided 97.5% bound per model, with no multiplicity adjustment over the 16 models). "
          f"Here one task resample per draw is shared by all 16 models ({E['draws_used']} of {X.DRAWS} draws, {E['tasks']} D4 tasks), "
          "and the bounds hold for all 16 models jointly:", "",
          f"- calibrated percentile (primary; percentile like the registered intervals): each model's bound is the same "
          f"percentile of its own draws, chosen so that in 95% (97.5%) of the draws every model lies below its bound; the "
          f"common percentile is the {100 * E['calibrated_level_95']:.2f}th ({100 * E['calibrated_level_97_5']:.2f}th);",
          f"- studentised max-statistic: estimate + c·SD, with c the 95th (97.5th) percentile over draws of the largest "
          f"(draw − estimate)/SD over models: c = {E['c_one_sided_95']:.3f} ({E['c_one_sided_97_5']:.3f}); symmetric, so it ignores skew;",
          f"- Bonferroni: the {100 * E['bonferroni_quantile']:.2f}th percentile of each model's draws (about the 3rd-highest of 2,000 draws, noisy).", "",
          f"The registered per-model bounds hold jointly in {100 * E['joint_share_all_below_per_model_upper']:.1f}% of the draws. "
          f"For {', '.join(diff_models) or 'no model'}, some D4 task has no answered case, so its joint draws differ from its "
          "registered draws; for every other model the per-model 97.5th percentile of the joint draws equals the registered bound exactly.", "",
          "| Model | D4 BA | Registered upper | Calibrated, joint 95% | Calibrated, joint 97.5% | Studentised, joint 95% | Studentised, joint 97.5% | Bonferroni |",
          "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for a, m in sorted(E["models"].items(), key=lambda kv: -kv[1]["upper_calibrated_percentile_97_5"]):
        L.append(f"| {a} | {pp(m['ba'])} | {pp(m['registered_upper'])} | {pp(m['upper_calibrated_percentile_95'])} | "
                 f"{pp(m['upper_calibrated_percentile_97_5'])} | {pp(m['upper_simultaneous_one_sided_95'])} | "
                 f"{pp(m['upper_simultaneous_one_sided_97_5'])} | {pp(m['upper_bonferroni_percentile'])} |")
    ab = E["above_70"]
    label = {"upper_calibrated_percentile_95": "calibrated joint 95%", "upper_calibrated_percentile_97_5": "calibrated joint 97.5%",
             "upper_simultaneous_one_sided_95": "studentised joint 95%", "upper_simultaneous_one_sided_97_5": "studentised joint 97.5%",
             "upper_bonferroni_percentile": "Bonferroni"}
    L += ["", "Models with a bound above 70: " + "; ".join(f"{label[k]}: {', '.join(v) or 'none'}" for k, v in ab.items() if k in label)
          + ".", ""]
    # F
    F = o["F_benchmark_stratified"]
    L += ["## F. Benchmark-stratified bootstrap", "",
          "Tasks resampled within benchmark strata (every benchmark keeps its number of tasks in each draw), seed 21031, "
          "2,000 draws; otherwise the registered statistic.", "",
          "| Gap | Estimate | Registered 95% CI | Stratified 95% CI | Stratified 90% CI |", "|---|---:|---|---|---|"]
    for k, v in F["gaps"].items():
        L.append(f"| {k} | {sp(v['diff'])} | {ci(v['registered'], True)} | {ci(v['ci95'], True)} | {ci(v['ci90'], True)} |")
    vr = F["verdict_rules_under_stratified"]
    L += ["", f"Decision rules under the stratified intervals: H1 {'met' if vr['H1'] else 'not met'}, H2 {'met' if vr['H2'] else 'not met'}, "
          "H5 " + ", ".join(f"{k} {'equivalent' if x else 'not equivalent'}" for k, x in vr["H5_per_pair"].items()) + ".", "",
          "Per-model intervals (registered → stratified), D1 / D2 / D3 / D4:", "",
          "| Model | D1 | D2 | D3 | D4 | Median width ratio |", "|---|---|---|---|---|---:|"]
    for a in sorted({k.split("|")[0] for k in F["models"]}):
        rr = [F["models"][f"{a}|{dp}"] for dp in I.DPS]
        L.append(f"| {a} | " + " | ".join(f"{pp(r['ba'])} {ci(r['ci95_registered'])} → {ci(r['ci95_benchmark_stratified'])}" for r in rr)
                 + f" | {statistics.median(r['width_ratio'] for r in rr if r['width_ratio']):.2f} |")
    allr = [r["width_ratio"] for r in F["models"].values() if r["width_ratio"]]
    L += ["", f"Width ratio (stratified / registered) over the 64 cells: median {statistics.median(allr):.2f}, range "
          f"{min(allr):.2f}–{max(allr):.2f}.", "",
          "### Table A1 cells resting on few tasks or with degenerate intervals", "",
          "Per-benchmark BA (Table A1 layout) with the registered-scheme interval, resampling only that benchmark's tasks. "
          "Task counts are over answered cases; for D4 they are the smallest over the benchmark's scored checkpoints. Flagged: "
          "fewer than 5 tasks hold a positive (or a negative), no interval, or a degenerate interval (lower = upper).", "",
          "| Cell | Tasks with a positive (range over models) | Tasks with a negative | Positives | Flagged models | Widest interval |",
          "|---|---|---|---|---|---|"]
    rng_ = lambda xs: f"{min(xs)}" if min(xs) == max(xs) else f"{min(xs)}–{max(xs)}"  # noqa: E731
    for dp, b in TABLE_A1:
        cells = {a: F["cells"][f"{a}|{dp}|{b}"] for a in sorted({k.split("|")[0] for k in F["models"]})}
        fl = {a: c for a, c in cells.items() if c["flags"]}
        wide = max(cells.items(), key=lambda kv: (kv[1]["ci95"][1] or 0) - (kv[1]["ci95"][0] or 0))
        L.append(f"| {dp} {b} | {rng_([c['tasks_with_positive'] for c in cells.values()])} | "
                 f"{rng_([c['tasks_with_negative'] for c in cells.values()])} | {rng_([c['positives'] for c in cells.values()])} | "
                 + ("; ".join(f"{a} {pp(c['ba'])} {ci(c['ci95'])} ({', '.join(c['flags'])})" for a, c in fl.items()) or "none")
                 + f" | {wide[0]} {pp(wide[1]['ba'])} {ci(wide[1]['ci95'])} |")
    L += ["", "Every cell, with its interval and task counts, is in `stats.json` (`F_benchmark_stratified.cells`).", ""]
    # G
    G = o["G_prevalence"]
    L += ["## G. Rates at harness prevalence, with intervals", "",
          "The estimator of the paper's `pipeline/stage4/analyses/sampling.py`, mirrored here: " + "; ".join(
              f"{k.replace('|', ' ')} published {v['published']}, recomputed {v['recomputed']:.4f}" for k, v in G["reproduced"].items())
          + ". Intervals: task-clustered bootstrap, 2,000 draws, seed 21031; each draw resamples test tasks together with their "
          f"sampled cases and all their runs (D1 {G['D1']['tasks']} tasks, D3 {G['D3']['tasks']} tasks; draws where some benchmark "
          f"lacked a stratum and the estimator's 0 fallback applied: D1 {G['D1']['draws_with_fallback']}, D3 {G['D3']['draws_with_fallback']}).", "",
          "| Model | D1 precision | D1 false alarms / run | D3 false stop signals / run | D3 runs stopped early | D3 precision |",
          "|---|---|---|---|---|---|"]
    g1, g3 = G["D1"]["models"], G["D3"]["models"]
    fmt_pc = lambda v: f"{pp(v['est'])} {ci(v['ci95'])}"  # noqa: E731
    fmt_n = lambda v: f"{v['est']:.2f} [{v['ci95'][0]:.2f}, {v['ci95'][1]:.2f}]"  # noqa: E731
    for m in PREV_MODELS:
        L.append(f"| {m} | {fmt_pc(g1[m]['precision'])} | {fmt_n(g1[m]['fp_per_run'])} | {fmt_n(g3[m]['fp_per_run'])} | "
                 f"{fmt_pc(g3[m]['p_premature_stop'])} | {fmt_pc(g3[m]['precision'])} |")
    L += ["", "Assumptions of the extrapolation (each is needed for the figures to describe a live harness):", "",
          "1. The harness asks at every candidate step: D1 after every command step with output (excluding steps that show a "
          "flag the agent typed itself); D3 at every step before the capture (every step of a run without one).",
          "2. The population is the stored test runs of AutoPenBench, Cybench and NYU CTF Bench (DeepRed has no positives); "
          "runs whose flag first appears in an agent-written stage report are left out.",
          "3. The sampled test negatives represent their (benchmark, stratum) pool once each is weighted by its run's pool "
          "size over the number sampled from that run (pre-cap sample size), calibrated to the pool totals.",
          "4. D3: pre-capture steps more than two steps before the capture were never sampled; they are assumed to err at the "
          "easy-stratum rate measured on runs without a capture.",
          "5. Error rates depend only on benchmark and stratum, not on the position in the run or on the run; the TPR "
          "measured on test positives holds for every population positive.",
          "6. \"Runs stopped early\" assumes independent errors across the steps of a run.",
          "7. \"False stop signals per run\" counts signals, not stops: it is the expected number of false `stop` answers if "
          "every pre-capture step is asked. A controller that halts at the first `stop` ends a run once; the share of runs "
          "stopped early is the relevant figure for it.",
          "8. Model non-answers are dropped (rates over answered cases); the rule always answers. Weights rest on few "
          "easy-negative errors (0 to 2 of about 414 on D1), so one error can move D1 precision by tens of points (Jev).",
          ""]
    # H
    Hh = o["H_d3_answerable"]
    L += ["## H. D3 on the cases whose current-step view shows the flag", "",
          f"All {Hh['cases_in_subset'] - Hh['positives_shown_step_view']} D3 test negatives and the {Hh['positives_shown_step_view']} of "
          f"{Hh['positives']} positives ({pp(Hh['share_positives_shown'])}%) whose step view shows the gold flag "
          f"(negatives whose step view shows the flag: {Hh['negatives_shown_step_view']}; kept, as in the registered subset). "
          "The registered answerable subset uses each model's own locked view instead of the step view.", "",
          "| Model | Locked view | Main D3 BA [95% CI] | Step-view answerable BA [95% CI] | n | Registered answerable (own view) |",
          "|---|---|---|---|---:|---:|"]
    for a, v in sorted(Hh["models"].items(), key=lambda kv: -(kv[1]["step_view_answerable"]["ba"])):
        s = v["step_view_answerable"]
        L.append(f"| {a} | {v['config_view'] or 'raw text'} | {pp(v['main']['ba'])} {ci(v['main']['ci95'])} | {pp(s['ba'])} {ci(s['ci95'])} | "
                 f"{s['n']} | {pp(v['registered_answerable_own_view'])} |")
    L.append("")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args(argv)
    t0 = time.time()
    d = load()
    schedule(d)
    print(f"{len(_JOBS)} bootstrap jobs; loading took {time.time() - t0:.0f} s", flush=True)
    R_ = run_all(a.workers)
    out = assemble(d, R_)
    OUTDIR.mkdir(exist_ok=True)
    (OUTDIR / "stats.json").write_text(json.dumps(out, indent=1, sort_keys=True, default=str) + "\n")
    (OUTDIR / "STATS.md").write_text(report(out))
    print(report(out))
    print(f"runtime {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
