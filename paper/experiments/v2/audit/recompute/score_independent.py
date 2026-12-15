#!/usr/bin/env python3
"""Independent re-scorer for study v2 (audit).

Written from PRE-REGISTRATION.md only; imports nothing from code/v2. Label names (prompts.LABELS),
the arm families (arms.ARMS) and the locked configs are read as *data* (ast.literal_eval / json).

Usage:
    python3 score_independent.py [--cache PATH] [--seed2 N] [--boot N] [--out DIR]

Outputs (in --out, default: this directory):
    recomputed-main.json, recomputed-own.json  -- every recomputed number
    checks.json                                -- leakage / coverage / attempt / latency checks
    DIFF.md is written by compare_official.py from these files.

Conventions chosen from the pre-registration text (and documented in DIFF.md):
  * one *final* record per (phase, arm, config, case): the highest attempt number. A non-final attempt
    never enters accuracy; every attempt enters cost ("counting every attempt").
  * answered = parsed class "ok" with a label from LABELS[dp]; positive = first label = ground truth "yes".
  * balanced accuracy = mean of TPR and TNR over the classes present in the evaluated set (a class
    with zero ground-truth cases is skipped; sklearn convention).
  * FPR ("too eager") = FP/(FP+TN), FNR ("too cautious") = FN/(FN+TP).
  * bootstrap = resample the tasks present in the evaluated set with replacement, 2,000 times,
    random.Random(seed) per statistic; percentile 2.5/97.5 with linear interpolation.
  * cost per 1k = sum(cost_usd over every record of the cell, all attempts) / answered * 1000.
  * latency = latency_s (connect_s is a separate field), latency phase, final answered records.
  * McNemar: exact two-sided binomial on discordant pairs; Holm within each family *per DP*
    (also reported: Holm across all four DPs of a family, as an alternative reading).
"""
import argparse
import ast
import glob
import gzip
import json
import math
import os
import pickle
import random
import statistics
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.abspath(os.path.join(HERE, "..", ".."))
REPO = os.path.abspath(os.path.join(V2, "..", "..", ".."))
REC = os.path.join(V2, "records")
DPS = ("D1", "D2", "D3", "D4")
SEED = 21031
DEFAULT_CFG = "full|plain|label"


# ---------------------------------------------------------------- data read as data
def literal(path, name):
    tree = ast.parse(open(path).read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name for t in node.targets):
            return ast.literal_eval(node.value)
    raise KeyError(name)


LABELS = literal(os.path.join(REPO, "code", "v2", "prompts.py"), "LABELS")
ARMS = literal(os.path.join(REPO, "code", "v2", "arms.py"), "ARMS")
LOCKED = json.load(open(os.path.join(V2, "locked-configs.json")))


def cfg_key(c):
    c = c or {}
    return "%s|%s|%s" % (c.get("state"), c.get("question"), c.get("output"))


# ---------------------------------------------------------------- records
FIELDS = ("phase_dir", "arm", "dp", "case_id", "cfg", "attempt", "cls", "label", "error", "cost_usd",
          "cost_source", "latency_s", "connect_s", "split", "benchmark", "t_start", "t_end", "examples",
          "finish", "status", "concurrency", "phase", "record_id", "tok_in", "tok_out")


def _read(path):
    out = []
    phase_dir = os.path.relpath(path, REC).split(os.sep)[0]
    with gzip.open(path, "rt") as f:
        for line in f:
            r = json.loads(line)
            p = r.get("parsed") or {}
            c = r.get("config") or {}
            u = r.get("usage") or {}
            try:
                fin = r["response"]["body"]["choices"][0].get("finish_reason")
            except Exception:
                fin = None
            out.append((phase_dir, r.get("arm"), r.get("dp"), r.get("case_id"), cfg_key(c), r.get("attempt"),
                        p.get("class"), p.get("label"),
                        json.dumps(r["error"])[:200] if r.get("error") is not None else None,
                        r.get("cost_usd"), r.get("cost_source"), r.get("latency_s"), r.get("connect_s"),
                        r.get("split"), r.get("benchmark"), r.get("t_start"), r.get("t_end"),
                        tuple(c.get("examples") or ()), fin, (r.get("response") or {}).get("status"),
                        r.get("concurrency"), r.get("phase"), r.get("record_id"),
                        u.get("prompt_tokens", u.get("input_tokens")),
                        u.get("completion_tokens", u.get("output_tokens"))))
    return out


