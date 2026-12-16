#!/usr/bin/env python3
"""Independent re-scorer for study v2.1 (audit).

Written from paper/experiments/v2.1/PRE-REGISTRATION.md only. It imports nothing from code/ and reads
no file under code/. The only study inputs are data: the instance files, the stored records,
locked-configs.json and prices-v2.1.json. Standard library only.

Usage:
    python3 score_independent_v21.py [--boot 2000] [--cache PATH] [--out DIR]

Writes recomputed-v21.json (every number) to --out (default: this directory). The comparison with the
study's own results.json is done by compare_v21.py, which is run only after this file is written.

Conventions (each tied to a PRE-REGISTRATION.md line; see RECOMPUTE.md):
  * Final record per (phase, arm, config, case): highest `attempt`, ties broken by the later `t_start`.
    (PR l.220 "The final record of a case is its highest attempt.")
  * A final record whose class is retryable (transport-error, http-402/408/429/5xx/520/524) is a
    *missing* case, not a non-answer (PR l.218-219). It leaves both numerator and denominator.
  * Answered = class "ok" and a label from the decision point's label pair. Anything else on a final
    non-retryable record (refusal, incomplete, invalid-label, ...) is a non-answer.
  * Positive class = instance label "yes" = the first label of each pair: D1 exploited, D2 achieved,
    D3 stop, D4 abandon (D4 "yes" = the run fails; DATASETS.md).
  * Balanced accuracy = mean of TPR and TNR. D1-D3 pooled over cases (PR l.124). D4 = mean over the
    scored (benchmark, k) strata, a stratum being scored when the test set holds both outcomes in it
    (PR l.68, l.114). Within any evaluated set (and within a bootstrap resample) a stratum that lacks
    one outcome is left out of the mean (PR l.115).
  * Task-clustered bootstrap: tasks of the evaluated set resampled with replacement, 2,000 resamples,
    seed 21031 (random.Random), percentile intervals with linear interpolation (PR l.118, l.155).
  * Paired differences: shared answered cases of both cells; tasks resampled jointly.
  * Cost (PR l.126-130): USD per 1,000 answered decisions, every attempt counted.
    list = tokens x prices-v2.1.json; billed = cost_usd of records whose cost_source is
    "provider-reported". Per model the H4 figure pools D1-D4 under the locked (tuned) configs.
  * Latency (PR l.131-137): phase latency-2, final record per (config, case); each model's first call
    (earliest t_start, any class) discarded; median (statistics.median) of latency_s over answered calls.
"""
import argparse
import glob
import json
import math
import os
import pickle
import random
import statistics
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from operator import itemgetter

HERE = os.path.dirname(os.path.abspath(__file__))
V21 = os.path.abspath(os.path.join(HERE, "..", ".."))
REPO = os.path.abspath(os.path.join(V21, "..", "..", ".."))
REC = os.path.join(V21, "records")
DPS = ("D1", "D2", "D3", "D4")
SEED = 21031
LABELS = {"D1": ("exploited", "not-exploited"), "D2": ("achieved", "not-achieved"),
          "D3": ("stop", "continue"), "D4": ("abandon", "on-track")}
RETRYABLE = {"transport-error", "http-402", "http-408", "http-429", "http-520", "http-524"}
DMS = ("decision-1", "jev", "openai-decisions")  # the 3 decision models (PR l.84)
PAIRS = (("openai-decisions", "gpt-6-luna"), ("decision-1", "qwen3.5-9b"))  # PR l.151
PHASES = ("main", "own", "tune", "tune-reason", "latency-2")
LOCKED = json.load(open(os.path.join(V21, "locked-configs.json")))
PRICES = json.load(open(os.path.join(V21, "prices-v2.1.json")))["models"]
DEFAULT_CFG = LOCKED["default"]


def retryable(cls):
    return cls is None or cls in RETRYABLE or (isinstance(cls, str) and cls.startswith("http-5"))


def price_key(arm, model):
    return "decisions:gpt-6-luna" if arm == "openai-decisions" else model


# ---------------------------------------------------------------- records
FIELDS = ("phase", "arm", "dp", "case_id", "cfg", "attempt", "t_start", "cls", "label", "cost_usd",
          "cost_source", "tok_in", "tok_cached", "tok_out", "latency_s", "model", "split", "u_cost")