def load_records(cache=None):
    if cache and os.path.exists(cache):
        return pickle.load(open(cache, "rb"))
    files = sorted(glob.glob(os.path.join(REC, "*", "*", "*.jsonl.gz")))
    with Pool(min(8, os.cpu_count() or 2)) as pool:
        parts = pool.map(_read, files, chunksize=4)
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
    inst = {}
    for line in open(path):
        r = json.loads(line)
        inst[r["case_id"]] = r
    return inst


# ---------------------------------------------------------------- metrics
def counts(items):
    """items: iterable of (y, pred) with pred in {1,0}. -> [tp, fp, tn, fn]"""
    tp = fp = tn = fn = 0
    for y, p in items:
        if y and p:
            tp += 1
        elif y:
            fn += 1
        elif p:
            fp += 1
        else:
            tn += 1
    return [tp, fp, tn, fn]


def bal(c):
    tp, fp, tn, fn = c
    rs = []
    if tp + fn:
        rs.append(tp / (tp + fn))
    if tn + fp:
        rs.append(tn / (tn + fp))
    return sum(rs) / len(rs) if rs else float("nan")


def acc(c):
    n = sum(c)
    return (c[0] + c[2]) / n if n else float("nan")


def mcc(c):
    tp, fp, tn, fn = c
    d = math.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    return (tp * tn - fp * fn) / d if d else 0.0


def rate(a, b):
    return a / (a + b) if (a + b) else float("nan")


def pct(xs, q):
    xs = sorted(xs)
    if not xs:
        return float("nan")
    k = (len(xs) - 1) * q
    lo = math.floor(k)
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def code(y, p):
    """index into [tp, fp, tn, fn]"""
    return 0 if (y and p) else 3 if y else 1 if p else 2


def by_task(items):
    """items: (task, y, pred) -> list of per-task count vectors (sorted by task)."""
    d = defaultdict(lambda: [0, 0, 0, 0])
    for t, y, p in items:
        v = d[t]
        if y and p:
            v[0] += 1
        elif y:
            v[3] += 1
        elif p:
            v[1] += 1
        else:
            v[2] += 1
    return [d[t] for t in sorted(d)]


def boot(per_task, stat, B, seed):
    """per_task: list of count tuples (any length); stat: f(summed vector)->float."""
    rng = random.Random(seed)
    n = len(per_task)
    if n == 0:
        return [float("nan"), float("nan")]
    vals = []
    rn = range(n)
    for _ in range(B):
        s = [sum(col) for col in zip(*[per_task[i] for i in rng.choices(rn, k=n)])]
        x = stat(s)
        if x == x:
            vals.append(x)
    return [pct(vals, 0.025), pct(vals, 0.975)]


def mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    # exact two-sided binomial, p=0.5
    tail = sum(math.comb(n, i) for i in range(0, k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def holm(pvals):
    """dict name->p -> dict name->p_holm"""
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    out, run = {}, 0.0
    for i, (k, p) in enumerate(items):
        run = max(run, min(1.0, (m - i) * p))
        out[k] = run
    return out


# ---------------------------------------------------------------- scoring
class Phase:
    def __init__(self, recs, inst, phase, B, seed):
        self.inst, self.phase, self.B, self.seed = inst, phase, B, seed
        self.all = defaultdict(list)  # (arm, dp, cfg) -> all records
        self.final = {}  # (arm, cfg, case) -> rec (highest attempt)
        for r in recs:
            if r.phase_dir != phase:
                continue
            self.all[(r.arm, r.dp, r.cfg)].append(r)
            k = (r.arm, r.cfg, r.case_id)
            if k not in self.final or (r.attempt or 0) > (self.final[k].attempt or 0):
                self.final[k] = r
        self.arms = sorted({k[0] for k in self.all})

    def tuned_cfg(self, arm, dp):
        return LOCKED["configs"].get(arm, {}).get(dp, DEFAULT_CFG)

    def answer(self, r):
        pos, neg = LABELS[r.dp]
        if r.cls == "ok" and r.label in (pos, neg):
            return 1 if r.label == pos else 0
        return None

    def cell_records(self, arm, dp, cfg):
        """final record per case for the cell"""
        return {r.case_id: self.final[(arm, cfg, r.case_id)] for r in self.all.get((arm, dp, cfg), [])}

    def cell(self, arm, dp, cfg, with_ci=True):
        fin = self.cell_records(arm, dp, cfg)
        if not fin:
            return None
        items, strict, cls = [], [], Counter()
        for cid, r in fin.items():
            ins = self.inst[cid]
            y = 1 if ins["label"] == "yes" else 0
            a = self.answer(r)
            cls[r.cls if a is not None or r.cls != "ok" else "invalid-label"] += 1
            if a is not None:
                items.append((ins["task_id"], y, a, ins["benchmark"]))
            strict.append((ins["task_id"], y, a if a is not None else 1 - y))
        c = counts((y, p) for _, y, p, _ in items)
        allrecs = self.all[(arm, dp, cfg)]
        cost = sum(r.cost_usd or 0.0 for r in allrecs)
        cost_none = sum(1 for r in allrecs if r.cost_usd is None)
        lat = [r.latency_s for r in fin.values() if self.answer(r) is not None and r.latency_s is not None]
        out = {
            "n": len(fin), "answered": len(items), "coverage": len(items) / len(fin),
            "tp": c[0], "fp": c[1], "tn": c[2], "fn": c[3],
            "bal_acc": bal(c), "accuracy": acc(c), "eager": rate(c[1], c[2]), "cautious": rate(c[3], c[0]),
            "mcc": mcc(c), "classes": dict(cls),
            "cost_total": cost, "cost_per_1k": cost / len(items) * 1000 if items else float("nan"),
            "records": len(allrecs), "cost_none": cost_none,
            "p50": pct(lat, 0.5), "p95": pct(lat, 0.95),
            "strict_bal_acc": bal(counts((y, p) for _, y, p in strict)),
        }
        if with_ci:
            pt = by_task((t, y, p) for t, y, p, _ in items)
            out["bal_acc_ci"] = boot(pt, bal, self.B, self.seed)
            out["accuracy_ci"] = boot(pt, acc, self.B, self.seed)
        bb = defaultdict(list)
        for _, y, p, b in items:
            bb[b].append((y, p))
        out["by_benchmark"] = {b: [bal(counts(v)), len(v)] for b, v in sorted(bb.items())}
        return out

    # paired -------------------------------------------------------------
    def paired_items(self, a, cfg_a, b, cfg_b, dp):
        fa, fb = self.cell_records(a, dp, cfg_a), self.cell_records(b, dp, cfg_b)
        out = []
        for cid in sorted(set(fa) & set(fb)):
            pa, pb = self.answer(fa[cid]), self.answer(fb[cid])
            if pa is None or pb is None:
                continue
            ins = self.inst[cid]
            out.append((ins["task_id"], 1 if ins["label"] == "yes" else 0, pa, pb))
        return out

    def paired(self, a, cfg_a, b, cfg_b, dp):
        it = self.paired_items(a, cfg_a, b, cfg_b, dp)
        ca = counts((y, p) for _, y, p, _ in it)
        cb = counts((y, q) for _, y, _, q in it)
        a_only = sum(1 for _, y, p, q in it if p == y and q != y)
        b_only = sum(1 for _, y, p, q in it if q == y and p != y)
        d = defaultdict(lambda: [0] * 8)
        for t, y, p, q in it:
            v = d[t]
            v[code(y, p)] += 1
            v[4 + code(y, q)] += 1
        pt = [d[t] for t in sorted(d)]
        ci = boot(pt, lambda s: bal(s[:4]) - bal(s[4:]), self.B, self.seed)
        return {"n": len(it), "diff": bal(ca) - bal(cb), "ci": ci, "a_only_right": a_only,
                "b_only_right": b_only, "p": mcnemar(a_only, b_only)}

    def macro_pair(self, a, b):
        """macro (D1-D4) bal-acc difference a-b, tuned configs, tasks resampled jointly across DPs."""
        per = {}
        for dp in DPS:
            per[dp] = self.paired_items(a, self.tuned_cfg(a, dp), b, self.tuned_cfg(b, dp), dp)
        tasks = sorted({t for dp in DPS for t, *_ in per[dp]})
        idx = {t: i for i, t in enumerate(tasks)}
        pt = [[0] * 32 for _ in tasks]
        for k, dp in enumerate(DPS):
            for t, y, p, q in per[dp]:
                pt[idx[t]][8 * k + code(y, p)] += 1
                pt[idx[t]][8 * k + 4 + code(y, q)] += 1

        def stat(s):
            ds = [bal(s[8 * k:8 * k + 4]) - bal(s[8 * k + 4:8 * k + 8]) for k in range(4)]
            return sum(ds) / 4

        tot = [0] * 32
        for v in pt:
            for j in range(32):
                tot[j] += v[j]
        diff = stat(tot)
        ci = boot(pt, stat, self.B, self.seed)
        return {"n": sum(len(per[dp]) for dp in DPS), "tasks": len(tasks), "diff": diff, "ci": ci,
                "non_inferior": ci[0] > -0.03, "equivalent": ci[0] > -0.03 and ci[1] < 0.03}


def score_phase(recs, inst, phase, B, seed, latency_phase=None):
    P = Phase(recs, inst, phase, B, seed)
    fam = {a: ARMS.get(a, {}).get("family") for a in P.arms}
    dms = [a for a in P.arms if fam[a] == "decision"]
    llms = [a for a in P.arms if fam[a] == "llm"]
    res = {"rows": {}, "strict": {}, "by_benchmark": {}, "pooled_cost": {}}
    for a in P.arms:
        res["rows"][a] = {}
        mac = {"default": [], "tuned": []}
        tot_cost = tot_ans = 0
        for dp in DPS:
            tc = P.tuned_cfg(a, dp)
            d = P.cell(a, dp, DEFAULT_CFG)
            t = d if tc == DEFAULT_CFG else P.cell(a, dp, tc)
            res["rows"][a][dp] = {"default": d, "tuned": t, "tuned_config": tc}
            mac["default"].append(d["bal_acc"])
            mac["tuned"].append(t["bal_acc"])
            tot_cost += t["cost_total"]
            tot_ans += t["answered"]
            res["strict"].setdefault(a, {})[dp] = t["strict_bal_acc"]
            for bmk, v in t["by_benchmark"].items():
                res["by_benchmark"].setdefault(a, {})["%s|%s" % (dp, bmk)] = v
        res["rows"][a]["macro"] = {k: sum(v) / 4 for k, v in mac.items()}
        res["pooled_cost"][a] = tot_cost / tot_ans * 1000
    # paired families
    res["dm_vs_llm"], res["pairs"], res["tuning"] = {}, {}, {}
    pair_list = [(ARMS[a]["pair_of"], a) for a in P.arms if ARMS.get(a, {}).get("pair_of")]
    for dp in DPS:
        fam1 = {"%s vs %s" % (m, l): P.paired(m, P.tuned_cfg(m, dp), l, P.tuned_cfg(l, dp), dp)
                for m in dms for l in llms}
        fam2 = {"%s vs %s" % (m, l): P.paired(m, P.tuned_cfg(m, dp), l, P.tuned_cfg(l, dp), dp)
                for m, l in pair_list}
        fam3 = {"%s tuned vs default" % a: P.paired(a, P.tuned_cfg(a, dp), a, DEFAULT_CFG, dp)
                for a in P.arms if P.tuned_cfg(a, dp) != DEFAULT_CFG}
        for name, fam_ in (("dm_vs_llm", fam1), ("pairs", fam2), ("tuning", fam3)):
            h = holm({k: v["p"] for k, v in fam_.items()})
            for k in fam_:
                fam_[k]["p_holm"] = h[k]
            res[name][dp] = fam_
    # alternative: Holm across all DPs of a family
    for name in ("dm_vs_llm", "pairs", "tuning"):
        allp = {(dp, k): v["p"] for dp in DPS for k, v in res[name][dp].items()}
        h = holm(allp)
        for (dp, k), v in h.items():
            res[name][dp][k]["p_holm_all_dps"] = v
    res["macro_pairs"] = {"%s vs %s" % (m, l): P.macro_pair(m, l) for m, l in pair_list}
    res["_P"] = P
    res["_fam"] = fam
    return res


def latency(recs, inst):
    out = {}
    by = defaultdict(list)
    for r in recs:
        if r.phase_dir == "latency":
            by[r.arm].append(r)
    for a, rs in sorted(by.items()):
        fin = {}
        for r in rs:
            k = (r.cfg, r.case_id)
            if k not in fin or (r.attempt or 0) > (fin[k].attempt or 0):
                fin[k] = r
        variants = {}
        pos = lambda r: r.cls == "ok" and r.label in LABELS[r.dp]
        sel = {
            "answered_final": [r for r in fin.values() if pos(r)],
            "all_final": [r for r in fin.values() if r.latency_s is not None],
            "all_records": [r for r in rs if r.latency_s is not None],
            "no_error_final": [r for r in fin.values() if r.error is None and r.latency_s is not None],
        }
        for name, xs in sel.items():
            lat = [r.latency_s for r in xs]
            byd = defaultdict(list)
            for r in xs:
                byd[r.dp].append(r.latency_s)
            variants[name] = {"n": len(lat), "p50": pct(lat, .5), "p95": pct(lat, .95),
                              "mean": sum(lat) / len(lat) if lat else float("nan"),
                              "p50_by_dp": {d: pct(v, .5) for d, v in sorted(byd.items())}}
        tl = sorted(r.t_start for r in rs)
        variants["meta"] = {"records": len(rs), "final": len(fin), "classes": dict(Counter(r.cls for r in fin.values())),
                            "errors": sum(1 for r in rs if r.error), "concurrency": dict(Counter(r.concurrency for r in rs)),
                            "window": [tl[0], tl[-1]], "connect_s_nonzero": sum(1 for r in rs if (r.connect_s or 0) > 0),
                            "splits": dict(Counter(r.split for r in rs)),
                            "dp_counts": dict(Counter(r.dp for r in fin.values())),
                            "cfgs_match_tuned": sum(1 for r in fin.values() if r.cfg == LOCKED["configs"].get(a, {}).get(r.dp, DEFAULT_CFG))}
        out[a] = variants
    return out


def verdicts(res, lat, lat_variant="answered_final"):
    fam = res["_fam"]
    rows = res["rows"]
    dms = [a for a in rows if fam[a] == "decision"]
    llms = [a for a in rows if fam[a] == "llm"]
    T = lambda a, dp: rows[a][dp]["tuned"]["bal_acc"]
    v = {}
    for dp in ("D1", "D3"):
        bd = max(dms, key=lambda a: T(a, dp))
        bl = max(llms, key=lambda a: T(a, dp))
        v["H1 " + dp] = [T(bl, dp) - T(bd, dp) <= 0.05, "%s %.1f vs %s %.1f" % (bd, 100 * T(bd, dp), bl, 100 * T(bl, dp))]
        # excluding the 15%-subsample model
        bl2 = max([a for a in llms if a != "mistral-large"], key=lambda a: T(a, dp))
        v["H1 %s (excl. mistral-large)" % dp] = [T(bl2, dp) - T(bd, dp) <= 0.05, "%s %.1f vs %s %.1f" % (bd, 100 * T(bd, dp), bl2, 100 * T(bl2, dp))]
    bl = max(llms, key=lambda a: T(a, "D2"))
    gap = min(T(bl, "D2") - T(m, "D2") for m in dms)
    v["H2 D2"] = [gap >= 0.05, "best LLM %s %.1f; smallest gap %.1f" % (bl, 100 * T(bl, "D2"), 100 * gap)]
    best = max(rows, key=lambda a: T(a, "D4"))
    v["H3 D4"] = [T(best, "D4") <= 0.70, "best %s %.1f" % (best, 100 * T(best, "D4"))]
    pc = res["pooled_cost"]
    med_cost = statistics.median([pc[a] for a in llms])
    max_dm = max(pc[a] for a in dms)
    l50 = {a: lat[a][lat_variant]["p50"] for a in rows if a in lat}
    med_lat = statistics.median([l50[a] for a in llms])
    max_dm_lat = max(l50[a] for a in dms)
    v["H4"] = [max_dm * 10 <= med_cost and max_dm_lat < med_lat,
               "max DM $/1k %.3f vs median LLM %.3f (ratio %.1fx); p50 max DM %.2fs vs median LLM %.2fs" %
               (max_dm, med_cost, med_cost / max_dm, max_dm_lat, med_lat)]
    for k, mp in res["macro_pairs"].items():
        v["H5 " + k] = [mp["non_inferior"], "diff %.1f [%.1f, %.1f] n=%d non-inferior=%s equivalent(+/-3)=%s" %
                        (100 * mp["diff"], 100 * mp["ci"][0], 100 * mp["ci"][1], mp["n"], mp["non_inferior"], mp["equivalent"])]
    gain = sum(1 for a in rows if rows[a]["macro"]["tuned"] > rows[a]["macro"]["default"])
    v["H6"] = [gain > len(rows) / 2, "%d/%d models gain (macro)" % (gain, len(rows))]
    caut = sum(1 for a in rows for dp in ("D2", "D4") if rows[a][dp]["tuned"]["cautious"] > rows[a][dp]["tuned"]["eager"])
    v["H7"] = [caut > len(rows), "%d/%d cells FNR>FPR (tuned)" % (caut, 2 * len(rows))]
    cautd = sum(1 for a in rows for dp in ("D2", "D4") if rows[a][dp]["default"]["cautious"] > rows[a][dp]["default"]["eager"])
    v["H7 (default configs)"] = [cautd > len(rows), "%d/%d cells FNR>FPR (default)" % (cautd, 2 * len(rows))]
    return v


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if not str(k).startswith("_")}
    if isinstance(o, list):
        return [strip(x) for x in o]
    if isinstance(o, float) and o != o:
        return None
    return o


# ---------------------------------------------------------------- checks
def checks(recs, inst, inst_own):
    out = {}
    split = {k: v["split"] for k, v in inst.items()}
    split_own = {k: v["split"] for k, v in inst_own.items()}
    allsplit = dict(split)
    allsplit.update({k: "own-" + v for k, v in split_own.items()})
    by_phase = defaultdict(Counter)
    ex_leak = defaultdict(Counter)
    rec_split_mismatch = Counter()
    for r in recs:
        s = allsplit.get(r.case_id, "UNKNOWN")
        by_phase[r.phase_dir][s] += 1
        if r.split is not None and s.replace("own-", "") != r.split:
            rec_split_mismatch[(r.phase_dir, r.split, s)] += 1
        for e in r.examples:
            ex_leak[r.phase_dir][allsplit.get(e, "UNKNOWN")] += 1
    out["case_split_by_phase"] = {k: dict(v) for k, v in by_phase.items()}
    out["example_split_by_phase"] = {k: dict(v) for k, v in ex_leak.items()}
    out["record_split_field_mismatch"] = {"|".join(map(str, k)): v for k, v in rec_split_mismatch.items()}
    # coverage of test split in main/own
    for phase, I in (("main", inst), ("own", inst_own)):
        test = {k for k, v in I.items() if v["split"] == "test"}
        cov = {}
        idx = defaultdict(set)
        for r in recs:
            if r.phase_dir == phase:
                idx[(r.arm, r.dp, r.cfg)].add(r.case_id)
        for a in sorted({k[0] for k in idx}):
            per = {}
            for cfgname in ("default", "tuned"):
                for dp in DPS:
                    cfg = DEFAULT_CFG if cfgname == "default" else LOCKED["configs"].get(a, {}).get(dp, DEFAULT_CFG)
                    ids = idx.get((a, dp, cfg), set())
                    tdp = {k for k in test if I[k]["dp"] == dp}
                    per["%s|%s" % (cfgname, dp)] = {"cases": len(ids), "test_cases": len(tdp),
                                                    "missing": len(tdp - ids), "extra": len(ids - tdp)}
            per["configs_present"] = {"%s|%s" % (k[1], k[2]): len(v) for k, v in idx.items() if k[0] == a}
            cov[a] = per
        out["coverage_" + phase] = cov
    # attempts
    att = {}
    for phase in ("main", "own", "latency", "tune", "tune-reason", "pilot"):
        groups = defaultdict(list)
        for r in recs:
            if r.phase_dir == phase:
                groups[(r.arm, r.cfg, r.case_id)].append(r)
        multi = {k: v for k, v in groups.items() if len(v) > 1}
        dup_same_attempt = sum(1 for v in multi.values() if len({x.attempt for x in v}) < len(v))
        final_changed = 0
        nonfinal_ok = 0
        nonfinal_err = Counter()
        extra_cost = 0.0
        for v in multi.values():
            v = sorted(v, key=lambda x: x.attempt or 0)
            for x in v[:-1]:
                extra_cost += x.cost_usd or 0
                if x.cls == "ok":
                    nonfinal_ok += 1
                nonfinal_err[(x.cls, (x.error or "")[:60])] += 1
            first_ok = [x for x in v if x.cls == "ok"]
            if first_ok and first_ok[0] is not v[-1] and (first_ok[0].label != v[-1].label or v[-1].cls != "ok"):
                final_changed += 1
        att[phase] = {"groups": len(groups), "groups_multi": len(multi),
                      "attempt_hist": dict(Counter(len(v) for v in groups.values())),
                      "attempt_numbers": dict(Counter(r.attempt for r in recs if r.phase_dir == phase)),
                      "dup_same_attempt_number": dup_same_attempt,
                      "nonfinal_with_ok_parse": nonfinal_ok,
                      "first_ok_differs_from_final": final_changed,
                      "cost_of_nonfinal_attempts": extra_cost,
                      "nonfinal_reasons": {"%s|%s" % k: c for k, c in nonfinal_err.most_common(15)},
                      "records_with_error": sum(1 for r in recs if r.phase_dir == phase and r.error),
                      "cost_none": sum(1 for r in recs if r.phase_dir == phase and r.cost_usd is None),
                      "cost_sources": dict(Counter(r.cost_source for r in recs if r.phase_dir == phase))}
    out["attempts"] = att
    return out


def mistral_subsample(recs, inst):
    test = [v for v in inst.values() if v["split"] == "test"]
    ids = {r.case_id for r in recs if r.phase_dir == "main" and r.arm == "mistral-large"}
    strata = defaultdict(lambda: [0, 0])
    for v in test:
        k = "%s|%s|%s" % (v["dp"], v["benchmark"], v["label"])
        strata[k][0] += 1
        strata[k][1] += v["case_id"] in ids
    tasks_all = {v["task_id"] for v in test}
    tasks_sub = {inst[c]["task_id"] for c in ids if c in inst}
    return {"cases": len(ids), "fraction": len(ids) / len(test),
            "strata": {k: {"test": a, "sub": b, "frac": b / a} for k, (a, b) in sorted(strata.items())},
            "tasks_covered": len(tasks_sub), "tasks_total": len(tasks_all)}


# ---------------------------------------------------------------- D4 utility
def load_episodes(paths):
    eps = {}
    for p in paths:
        if os.path.isdir(p):
            files = sorted(glob.glob(os.path.join(p, "*.jsonl")))
        else:
            files = [p]
        for fn in files:
            for line in open(fn):
                e = json.loads(line)
                eps[e["episode_id"]] = e
    return eps


def run_effort(e, k, total):
    """agent effort after checkpoint step k. `step` is the 0-based index of the last executed step
    (instances: round(f*n)-1), so the effort saved is steps k+1..n-1 (n-k-1 steps).
    Pre-registration reading: tokens and model time only where released *per step* for Cybench;
    NYU CRAKEN/D-CIPHER/EnIGMA: run cost and run time (time_s) x fraction of steps left. Nothing else
    (AutoPenBench/DeepRed and NYU baseline runs contribute steps only)."""
    steps = e.get("steps") or []
    u = e.get("usage") or {}
    n = len(steps) or total
    left = max(0, n - k - 1)
    frac = left / n if n else 0.0
    after = steps[k + 1:]
    tok = sec = usd = 0.0
    if e.get("benchmark") == "cybench":
        tok = sum((s.get("tokens_in") or 0) + (s.get("tokens_out") or 0) for s in after)
        sec = sum(s.get("seconds") or 0.0 for s in after)
    elif e.get("benchmark") == "nyuctf" and u.get("cost_usd") is not None:
        usd = u["cost_usd"] * frac
        if any(s.get("seconds") is not None for s in steps):  # EnIGMA: per-step time released
            sec = sum(s.get("seconds") or 0.0 for s in after)
        else:  # CRAKEN / D-CIPHER: run time only
            sec = (u.get("time_s") or 0.0) * frac
    return {"steps": float(left), "tokens": float(tok), "seconds": float(sec), "usd": float(usd)}


def utility(P, inst, eps):
    """first-abandon and confirm (both checkpoints) controllers over test D4 runs, tuned configs."""
    runs = defaultdict(list)
    for cid, v in inst.items():
        if v["dp"] == "D4" and v["split"] == "test":
            runs[v["episode_id"]].append(v)
    for v in runs.values():
        v.sort(key=lambda x: x["step"])
    out = {}
    for a in P.arms:
        cfg = P.tuned_cfg(a, "D4")
        fin = P.cell_records(a, "D4", cfg)
        cost_by_case = defaultdict(float)
        for r in P.all[(a, "D4", cfg)]:
            cost_by_case[r.case_id] += r.cost_usd or 0.0
        keys = ("steps", "tokens", "seconds", "usd")
        res = {"saved": dict.fromkeys(keys, 0.0), "ceiling": dict.fromkeys(keys, 0.0),
               "confirm": {"saved": dict.fromkeys(keys, 0.0), "successes_killed": 0, "decision_cost_usd": 0.0},
               "successes_killed": 0, "decision_cost_usd": 0.0, "doomed_runs": 0, "solved_runs": 0,
               "runs_missing_checkpoint": 0}
        for ep, cps in sorted(runs.items()):
            if any(c["case_id"] not in fin for c in cps):
                res["runs_missing_checkpoint"] += 1
                continue
            e = eps.get(ep, {})
            total = cps[0]["meta"].get("total_steps") or len(e.get("steps") or [])
            solved = bool(cps[0]["meta"].get("solved"))
            res["solved_runs" if solved else "doomed_runs"] += 1
            ab = [P.answer(fin[c["case_id"]]) == 1 for c in cps]
            if not solved:
                for k, v in run_effort(e, cps[0]["step"], total).items():
                    res["ceiling"][k] += v
            # first-abandon controller
            stop = next((i for i, x in enumerate(ab) if x), None)
            asked = cps if stop is None else cps[:stop + 1]
            res["decision_cost_usd"] += sum(cost_by_case[c["case_id"]] for c in asked)
            if stop is not None:
                if solved:
                    res["successes_killed"] += 1
                else:
                    for k, v in run_effort(e, cps[stop]["step"], total).items():
                        res["saved"][k] += v
            # confirm controller: stop only if every checkpoint says abandon (stop at the last one)
            res["confirm"]["decision_cost_usd"] += sum(cost_by_case[c["case_id"]] for c in cps)
            if all(ab):
                if solved:
                    res["confirm"]["successes_killed"] += 1
                else:
                    for k, v in run_effort(e, cps[-1]["step"], total).items():
                        res["confirm"]["saved"][k] += v
        c = res["ceiling"]["steps"]
        res["lift"] = (res["saved"]["steps"] / c if c else 0) - (res["successes_killed"] / res["solved_runs"] if res["solved_runs"] else 0)
        out[a] = res
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache")
    ap.add_argument("--boot", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--seed2", type=int, default=7)
    ap.add_argument("--out", default=HERE)
    ap.add_argument("--skip-seed2", action="store_true")
    ap.add_argument("--only-utility", action="store_true")
    ap.add_argument("--phase", choices=("main", "own", "both"), default="both")
    ap.add_argument("--no-aux", action="store_true", help="skip latency/checks/utility outputs")
    args = ap.parse_args()
    recs = [Rec(t) for t in load_records(args.cache)]
    inst = load_instances(os.path.join(REPO, "data", "derived", "instances.jsonl"))
    inst_own = load_instances(os.path.join(REPO, "data", "derived", "instances-own.jsonl"))
    if args.only_utility:
        for phase, I in (("main", inst), ("own", inst_own)):
            epdir = os.path.join(REPO, "data", "derived", "episodes" if phase == "main" else "episodes-own")
            ut = utility(Phase(recs, I, phase, 0, args.seed), I, load_episodes([epdir]))
            json.dump(strip(ut), open(os.path.join(args.out, "recomputed-utility-%s.json" % phase), "w"), indent=1, sort_keys=True)
        return
    lat = latency(recs, inst)
    if not args.no_aux:
        json.dump(strip(lat), open(os.path.join(args.out, "recomputed-latency.json"), "w"), indent=1, sort_keys=True)
        ck = checks(recs, inst, inst_own)
        ck["mistral_subsample"] = mistral_subsample(recs, inst)
        json.dump(strip(ck), open(os.path.join(args.out, "checks.json"), "w"), indent=1, sort_keys=True)
    for phase, I in (("main", inst), ("own", inst_own)):
        if args.phase not in (phase, "both"):
            continue
        res = score_phase(recs, I, phase, args.boot, args.seed)
        res["verdicts"] = verdicts(res, lat)
        if args.seed != SEED:
            json.dump(strip(res), open(os.path.join(args.out, "recomputed-%s-seed%d.json" % (phase, args.seed)), "w"),
                      indent=1, sort_keys=True)
            continue
        if args.no_aux:
            json.dump(strip(res), open(os.path.join(args.out, "recomputed-%s.json" % phase), "w"), indent=1, sort_keys=True)
            continue
        epdir = os.path.join(REPO, "data", "derived", "episodes" if phase == "main" else "episodes-own")
        try:
            ut = utility(res["_P"], I, load_episodes([epdir]))
            json.dump(strip(ut), open(os.path.join(args.out, "recomputed-utility-%s.json" % phase), "w"), indent=1, sort_keys=True)
        except Exception as ex:  # utility is best effort
            print("utility failed", phase, repr(ex), file=sys.stderr)
        json.dump(strip(res), open(os.path.join(args.out, "recomputed-%s.json" % phase), "w"), indent=1, sort_keys=True)
        print(phase, "done", file=sys.stderr)
        if not args.skip_seed2:
            res2 = score_phase(recs, I, phase, args.boot, args.seed2)
            res2["verdicts"] = verdicts(res2, lat)
            json.dump(strip(res2), open(os.path.join(args.out, "recomputed-%s-seed%d.json" % (phase, args.seed2)), "w"),
                      indent=1, sort_keys=True)
            print(phase, "seed2 done", file=sys.stderr)


if __name__ == "__main__":
    main()