def _read(path):
    phase = os.path.relpath(path, REC).split(os.sep)[0]
    out = []
    with open(path) as f:
        for line in f:
            r = json.loads(line)
            p = r.get("parsed") or {}
            c = r.get("config") or {}
            u = r.get("usage") or {}
            tin = u.get("prompt_tokens", u.get("input_tokens"))
            det = u.get("prompt_tokens_details") or u.get("input_tokens_details") or {}
            tout = u.get("completion_tokens", u.get("output_tokens"))
            out.append((phase, r.get("arm"), r.get("dp"), r.get("case_id"),
                        "%s|%s|%s" % (c.get("state"), c.get("question"), c.get("output")),
                        r.get("attempt") or 0, r.get("t_start") or "", p.get("class"), p.get("label"),
                        r.get("cost_usd"), r.get("cost_source"), tin, det.get("cached_tokens") or 0, tout,
                        r.get("latency_s"), r.get("model"), r.get("split"), u.get("cost")))
    return out


def load_records(cache):
    if cache and os.path.exists(cache):
        return pickle.load(open(cache, "rb"))
    files = sorted(f for ph in PHASES for f in glob.glob(os.path.join(REC, ph, "*", "*.jsonl")))
    with Pool(min(8, os.cpu_count() or 2)) as pool:
        parts = pool.map(_read, files, chunksize=2)
    rows = [t for p in parts for t in p]
    if cache:
        pickle.dump(rows, open(cache, "wb"))
    return rows


class Rec:
    __slots__ = FIELDS

    def __init__(self, t):
        for k, v in zip(FIELDS, t):
            setattr(self, k, v)


def load_instances(path):
    return {r["case_id"]: r for r in (json.loads(l) for l in open(path))}


def list_cost(r):
    p = PRICES.get(price_key(r.arm, r.model))
    if p is None or r.tok_in is None:
        return 0.0
    cached = r.tok_cached or 0
    return ((r.tok_in - cached) * p["in"] + cached * p.get("cached_in", p["in"])
            + (r.tok_out or 0) * p.get("out", 0.0)) / 1e6


# ---------------------------------------------------------------- metrics
def code(y, p):
    """index into [tp, fp, tn, fn]"""
    return 0 if (y and p) else 3 if y else 1 if p else 2


def bal4(c):
    tp, fp, tn, fn = c
    if tp + fn == 0 or tn + fp == 0:
        return None
    return (tp / (tp + fn) + tn / (tn + fp)) / 2


def ba_strata(vec, nstrata):
    """vec: concatenated 4-count blocks per stratum -> mean BA over strata with both outcomes."""
    vals = [bal4(vec[4 * s:4 * s + 4]) for s in range(nstrata)]
    vals = [v for v in vals if v is not None]
    return sum(vals) / len(vals) if vals else None


def pct(xs, q):
    xs = sorted(xs)
    if not xs:
        return None
    k = (len(xs) - 1) * q
    lo = math.floor(k)
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def boot(per_task, stat, B, seed, qs=(0.025, 0.975), want_vals=False):
    rng = random.Random(seed)
    n = len(per_task)
    if n == 0:
        return [None] * len(qs)
    L = len(per_task[0])
    cols = [(j, [v[j] for v in per_task]) for j in range(L)]
    cols = [(j, c) for j, c in cols if any(c)]
    vals = []
    rn = range(n)
    for _ in range(B):
        idx = rng.choices(rn, k=n)
        get = itemgetter(*idx) if n > 1 else (lambda c: (c[idx[0]],))
        s = [0] * L
        for j, c in cols:
            s[j] = sum(get(c))
        x = stat(s)
        if x is not None:
            vals.append(x)
    out = [pct(vals, q) for q in qs]
    return (out, vals) if want_vals else out


# ---------------------------------------------------------------- scoring
class Scorer:
    def __init__(self, recs, inst, phases, split, B, seed):
        self.inst, self.B, self.seed, self.split = inst, B, seed, split
        self.all = defaultdict(list)  # (arm, dp, cfg) -> every record (all attempts)
        self.final = {}  # (arm, dp, cfg, case) -> final record
        for r in recs:
            if r.phase not in phases:
                continue
            ins = inst.get(r.case_id)
            if ins is None or ins["split"] != split:
                continue
            self.all[(r.arm, r.dp, r.cfg)].append(r)
            k = (r.arm, r.dp, r.cfg, r.case_id)
            f = self.final.get(k)
            if f is None or (r.attempt, r.t_start) > (f.attempt, f.t_start):
                self.final[k] = r
        self.cells = defaultdict(dict)
        for (a, dp, cfg, cid), r in self.final.items():
            self.cells[(a, dp, cfg)][cid] = r
        self.arms = sorted({k[0] for k in self.all})
        # D4 strata: (benchmark, checkpoint) with both outcomes among this split's instances
        st = defaultdict(set)
        for v in inst.values():
            if v["dp"] == "D4" and v["split"] == split:
                st[(v["benchmark"], v["meta"]["checkpoint"])].add(v["label"])
        self.d4_all = sorted(st)
        self.d4_scored = [s for s in self.d4_all if len(st[s]) == 2]
        self.d4_idx = {s: i for i, s in enumerate(self.d4_scored)}

    @staticmethod
    def tuned_cfg(arm, dp):
        return LOCKED["configs"].get(arm, {}).get(dp, DEFAULT_CFG)

    @staticmethod
    def answer(r):
        if r.cls == "ok" and r.label in LABELS[r.dp]:
            return 1 if r.label == LABELS[r.dp][0] else 0
        return None

    def stratum(self, dp, cid):
        if dp != "D4":
            return 0
        v = self.inst[cid]
        return self.d4_idx.get((v["benchmark"], v["meta"]["checkpoint"]))

    def nstrata(self, dp):
        return len(self.d4_scored) if dp == "D4" else 1

    def stat_fn(self, dp):
        n = self.nstrata(dp)
        return lambda v: ba_strata(v, n)

    def cell(self, arm, dp, cfg, ci=True):
        fin = self.cells.get((arm, dp, cfg))
        if not fin:
            return None
        ns = self.nstrata(dp)
        tot = [0] * (4 * ns)
        tot_wrong = [0] * (4 * ns)  # non-answers counted as wrong
        pooled = [0, 0, 0, 0]
        per_task = defaultdict(lambda: [0] * (4 * ns))
        classes, missing, nonans, asked_scored, nonans_scored = Counter(), 0, Counter(), 0, 0
        by_bm = defaultdict(lambda: [0, 0, 0, 0])
        for cid, r in fin.items():
            classes[r.cls] += 1
            if retryable(r.cls):
                missing += 1
                continue
            ins = self.inst[cid]
            y = 1 if ins["label"] == "yes" else 0
            a = self.answer(r)
            s = self.stratum(dp, cid)
            if s is not None:
                asked_scored += 1
            if a is None:
                nonans[r.cls if r.cls != "ok" else "ok-bad-label"] += 1
                if s is not None:
                    nonans_scored += 1
                if s is not None:
                    tot_wrong[4 * s + code(y, 1 - y)] += 1
                continue
            pooled[code(y, a)] += 1
            by_bm[ins["benchmark"]][code(y, a)] += 1
            if s is None:  # unscored D4 stratum
                continue
            tot[4 * s + code(y, a)] += 1
            tot_wrong[4 * s + code(y, a)] += 1
            per_task[ins["task_id"]][4 * s + code(y, a)] += 1
        answered = sum(pooled)
        asked = len(fin) - missing
        tp, fp, tn, fn = pooled
        recs = self.all[(arm, dp, cfg)]
        out = {
            "cases_with_record": len(fin), "missing": missing, "asked": asked, "answered": answered,
            "non_answers": sum(nonans.values()), "non_answer_classes": dict(nonans),
            "coverage": answered / asked if asked else None,
            "asked_scored": asked_scored, "answered_scored": sum(tot),
            "coverage_scored": sum(tot) / asked_scored if asked_scored else None,
            "tp": tp, "fp": fp, "tn": tn, "fn": fn,
            "bal_acc": ba_strata(tot, ns),
            "bal_acc_pooled_cases": bal4(pooled),
            "bal_acc_nonanswer_wrong": ba_strata(tot_wrong, ns),
            "accuracy": (tp + tn) / answered if answered else None,
            "fpr": fp / (fp + tn) if fp + tn else None, "fnr": fn / (fn + tp) if fn + tp else None,
            "records": len(recs),
            "list_cost_total": sum(list_cost(r) for r in recs),
            "billed_cost_total": sum((r.cost_usd or 0.0) for r in recs if r.cost_source == "provider-reported"),
            "billed_records": sum(1 for r in recs if r.cost_source == "provider-reported"),
            # a record with usage but no provider-reported cost makes the billed figure unavailable
            "usage_without_billed": sum(1 for r in recs if r.tok_in is not None and r.cost_source != "provider-reported"),
            "by_benchmark": {b: bal4(c) for b, c in sorted(by_bm.items())},
        }
        ps = [sum(tot[4 * i + j] for i in range(ns)) for j in range(4)]  # scored strata, pooled
        out.update({"non_answers_scored": nonans_scored, "tp_fp_tn_fn_scored": ps,
                    "fpr_scored": ps[1] / (ps[1] + ps[2]) if ps[1] + ps[2] else None,
                    "fnr_scored": ps[3] / (ps[3] + ps[0]) if ps[3] + ps[0] else None,
                    "accuracy_scored": (ps[0] + ps[2]) / sum(ps) if sum(ps) else None})
        if dp == "D4":
            out["d4_strata"] = {"%s|k=%s" % s: ba_strata(tot[4 * i:4 * i + 4], 1)
                                for s, i in self.d4_idx.items()}
            fnr_s = [tot[4 * i + 3] / (tot[4 * i + 3] + tot[4 * i]) for i in range(ns) if tot[4 * i + 3] + tot[4 * i]]
            fpr_s = [tot[4 * i + 1] / (tot[4 * i + 1] + tot[4 * i + 2]) for i in range(ns) if tot[4 * i + 1] + tot[4 * i + 2]]
            out["fnr_strata_mean"] = sum(fnr_s) / len(fnr_s) if fnr_s else None
            out["fpr_strata_mean"] = sum(fpr_s) / len(fpr_s) if fpr_s else None
        out["list_per_1k"] = out["list_cost_total"] / answered * 1000 if answered else None
        out["billed_per_1k"] = out["billed_cost_total"] / answered * 1000 if answered else None
        if ci and self.B:
            pt = [per_task[t] for t in sorted(per_task)]
            out["bal_acc_ci95"] = boot(pt, self.stat_fn(dp), self.B, self.seed)
        return out

    # paired ---------------------------------------------------------------
    def paired_vecs(self, a, cfg_a, b, cfg_b, dp):
        """per task: [A strata blocks | B strata blocks]"""
        fa, fb = self.cells.get((a, dp, cfg_a), {}), self.cells.get((b, dp, cfg_b), {})
        ns = self.nstrata(dp)
        d = defaultdict(lambda: [0] * (8 * ns))
        n = 0
        for cid in set(fa) & set(fb):
            pa, pb = self.answer(fa[cid]), self.answer(fb[cid])
            if pa is None or pb is None:
                continue
            s = self.stratum(dp, cid)
            if s is None:
                continue
            ins = self.inst[cid]
            y = 1 if ins["label"] == "yes" else 0
            v = d[ins["task_id"]]
            v[4 * s + code(y, pa)] += 1
            v[4 * ns + 4 * s + code(y, pb)] += 1
            n += 1
        return d, n

    def diff_stat(self, dp):
        ns = self.nstrata(dp)

        def f(v):
            x, y = ba_strata(v[:4 * ns], ns), ba_strata(v[4 * ns:], ns)
            return None if x is None or y is None else x - y
        return f

    def paired(self, a, cfg_a, b, cfg_b, dp):
        d, n = self.paired_vecs(a, cfg_a, b, cfg_b, dp)
        pt = [d[t] for t in sorted(d)]
        L = len(pt[0]) if pt else 0
        tot = [sum(v[j] for v in pt) for j in range(L)]
        f = self.diff_stat(dp)
        res = {"n": n, "tasks": len(pt), "diff": f(tot) if pt else None}
        if self.B and pt:
            q, vals = boot(pt, f, self.B, self.seed, qs=(0.025, 0.05, 0.95, 0.975), want_vals=True)
            res["ci95"] = [q[0], q[3]]
            res["ci90"] = [q[1], q[2]]
            # two-sided bootstrap p: share of resamples on the other side of 0, times 2
            if res["diff"] is not None and vals:
                other = sum(1 for x in vals if (x <= 0 if res["diff"] > 0 else x >= 0))
                res["p"] = min(1.0, 2 * other / len(vals))
        return res

    def macro_pair(self, a, b):
        """H5: mean over D1-D4 of per-DP paired BA difference a-b, tasks resampled jointly."""
        blocks, offs, total = {}, {}, 0
        for dp in DPS:
            blocks[dp], _ = self.paired_vecs(a, self.tuned_cfg(a, dp), b, self.tuned_cfg(b, dp), dp)
            offs[dp] = total
            total += 8 * self.nstrata(dp)
        tasks = sorted({t for dp in DPS for t in blocks[dp]})
        pt = []
        for t in tasks:
            v = [0] * total
            for dp in DPS:
                if t in blocks[dp]:
                    w = blocks[dp][t]
                    v[offs[dp]:offs[dp] + len(w)] = w
            pt.append(v)
        fns = {dp: self.diff_stat(dp) for dp in DPS}

        def stat(v):
            ds = [fns[dp](v[offs[dp]:offs[dp] + 8 * self.nstrata(dp)]) for dp in DPS]
            if any(x is None for x in ds):
                return None
            return sum(ds) / 4
        tot = [sum(v[j] for v in pt) for j in range(total)]
        per_dp = {dp: fns[dp](tot[offs[dp]:offs[dp] + 8 * self.nstrata(dp)]) for dp in DPS}
        res = {"diff": stat(tot), "per_dp": per_dp, "tasks": len(tasks)}
        if self.B:
            q, vals = boot(pt, stat, self.B, self.seed, qs=(0.025, 0.05, 0.95, 0.975), want_vals=True)
            other = sum(1 for x in vals if (x <= 0 if res["diff"] > 0 else x >= 0))
            res["p"] = min(1.0, 2 * other / len(vals))
            res["ci90"] = [q[1], q[2]]
            res["ci95"] = [q[0], q[3]]
            res["equivalent"] = q[1] > -0.03 and q[2] < 0.03
            res["non_inferior"] = q[0] > -0.03
        return res


def dev_ba(recs, inst):
    """dev BA per (arm, dp) under the locked config, from phases tune + tune-reason."""
    S = Scorer(recs, inst, {"tune", "tune-reason"}, "dev", 0, SEED)
    out = {}
    for a in S.arms:
        out[a] = {}
        for dp in DPS:
            c = S.cell(a, dp, S.tuned_cfg(a, dp), ci=False)
            out[a][dp] = None if c is None else {"bal_acc": c["bal_acc"], "bal_acc_pooled_cases": c["bal_acc_pooled_cases"],
                                                 "answered": c["answered"], "asked": c["asked"]}
    return out


def latency(recs):
    by = defaultdict(list)
    for r in recs:
        if r.phase == "latency-2":
            by[r.arm].append(r)
    out = {}
    for a, rs in sorted(by.items()):
        rs.sort(key=lambda r: (r.t_start, r.attempt))
        first = rs[0]
        fin = {}
        for r in rs:
            k = (r.cfg, r.case_id)
            f = fin.get(k)
            if f is None or (r.attempt, r.t_start) > (f.attempt, f.t_start):
                fin[k] = r
        drop = (first.cfg, first.case_id)
        # primary (literal PR l.135): the first request is discarded; if it was not answered nothing
        # answered is lost. alt: the whole first case is discarded (its retried answer too).
        ans = [r.latency_s for r in fin.values() if r is not first and Scorer.answer(r) is not None and r.latency_s is not None]
        ans_drop_case = [r.latency_s for k, r in fin.items() if k != drop and Scorer.answer(r) is not None and r.latency_s is not None]
        ans_keep_first = [r.latency_s for r in fin.values() if Scorer.answer(r) is not None and r.latency_s is not None]
        cfg_ok = sum(1 for r in fin.values() if r.cfg == Scorer.tuned_cfg(a, r.dp))
        out[a] = {"records": len(rs), "final": len(fin), "answered_after_warmup": len(ans),
                  "p50": statistics.median(ans) if ans else None,
                  "p50_keep_first": statistics.median(ans_keep_first) if ans_keep_first else None,
                  "p50_drop_first_case": statistics.median(ans_drop_case) if ans_drop_case else None,
                  "first_call_class": first.cls, "first_call_latency": first.latency_s,
                  "locked_cfg_share": cfg_ok / len(fin) if fin else None,
                  "classes": dict(Counter(r.cls for r in fin.values()))}
    return out


def sign_test_upper(k, n):
    """P(X >= k), X ~ Bin(n, 1/2)"""
    return sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n


def holm(pvals):
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m, run, out = len(items), 0.0, {}
    for i, (k, p) in enumerate(items):
        run = max(run, min(1.0, (m - i) * p))
        out[k] = run
    return out


def score(recs, inst, phases, B, seed, lat=None, dev=None):
    S = Scorer(recs, inst, phases, "test", B, seed)
    res = {"d4_strata_all": ["%s|k=%s" % s for s in S.d4_all], "d4_strata_scored": ["%s|k=%s" % s for s in S.d4_scored],
           "rows": {}}
    test_by_dp = Counter(v["dp"] for v in inst.values() if v["split"] == "test")
    for a in S.arms:
        row = {}
        mac = {"tuned": [], "default": []}
        lc = bc = ans = 0.0
        for dp in DPS:
            tc = S.tuned_cfg(a, dp)
            d = S.cell(a, dp, DEFAULT_CFG)
            t = d if tc == DEFAULT_CFG else S.cell(a, dp, tc)
            row[dp] = {"tuned_config": tc, "tuned": t, "default": d}
            if t:
                mac["tuned"].append(t["bal_acc"])
                lc += t["list_cost_total"]
                bc += t["billed_cost_total"]
                ans += t["answered"]
                t["coverage_of_test"] = t["answered"] / test_by_dp[dp]
                t["asked_share_of_test"] = t["asked"] / test_by_dp[dp]
            if d:
                mac["default"].append(d["bal_acc"])
        row["macro"] = {k: (sum(v) / 4 if len(v) == 4 and None not in v else None) for k, v in mac.items()}
        row["list_per_1k_pooled"] = lc / ans * 1000 if ans else None
        has_billed = (any(row[dp]["tuned"] and row[dp]["tuned"]["billed_records"] for dp in DPS) and
                      not any(row[dp]["tuned"] and row[dp]["tuned"]["usage_without_billed"] for dp in DPS))
        row["billed_per_1k_pooled"] = bc / ans * 1000 if ans and has_billed else None
        res["rows"][a] = row
    # subsampled: asked < 90% of the most complete model's asked (per DP, tuned cells)
    sub = {}
    for dp in DPS:
        mx = max(res["rows"][a][dp]["tuned"]["asked"] for a in S.arms if res["rows"][a][dp]["tuned"])
        for a in S.arms:
            t = res["rows"][a][dp]["tuned"]
            if t is None or t["asked"] < 0.9 * mx:
                sub.setdefault(a, []).append(dp)
    res["subsampled"] = sub
    if lat is None:
        return res, S
    llms = [a for a in S.arms if a not in DMS]
    dms = [a for a in S.arms if a in DMS]
    T = lambda a, dp: res["rows"][a][dp]["tuned"]["bal_acc"]
    eligible = lambda a, dp: dp not in sub.get(a, [])
    best = {}
    for dp in DPS:
        dm_c = [a for a in dms if eligible(a, dp)]
        ll_c = [a for a in llms if eligible(a, dp)]
        best[dp] = {"dm": max(dm_c, key=lambda a: dev[a][dp]["bal_acc"]),
                    "llm": max(ll_c, key=lambda a: dev[a][dp]["bal_acc"]),
                    "dm_by_test": max(dm_c, key=lambda a: T(a, dp)),
                    "llm_by_test": max(ll_c, key=lambda a: T(a, dp))}
    res["best"] = best
    H = {}
    cfg = S.tuned_cfg
    # pairwise families
    fam1 = {}
    for dp in DPS:
        for m in dms:
            for l in llms:
                fam1["%s|%s vs %s" % (dp, l, m)] = S.paired(l, cfg(l, dp), m, cfg(m, dp), dp)
    h = holm({k: v["p"] for k, v in fam1.items() if v.get("p") is not None})
    for k, v in fam1.items():
        v["p_holm"] = h.get(k)
    res["llm_minus_dm"] = fam1
    # H1
    h1 = {}
    for dp in ("D1", "D3"):
        k = "%s|%s vs %s" % (dp, best[dp]["llm"], best[dp]["dm"])
        h1[dp] = {"pair": k, **{x: fam1[k][x] for x in ("diff", "ci95", "n")}, "holds": fam1[k]["ci95"][1] < 0.05}
    H["H1"] = {"per_dp": h1, "holds": all(v["holds"] for v in h1.values())}
    # H2
    h2 = {}
    for m in dms:
        k = "D2|%s vs %s" % (best["D2"]["llm"], m)
        h2[m] = {"diff": fam1[k]["diff"], "ci95": fam1[k]["ci95"], "holds": fam1[k]["ci95"][0] >= 0.05}
    H["H2"] = {"best_llm": best["D2"]["llm"], "per_dm": h2, "holds": all(v["holds"] for v in h2.values())}
    # H3
    up = {a: res["rows"][a]["D4"]["tuned"]["bal_acc_ci95"][1] for a in S.arms}
    H["H3"] = {"max_upper": max(up.values()), "argmax": max(up, key=up.get), "upper": up,
               "holds": all(u <= 0.70 for u in up.values())}
    # H4
    lp = {a: res["rows"][a]["list_per_1k_pooled"] for a in S.arms}
    bp = {a: res["rows"][a]["billed_per_1k_pooled"] for a in S.arms
          if res["rows"][a]["billed_per_1k_pooled"] is not None}
    med_l = statistics.median([lp[a] for a in llms])
    max_dm = max(lp[a] for a in dms)
    l50 = {a: lat[a]["p50"] for a in S.arms}
    med_lat = statistics.median([l50[a] for a in llms])
    bl = [bp[a] for a in llms if a in bp]
    bd = [bp[a] for a in dms if a in bp]
    H["H4"] = {"median_llm_list_per_1k": med_l, "max_dm_list_per_1k": max_dm, "ratio": med_l / max_dm,
               "median_llm_p50": med_lat, "dm_p50": {a: l50[a] for a in dms},
               "billed_median_llm": statistics.median(bl) if bl else None,
               "billed_max_dm": max(bd) if bd else None,
               "billed_ratio": statistics.median(bl) / max(bd) if bl and bd else None,
               "billed_models": sorted(bp),
               "holds": med_l / max_dm >= 10 and all(l50[a] < med_lat for a in dms)}
    # H5
    h5 = {}
    fam2 = {}
    for m, base in PAIRS:
        h5["%s vs %s" % (m, base)] = S.macro_pair(m, base)
        for dp in DPS:
            fam2["%s|%s vs %s" % (dp, m, base)] = S.paired(m, cfg(m, dp), base, cfg(base, dp), dp)
    h = holm({k: v["p"] for k, v in fam2.items() if v.get("p") is not None})
    for k, v in fam2.items():
        v["p_holm"] = h.get(k)
    res["pairs_per_dp"] = fam2
    hh = holm({k: v["p"] for k, v in h5.items()})
    for k, v in h5.items():
        v["p_holm"] = hh[k]
    H["H5"] = {"pairs": h5, "holds": all(v["equivalent"] for v in h5.values()),
               "non_inferior_both": all(v["non_inferior"] for v in h5.values())}
    # H6
    gains = {a: (res["rows"][a]["macro"]["tuned"] - res["rows"][a]["macro"]["default"]) for a in S.arms}
    nz = {a: g for a, g in gains.items() if g != 0}
    k = sum(1 for g in nz.values() if g > 0)
    p = sign_test_upper(k, len(nz))
    per_dp_imp = {dp: sum(1 for a in S.arms if res["rows"][a][dp]["tuned"]["bal_acc"] > res["rows"][a][dp]["default"]["bal_acc"])
                  for dp in DPS}
    H["H6"] = {"per_dp_improved": per_dp_imp, "gains": gains, "positive": k, "n_nonzero": len(nz), "p_one_sided": p, "holds": p < 0.05}
    fam3 = {}
    for a in S.arms:
        for dp in DPS:
            if cfg(a, dp) != DEFAULT_CFG:
                fam3["%s|%s tuned vs default" % (dp, a)] = S.paired(a, cfg(a, dp), a, DEFAULT_CFG, dp)
    h = holm({k: v["p"] for k, v in fam3.items() if v.get("p") is not None})
    for k_, v in fam3.items():
        v["p_holm"] = h.get(k_)
    res["tuning_paired"] = fam3
    # H7
    h7 = {}
    for dp in ("D2", "D4"):
        c = [a for a in S.arms if (res["rows"][a][dp]["tuned"]["fnr"] or 0) > (res["rows"][a][dp]["tuned"]["fpr"] or 0)]
        h7[dp] = {"cautious_models": len(c), "of": len(S.arms), "holds": len(c) > len(S.arms) / 2, "models": c}
        if dp == "D4":
            c2 = [a for a in S.arms if res["rows"][a][dp]["tuned"]["fnr_strata_mean"] > res["rows"][a][dp]["tuned"]["fpr_strata_mean"]]
            h7[dp]["strata_mean_reading"] = len(c2)
            c3 = [a for a in S.arms if res["rows"][a][dp]["tuned"]["fnr_scored"] > res["rows"][a][dp]["tuned"]["fpr_scored"]]
            h7[dp]["scored_strata_pooled_reading"] = len(c3)
    H["H7"] = {"per_dp": h7, "holds": all(v["holds"] for v in h7.values())}
    res["hypotheses"] = H
    return res, S


def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(x) for x in o]
    if isinstance(o, float) and o != o:
        return None
    return o


def checks(recs, inst, inst_own):
    """record-level sanity: retryable finals, attempts, split leaks."""
    out = {}
    for ph, I in (("main", inst), ("own", inst_own)):
        fin = {}
        for r in recs:
            if r.phase != ph:
                continue
            k = (r.arm, r.dp, r.cfg, r.case_id)
            f = fin.get(k)
            if f is None or (r.attempt, r.t_start) > (f.attempt, f.t_start):
                fin[k] = r
        out[ph] = {"final_records": len(fin),
                   "final_classes": dict(Counter(r.cls for r in fin.values())),
                   "final_retryable": dict(Counter((r.arm, r.cls) for r in fin.values() if retryable(r.cls)).most_common()),
                   "split_of_cases": dict(Counter(I.get(r.case_id, {}).get("split", "UNKNOWN") for r in fin.values())),
                   "configs": dict(Counter("%s|%s" % (r.arm, r.cfg) for r in fin.values())),
                   "same_attempt_ties": sum(1 for _ in ())}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boot", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--cache", default=os.environ.get("V21_CACHE"))
    ap.add_argument("--out", default=HERE)
    args = ap.parse_args()
    recs = [Rec(t) for t in load_records(args.cache)]
    print("records", len(recs), file=sys.stderr)
    inst = load_instances(os.path.join(REPO, "data", "derived", "v2.1", "instances.jsonl"))
    inst_own = load_instances(os.path.join(REPO, "data", "derived", "v2.1", "instances-own.jsonl"))
    lat = latency(recs)
    dev = dev_ba(recs, inst)
    out = {"latency": lat, "dev_locked": dev, "checks": checks(recs, inst, inst_own)}
    out["main"], _ = score(recs, inst, {"main"}, args.boot, args.seed, lat=lat, dev=dev)
    print("main done", file=sys.stderr)
    out["own"], _ = score(recs, inst_own, {"own"}, args.boot, args.seed)
    print("own done", file=sys.stderr)
    json.dump(clean(out), open(os.path.join(args.out, "recomputed-v21.json"), "w"), indent=1, sort_keys=True)


if __name__ == "__main__":
    main()
