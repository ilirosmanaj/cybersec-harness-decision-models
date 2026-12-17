"""Exploratory, post hoc: the v2 data scored under the v2.1 decision rules (and v2.1 data under v2's).

Written 2026-12-17 for the IEEE Access revision, in answer to a reviewer ("Can the stored v2 data be
scored under the v2.1 decision rules, so readers can separate the data corrections from the rule
changes?"). Not registered; no verdict uses it. The registered results stay as frozen: v2 at tag
v2-final (paper/experiments/v2/RESULTS.md, results.json), v2.1 at tag v2.1-freeze
(paper/experiments/v2.1/RESULTS.md, results.json).

Four cells, one per (data, rules):
- v2 data / v2 rules: recomputed here with v2's definitions (pooled BA, test-best models, point
  estimates) and checked against v2 results.json (reproduction check).
- v2 data / v2.1 rules: the v2.1 rules (PRE-REGISTRATION.md of v2.1, code results21.analyse) applied to
  the v2 instances (data/derived/instances.jsonl, sha256 587845ef...), the v2 records
  (paper/experiments/v2/records: main, tune, tune-reason, latency), v2's locked configurations and v2's
  dated price snapshot. The statistics are v2.1's own functions, imported from results21: ba, boot,
  interval, paired, paired_rows, rows_of, _macro_diff, scored_strata, stratum_of, best, sign_test_p,
  locked_key; and score._bal / score._q, prices.list_cost.
- v2.1 data / v2 rules: v2's rules applied to the v2.1 records (phase main, latency phase latency-2).
- v2.1 data / v2.1 rules: recomputed here by the same functions and checked against v2.1 results.json.

Where a v2.1 rule cannot be applied to v2 data as written, the closest version is used and listed in
DEVIATIONS below and in the outputs.

    cd code && python3.13 -m v2.revision21_v2rules

Writes paper/experiments/v2.1/revision/V2-UNDER-V21-RULES.md and V2-UNDER-V21-RULES.json. Reads only;
no network, no model calls. Deterministic (fixed seed 21031 inside results21.boot).
"""

import argparse
import json
import re
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

from v2 import arms as A
from v2 import compare as K
from v2 import instances as I
from v2 import prices as PR
from v2 import prompts as P
from v2 import records as R
from v2 import results21 as R21
from v2 import schema
from v2 import score as S

DPS = I.DPS
DEFAULT = R21.DEFAULT
V2_INST = schema.ROOT / "data" / "derived" / "instances.jsonl"
V2_INST_SHA = "587845ef4c3ed0e3e2e69a58d318e0567f9b0ed215e0e1950a30c20e9bf15b37"  # v2 PRE-REGISTRATION.md
V21_INST = schema.DERIVED / "instances.jsonl"
V21_INST_SHA = "c263fb5a5d4653ba230fbe4227c88fb2d35bde82322fede6ef421664a17be497"  # v2.1 PRE-REGISTRATION.md
V2_REC, V21_REC = schema.V2 / "records", schema.STUDY / "records"
OUT_DIR = schema.STUDY / "revision"
D4_FRACTIONS = (0.4, 0.7)  # v2 instances.py at tag v2-final: D4 asked at ~40% and ~70% of the run
HEADER = ("Exploratory, post hoc, written 2026-12-17 for the IEEE Access revision; not registered; "
          "no verdict uses it.")

DEVIATIONS = [
    ("D4 strata", "v2.1 scores D4 as the mean over (benchmark, checkpoint k = 5/10/20) strata. v2 asked D4 "
     "at ~40% and ~70% of each run's final length (v2 instances.py at v2-final), so the v2 strata are "
     "(benchmark, 40%/70% checkpoint), recovered from each case's step and total_steps with v2's own "
     "formula. As in v2.1, a stratum is scored when its test cases hold both outcomes. These are not "
     "the outcome-blind strata of v2.1: the v2 checkpoints depend on the final run length (the leak "
     "that v2.1 correction 9 removed). H3 and H5 are also shown with v2's pooled D4 BA."),
    ("DeepRed D4 strata", "v2 D4 test has 14 DeepRed cases (12 'abandon', 2 'on-track'). v2.1 found that "
     "no DeepRed run is solved (corrections 1-2: parser bug, solved only on the log's own Success line) "
     "and dropped DeepRed from D4, so the v2 'on-track' DeepRed labels are suspect. Both v2 DeepRed strata "
     "hold both outcomes, so under the v2.1 stratum rule each enters the D4 mean with one negative case "
     "(1/8 of the mean each). Kept as it is: correcting it would be a data correction, not a rule."),
    ("Dev-best selection", "v2.1 chooses 'best' by dev BA of the locked configuration. v2 has dev scores "
     "for exactly that (phases tune and tune-reason, the cards that chose v2's locked configurations), "
     "so the rule applies, with two differences in the dev data: v2 drew new dev cards in each tuning "
     "phase (label configurations in tune, reason configurations in tune-reason), where v2.1 used one "
     "fixed set; and v2 dev BAs sit near the ceiling on D1/D3 (many ties). Ties are broken as "
     "results21.best does (the alphabetically later name; no tie rule was registered), and H1 is also "
     "shown for every tied candidate."),
    ("Subsampled model", "Mistral Large ran on v2's deterministic 15% test subsample (not the v2.1 "
     "stratified one). Under the v2.1 rule (asked < 90% of the most complete model) it is 'subsampled': "
     "never 'best', but counted in H3, H4, H6, H7."),
    ("List price", "v2.1 H4 uses tokens x the list-price snapshot captured at its freeze. For v2 data the "
     "snapshot captured at v2's freeze is used (prices-2026-12-06.json), with the OpenAI Decisions entry "
     "taken from that file's openai_decisions_list_price (the same $0.10/1M input, output free, as v2.1). "
     "The two snapshots differ only for qwen3.5-9b and qwen3.5-397b; H4 is also shown at the v2.1 "
     "snapshot."),
    ("Latency", "v2.1 H4 takes p50 from one interleaved, same-window latency run, discarding each model's "
     "first call. v2's latency run (200 cards per model, concurrency 1) was not interleaved and not in "
     "one window (audit S-4). The v2.1 computation (first call discarded) is applied to it as it is; "
     "the v2 computation (no discard) is shown alongside."),
    ("Final record", "v2 took the last record in file order, v2.1 the highest attempt. On every v2 phase "
     "used here the two pick the same record (checked at run time), so this rule change has no effect."),
    ("H5 interval", "v2.1 H5 is the mean over D1-D4 of the per-decision-point BA difference, 90% interval "
     "inside +/-3, both pairs required. Applied as written; v2's macro (pooled D4, 95% interval, "
     "non-inferiority per pair) is the v2 column."),
]


# ---- data ----------------------------------------------------------------------------------------


def v2_checkpoint(c):
    """The v2 D4 checkpoint of a case: '40%' or '70%' of the run's final length (v2-final formula)."""
    n = c["meta"]["total_steps"]
    p40, p70 = (min(n - 2, max(0, round(f * n) - 1)) for f in D4_FRACTIONS)
    if c["step"] == p40:
        return "40%"
    if c["step"] == p70:
        return "70%"
    raise ValueError(f"D4 case {c['case_id']}: step {c['step']} is no v2 checkpoint of a {n}-step run")


def read_instances(path, sha, v2):
    if schema.sha256_file(path) != sha:
        raise ValueError(f"{path}: sha256 differs from the registered {sha[:16]}")
    rows = I.read(path)
    if v2:  # in memory only: give v2 D4 cases the checkpoint key that the v2.1 stratum functions read
        rows = [dict(r, meta=dict(r["meta"], checkpoint=v2_checkpoint(r))) if r["dp"] == "D4" else r for r in rows]
    return rows


def v2_prices():
    p = json.loads((schema.V2 / "prices-2026-12-06.json").read_text())
    m = dict(p["models"])
    m["decisions:gpt-6-luna"] = p["openai_decisions_list_price"]
    return m


def v21_prices():
    return json.loads((schema.STUDY / "prices-v2.1.json").read_text())["models"]


def load_test(root, phases, by_case, prices):
    """Test records -> finals (highest attempt, as results21.load_phase), per-(arm, config, case) list
    cost (prices.list_cost, every attempt), recorded cost_usd (v2's cost basis, every attempt), unpriced
    calls, asked. Also counts the (arm, config, case) whose last-in-file record (v2's rule) differs."""
    finals, last = defaultdict(dict), {}
    listc, recc, unpriced, asked = defaultdict(float), defaultdict(list), defaultdict(int), defaultdict(set)
    for ph in phases:
        for rec in R.iter_records(ph, root=root):
            cid = rec["case_id"]
            if cid not in by_case:
                continue
            ck = R.config_key(rec["config"])
            old = finals[(rec["arm"], ck)].get(cid)
            if old is None or R.order(rec) >= R.order(old):
                finals[(rec["arm"], ck)][cid] = rec
            last[(rec["arm"], ck, cid)] = rec["record_id"]
            k = (rec["arm"], ck, cid)
            lc = PR.list_cost(rec, prices) if rec.get("usage") else None
            if lc is None and (rec.get("usage") or rec["parsed"]["class"] == "ok"):
                unpriced[k] += 1
            listc[k] += lc or 0.0
            recc[k].append(rec.get("cost_usd") or 0.0)  # summed in v2's order in table2
            asked[rec["arm"]].add(cid)
    differ = sum(1 for (a, ck, cid), rid in last.items() if finals[(a, ck)][cid]["record_id"] != rid)
    return {"finals": finals, "list": listc, "recorded": recc, "unpriced": unpriced, "asked": asked,
            "final_rule_differences": differ}


def dev_scores(root, phases, inst, locked):
    """results21.dev_scores on any record root: dev BA of each model's locked configuration, BA as
    score.metrics computes it (score._bal over (stratum, truth, pred)); a later phase overwrites."""
    by_case = {r["case_id"]: r for r in inst}
    out, pooled = defaultdict(dict), defaultdict(dict)
    for ph in phases:
        fin, asked = defaultdict(dict), defaultdict(lambda: defaultdict(set))
        for rec in R.iter_records(ph, root=root):
            ck = R.config_key(rec["config"])
            old = fin[(rec["arm"], ck)].get(rec["case_id"])
            if old is None or R.order(rec) >= R.order(old):
                fin[(rec["arm"], ck)][rec["case_id"]] = rec
            asked[(rec["arm"], ck)][rec["dp"]].add(rec["case_id"])
        for (arm, ck), f in sorted(fin.items()):
            for dp in DPS:
                if ck != R21.locked_key(locked, arm, dp):
                    continue
                rows = []
                for cid in sorted(asked[(arm, ck)][dp]):
                    c, rec = by_case.get(cid), f.get(cid)
                    if c and rec and rec["parsed"]["class"] == "ok":
                        rows.append((S.stratum(c), c["label"] == "yes", rec["parsed"]["label"] == P.LABELS[dp][0]))
                b = S._bal(rows)
                if b is not None:
                    out[arm][dp] = b
                    pooled[arm][dp] = S._bal([(t, pr) for _, t, pr in rows])  # v2's measure (TUNING.md)
    return dict(out), dict(pooled)


def latency_v21(root, phase):
    """results21.latency on any record root: sort by start, drop each model's first call, p50 of the rest."""
    recs = defaultdict(list)
    for rec in R.iter_records(phase, root=root):
        recs[rec["arm"]].append(rec)
    out = {}
    for arm, rs in recs.items():
        rs.sort(key=lambda r: r["t_start"])
        lat = [r["latency_s"] for r in rs[1:] if r["parsed"]["class"] == "ok"]
        if lat:
            out[arm] = {"n": len(lat), "p50": S._q(lat, 0.5)}
    return out


def latency_v2(root, phase):
    """results.latency_table (v2): p50 over every answered call, none discarded."""
    lat = defaultdict(list)
    for rec in R.iter_records(phase, root=root):
        if rec["parsed"]["class"] == "ok":
            lat[rec["arm"]].append(rec["latency_s"])
    return {a: {"n": len(v), "p50": S._q(v, 0.5)} for a, v in lat.items() if v}


def bundle(name, inst, root, phase, dev_phases, latency_phase, locked, prices, alt_prices=None):
    test = [r for r in inst if r["split"] == "test"]
    by_case = {r["case_id"]: r for r in test}
    data = load_test(root, phase.split(","), by_case, prices)
    B = {"name": name, "test": test, "by_case": by_case, "scored": R21.scored_strata(test), "locked": locked,
         **dict(zip(("dev", "dev_pooled"), dev_scores(root, dev_phases, inst, locked))), "lat21": latency_v21(root, latency_phase),
         "lat2": latency_v2(root, latency_phase), **data}
    if alt_prices is not None:
        B["list_alt"] = load_test(root, phase.split(","), by_case, alt_prices)["list"]
    return B


# ---- v2.1 rules (results21.analyse, lines for H1-H7) -----------------------------------------------


def _err(rows):
    fp = sum(1 for _, _, t, p in rows if not t and p)
    tn = sum(1 for _, _, t, p in rows if not t and not p)
    fn = sum(1 for _, _, t, p in rows if t and not p)
    tp = sum(1 for _, _, t, p in rows if t and p)
    return (fp / (fp + tn) if fp + tn else None), (fn / (fn + tp) if fn + tp else None)


def table21(B, pooled_d4=False, list_key="list"):
    """results21.model_table, restricted to what H1-H7 read. pooled_d4: v2's pooled D4 BA instead."""
    finals, asked, scored, locked, by_case = B["finals"], B["asked"], B["scored"], B["locked"], B["by_case"]
    full = max(len(v) for v in asked.values())
    out = {}
    for arm in sorted(asked):
        res = {"subsampled": len(asked[arm]) < 0.9 * full}
        for dp in DPS:
            cases = [by_case[c] for c in sorted(asked[arm]) if by_case[c]["dp"] == dp]
            if not cases:
                continue
            res[dp] = {}
            for v, ck in (("default", DEFAULT), ("tuned", R21.locked_key(locked, arm, dp))):
                fin = finals[(arm, ck)]
                rows = R21.rows_of(cases, fin, scored, pooled=pooled_d4)
                eager, cautious = _err(R21.rows_of(cases, fin, scored))  # S.metrics: answered, scored cases
                m = {"config": ck, "bal_acc": R21.ba(rows), "eager": eager, "cautious": cautious, "n": len(cases),
                     "answered": len(rows)}
                if dp == "D4" and v == "tuned":
                    m["bal_acc_ci"] = R21.interval(R21.boot(rows, R21.ba))
                m["cost_list"] = sum(B[list_key][(arm, ck, c["case_id"])] for c in cases)
                m["unpriced"] = sum(B["unpriced"][(arm, ck, c["case_id"])] for c in cases)
                m["answered_all"] = sum(1 for c in cases if fin.get(c["case_id"]) and fin[c["case_id"]]["parsed"]["class"] == "ok")
                res[dp][v] = m
        for v in ("default", "tuned"):
            vals = [res[dp][v]["bal_acc"] for dp in DPS if dp in res and res[dp][v]["bal_acc"] is not None]
            res.setdefault("macro", {})[v] = statistics.mean(vals) if len(vals) == len(DPS) else None
        tl = sum(res[dp]["tuned"]["cost_list"] for dp in DPS if dp in res)
        ta = sum(res[dp]["tuned"]["answered_all"] for dp in DPS if dp in res)
        up = sum(res[dp]["tuned"]["unpriced"] for dp in DPS if dp in res)
        res["cost_per_1k_list"] = 1000 * tl / ta if ta and not up else None
        res["unpriced_calls"] = up
        out[arm] = res
    return out


def rules21(B, table=None, pooled_d4=False, lat_key="lat21", best_override=None):
    """H1-H7 as results21.analyse decides them. best_override: {dp: {"dm"|"llm": arm}} (tie sensitivity)."""
    t = table or table21(B, pooled_d4)
    finals, asked, scored, locked, by_case, dev = B["finals"], B["asked"], B["scored"], B["locked"], B["by_case"], B["dev"]
    dms = [a for a in R21.DMS if a in t]
    llms = [a for a in R21.LLMS if a in t]

    def cases_of(a, b, dp):
        return [by_case[c] for c in sorted(asked[a] & asked[b]) if by_case[c]["dp"] == dp]

    def pair(a, b, dp):
        if dp:
            return R21.paired(R21.paired_rows(cases_of(a, b, dp), finals[(a, R21.locked_key(locked, a, dp))],
                                              finals[(b, R21.locked_key(locked, b, dp))], scored, pooled_d4))
        rows = []
        for d in DPS:
            rows += [(tk, (d, st), y, pa, pb) for tk, st, y, pa, pb in
                     R21.paired_rows(cases_of(a, b, d), finals[(a, R21.locked_key(locked, a, d))],
                                     finals[(b, R21.locked_key(locked, b, d))], scored, pooled_d4)]
        return R21.paired(rows, diff=R21._macro_diff)

    bests = {dp: {"dm": R21.best(dms, dp, dev, t), "llm": R21.best(llms, dp, dev, t)} for dp in DPS}
    for dp, v in (best_override or {}).items():
        bests[dp] = dict(bests[dp], **v)
    V, E = {}, {"best": bests}
    h1 = {dp: pair(bests[dp]["llm"], bests[dp]["dm"], dp) for dp in ("D1", "D3")}
    V["H1"] = all(v and v["ci95"][1] is not None and v["ci95"][1] < R21.MARGIN_H1 for v in h1.values())
    E["H1"] = {dp: {"best_llm": bests[dp]["llm"], "best_dm": bests[dp]["dm"], **(v or {})} for dp, v in h1.items()}
    bl = bests["D2"]["llm"]
    h2 = {d: pair(bl, d, "D2") for d in dms}
    V["H2"] = bool(h2) and all(v and v["ci95"][0] is not None and v["ci95"][0] >= R21.MARGIN_H2 for v in h2.values())
    E["H2"] = {"best_llm": bl, **h2}
    h3 = {a: t[a]["D4"]["tuned"]["bal_acc_ci"] for a in t if "D4" in t[a]}
    V["H3"] = all(ci[1] is not None and ci[1] <= R21.BAR_H3 for ci in h3.values())
    E["H3"] = h3
    lat = B[lat_key]
    llm_c = [t[a]["cost_per_1k_list"] for a in llms]
    dm_c = [t[a]["cost_per_1k_list"] for a in dms]
    priced = None not in llm_c and None not in dm_c
    cost = ({"median_llm": statistics.median(llm_c), "max_dm": max(dm_c), "max_dm_model": max(dms, key=lambda a: t[a]["cost_per_1k_list"]),
             "ratio": statistics.median(llm_c) / max(dm_c)} if priced else None)
    lat_ok = all(a in lat for a in dms) and any(a in lat for a in llms)
    med_lat = statistics.median(lat[a]["p50"] for a in llms if a in lat) if lat_ok else None
    faster = bool(lat_ok and all(lat[a]["p50"] < med_lat for a in dms))
    V["H4"] = bool(priced and cost["ratio"] >= R21.RATIO_H4 and faster)
    E["H4"] = {"cost_list": cost, "unpriced_calls": {a: t[a]["unpriced_calls"] for a in t if t[a]["unpriced_calls"]},
               "latency_median_llm_p50": med_lat, "dm_p50": {a: lat[a]["p50"] for a in dms if a in lat},
               "all_dm_faster": faster}
    h5 = {}
    for d, l in R21.PAIRS:
        if d in t and l in t:
            v = pair(d, l, None)
            v["equivalent"] = v["ci90"][0] > -R21.MARGIN_H5 and v["ci90"][1] < R21.MARGIN_H5
            v["non_inferior"] = v["ci95"][0] > -R21.MARGIN_H5
            h5[f"{d} vs {l}"] = v
    V["H5"] = bool(h5) and all(v["equivalent"] for v in h5.values())
    V["H5_per_pair"] = {k: v["equivalent"] for k, v in h5.items()}
    E["H5"] = h5
    gains = {a: t[a]["macro"]["tuned"] - t[a]["macro"]["default"] for a in t
             if t[a]["macro"]["tuned"] is not None and t[a]["macro"]["default"] is not None}
    k = sum(g > 0 for g in gains.values())
    n = sum(g != 0 for g in gains.values())
    V["H6"] = R21.sign_test_p(k, n) < 0.05
    E["H6"] = {"gains": gains, "improved": k, "nonzero": n, "p": R21.sign_test_p(k, n)}
    h7 = {}
    for dp in ("D2", "D4"):
        cells = [a for a in t if dp in t[a]]
        caut = [a for a in cells if (t[a][dp]["tuned"]["cautious"] or 0) > (t[a][dp]["tuned"]["eager"] or 0)]
        h7[dp] = {"cautious": len(caut), "models": len(cells), "holds": len(caut) > len(cells) / 2}
    V["H7"] = all(v["holds"] for v in h7.values())
    E["H7"] = h7
    return {"verdicts": V, "evidence": E, "table": t}


def dev_ties(B, table):
    """Dev ties at the top, per decision point and family (results21.best takes the later name)."""
    out = {}
    for dp in DPS:
        for fam, group in (("dm", R21.DMS), ("llm", R21.LLMS)):
            vals = {a: B["dev"][a][dp] for a in group if dp in B["dev"].get(a, {}) and a in table and not table[a]["subsampled"]}
            if vals:
                top = max(vals.values())
                tied = sorted(a for a, x in vals.items() if x == top)
                if len(tied) > 1:
                    out[f"{dp}|{fam}"] = {"tied": tied, "dev_ba": top, "used": max(tied)}
    return out


# ---- v2 rules (results.py main, hypotheses block) -------------------------------------------------


def _cost_total(recorded, arm, ck, cases):
    """score.metrics' cost_total, added in the same order (case by case, attempt by attempt)."""
    tot = 0.0
    for c in cases:
        for x in recorded.get((arm, ck, c["case_id"]), ()):
            tot += x
    return tot


def table2(B):
    """results.table_rows: pooled BA (score._bal on (truth, pred)), FPR/FNR over answered cases, cost
    = recorded cost_usd of every attempt per answered case."""
    finals, asked, locked, by_case = B["finals"], B["asked"], B["locked"], B["by_case"]
    out = {}
    for arm in sorted(asked):
        res = {}
        for dp in DPS:
            cases = [by_case[c] for c in sorted(asked[arm]) if by_case[c]["dp"] == dp]
            if not cases:
                continue
            res[dp] = {}
            for v, ck in (("default", DEFAULT), ("tuned", R21.locked_key(locked, arm, dp))):
                fin = finals[(arm, ck)]
                rows = [(c["label"] == "yes", fin[c["case_id"]]["parsed"]["label"] == P.LABELS[dp][0]) for c in cases
                        if fin.get(c["case_id"]) and fin[c["case_id"]]["parsed"]["class"] == "ok"]
                fp = sum(1 for tr, p in rows if not tr and p)
                tn = sum(1 for tr, p in rows if not tr and not p)
                fn = sum(1 for tr, p in rows if tr and not p)
                tp = sum(1 for tr, p in rows if tr and p)
                res[dp][v] = {"bal_acc": S._bal(rows), "eager": fp / (fp + tn) if fp + tn else None,
                              "cautious": fn / (fn + tp) if fn + tp else None, "answered": len(rows),
                              "cost_total": _cost_total(B["recorded"], arm, ck, cases)}
        for v in ("default", "tuned"):
            vals = [res[dp][v]["bal_acc"] for dp in DPS if dp in res and res[dp][v]["bal_acc"] is not None]
            res.setdefault("macro", {})[v] = statistics.mean(vals) if len(vals) == len(DPS) else None
        tot = sum(res[dp]["tuned"]["cost_total"] for dp in DPS if dp in res)
        ans = sum(res[dp]["tuned"]["answered"] for dp in DPS if dp in res)
        res["pooled_cost"] = 1000 * tot / ans if ans else None
        out[arm] = res
    return out


def rules2(B):
    """H1-H7 exactly as v2's results.py decides them (point estimates; H5 per pair, non-inferiority)."""
    rows = table2(B)
    finals, asked, locked, by_case, lat = B["finals"], B["asked"], B["locked"], B["by_case"], B["lat2"]
    llms = [x for x in rows if A.ARMS[x]["family"] == "llm"]
    dms = [x for x in rows if A.ARMS[x]["family"] == "decision"]

    def best(group, dp, v="tuned"):
        vals = [(rows[x][dp][v]["bal_acc"], x) for x in group if dp in rows[x] and rows[x][dp][v]["bal_acc"] is not None]
        return max(vals) if vals else (None, None)

    V, E = {}, {}
    for dp in ("D1", "D3"):
        bd, bl = best(dms, dp), best(llms, dp)
        V[f"H1 {dp}"] = bl[0] - bd[0] <= 0.05
        E[f"H1 {dp}"] = {"best_dm": bd[1], "best_dm_ba": bd[0], "best_llm": bl[1], "best_llm_ba": bl[0], "gap": bl[0] - bd[0]}
    V["H1"] = V["H1 D1"] and V["H1 D3"]
    bl = best(llms, "D2")
    gaps = {d: bl[0] - rows[d]["D2"]["tuned"]["bal_acc"] for d in dms}
    V["H2"] = min(gaps.values()) >= 0.05
    E["H2"] = {"best_llm": bl[1], "best_llm_ba": bl[0], "gaps": gaps, "min_gap": min(gaps.values())}
    top4 = best(list(rows), "D4")
    V["H3"] = top4[0] <= 0.70
    E["H3"] = {"best": top4[1], "ba": top4[0]}
    llm_c = [rows[x]["pooled_cost"] for x in llms]
    dm_c = [rows[x]["pooled_cost"] for x in dms]
    med_llm, max_dm = statistics.median(llm_c), max(dm_c)
    med_lat = statistics.median([lat[x]["p50"] for x in llms if x in lat])
    max_dm_lat = max(lat[d]["p50"] for d in dms)
    V["H4"] = max_dm * 10 <= med_llm and max_dm_lat < med_lat
    E["H4"] = {"median_llm_cost": med_llm, "max_dm_cost": max_dm, "ratio": med_llm / max_dm,
               "median_llm_p50": med_lat, "max_dm_p50": max_dm_lat}
    pairs = {}
    for d, l in R21.PAIRS:
        common = asked[d] & asked[l]
        per = {dp: (finals[(d, R21.locked_key(locked, d, dp))], finals[(l, R21.locked_key(locked, l, dp))],
                    [by_case[c] for c in sorted(common) if by_case[c]["dp"] == dp]) for dp in DPS}
        v = K.paired_macro(per)
        lo, hi = v["ci"]
        v["non_inferior"], v["equivalent"] = lo > -0.03, lo > -0.03 and hi < 0.03
        pairs[f"{d} vs {l}"] = v
        V[f"H5 {d} vs {l}"] = v["non_inferior"]
    E["H5"] = pairs
    gains = {x: rows[x]["macro"]["tuned"] - rows[x]["macro"]["default"] for x in rows
             if rows[x]["macro"]["tuned"] is not None and rows[x]["macro"]["default"] is not None}
    V["H6"] = sum(g > 0 for g in gains.values()) > len(gains) / 2
    E["H6"] = {"improved": sum(g > 0 for g in gains.values()), "models": len(gains)}
    caut = sum(1 for x in rows for dp in ("D2", "D4") if dp in rows[x]
               and (rows[x][dp]["tuned"]["cautious"] or 0) > (rows[x][dp]["tuned"]["eager"] or 0))
    totc = sum(1 for x in rows for dp in ("D2", "D4") if dp in rows[x])
    V["H7"] = caut > totc / 2
    E["H7"] = {"cautious_cells": caut, "cells": totc,
               "per_dp": {dp: sum(1 for x in rows if dp in rows[x] and (rows[x][dp]["tuned"]["cautious"] or 0)
                                  > (rows[x][dp]["tuned"]["eager"] or 0)) for dp in ("D2", "D4")}}
    return {"verdicts": V, "evidence": E, "table": rows}


# ---- reproduction checks -------------------------------------------------------------------------


class Checker:
    def __init__(self):
        self.items = []

    def eq(self, name, mine, ref):
        if isinstance(mine, tuple):
            mine = list(mine)
        if isinstance(ref, tuple):
            ref = list(ref)
        ok = mine == ref
        self.items.append({"check": name, "pass": ok, **({} if ok else {"mine": mine, "published": ref})})

    def summary(self, prefix):
        its = [i for i in self.items if i["check"].startswith(prefix)]
        return sum(i["pass"] for i in its), len(its)


def check_v2(chk, r2, B):
    ref = json.loads((schema.V2 / "results.json").read_text())
    for arm, res in sorted(r2["table"].items()):
        for dp in DPS:
            for v in ("default", "tuned"):
                for f in ("bal_acc", "eager", "cautious"):
                    chk.eq(f"v2/{arm}/{dp}/{v}/{f}", res[dp][v][f], ref["rows"][arm][dp][v].get(f))
        for v in ("default", "tuned"):
            chk.eq(f"v2/{arm}/macro/{v}", res["macro"][v], ref["rows"][arm]["macro"][v])
        chk.eq(f"v2/{arm}/pooled_cost", res["pooled_cost"], ref["pooled_cost"][arm])
        chk.eq(f"v2/{arm}/latency_p50", B["lat2"][arm]["p50"], ref["latency"][arm]["p50"])
    for k, v in r2["evidence"]["H5"].items():
        for f in ("diff", "ci", "n"):
            chk.eq(f"v2/H5 {k}/{f}", v[f], ref["macro_pairs"][k][f])
    names = {"H2": "H2 D2", "H3": "H3 D4"}
    for k, v in r2["verdicts"].items():
        if names.get(k, k) in ref["verdicts"]:
            chk.eq(f"v2/verdict {k}", v, ref["verdicts"][names.get(k, k)][0])
    # dev BA of the locked configuration vs v2 TUNING.md ("Best bal. acc." where the best config is locked)
    txt, dp = (schema.V2 / "TUNING.md").read_text(), None
    for line in txt.splitlines():
        m = re.match(r"## (D[1-4])$", line)
        if m:
            dp = m.group(1)
        m = re.match(r"\| (\S+) \| [\d.]+ \| `([^`]+)` \| ([\d.]+) \|", line)
        if m and dp and m.group(2) == R21.locked_key(B["locked"], m.group(1), dp):
            chk.eq(f"v2/dev {m.group(1)}/{dp} (TUNING.md, 1 decimal, pooled)", f"{100 * B['dev_pooled'][m.group(1)][dp]:.1f}", m.group(3))


def check_v21(chk, r21, B):
    ref = json.loads((schema.STUDY / "results.json").read_text())
    V, E, t = r21["verdicts"], r21["evidence"], r21["table"]
    for k in ("H1", "H2", "H3", "H4", "H5", "H5_per_pair", "H6", "H7"):
        chk.eq(f"v2.1/verdict {k}", V[k], ref["verdicts"][k])
    chk.eq("v2.1/best", E["best"], ref["best"])
    for arm in sorted(B["dev"]):
        for dp in sorted(B["dev"][arm]):
            chk.eq(f"v2.1/dev {arm}/{dp}", B["dev"][arm][dp], ref["dev"].get(arm, {}).get(dp))
    for arm, res in sorted(t.items()):
        chk.eq(f"v2.1/{arm}/subsampled", res["subsampled"], ref["table"][arm]["subsampled"])
        for dp in DPS:
            for v in ("default", "tuned"):
                for f in ("bal_acc", "eager", "cautious"):
                    chk.eq(f"v2.1/{arm}/{dp}/{v}/{f}", res[dp][v][f], ref["table"][arm][dp][v].get(f))
        chk.eq(f"v2.1/{arm}/D4/tuned/ci", res["D4"]["tuned"]["bal_acc_ci"], ref["table"][arm]["D4"]["tuned"]["bal_acc_ci"])
        chk.eq(f"v2.1/{arm}/cost list", res["cost_per_1k_list"], ref["table"][arm]["cost_per_1k"]["tuned"]["list"])
        for v in ("default", "tuned"):
            chk.eq(f"v2.1/{arm}/macro/{v}", res["macro"][v], ref["table"][arm]["macro"][v])
    for dp in ("D1", "D3"):
        for f in ("diff", "ci95", "n"):
            chk.eq(f"v2.1/H1 {dp}/{f}", E["H1"][dp][f], ref["evidence"]["H1"][dp][f])
    for d in R21.DMS:
        for f in ("diff", "ci95"):
            chk.eq(f"v2.1/H2 {d}/{f}", E["H2"][d][f], ref["evidence"]["H2"][d][f])
    chk.eq("v2.1/H4 ratio", E["H4"]["cost_list"]["ratio"], ref["evidence"]["H4"]["cost"]["list"]["ratio"])
    chk.eq("v2.1/H4 median LLM p50", E["H4"]["latency_median_llm_p50"], ref["evidence"]["H4"]["latency_median_llm_p50"])
    for k, v in E["H5"].items():
        for f in ("diff", "ci90", "ci95", "n"):
            chk.eq(f"v2.1/H5 {k}/{f}", v[f], ref["evidence"]["H5"][k][f])
    for f in ("improved", "nonzero", "p"):
        chk.eq(f"v2.1/H6 {f}", E["H6"][f], ref["evidence"]["H6"][f])
    chk.eq("v2.1/H7", E["H7"], ref["evidence"]["H7"])
    return ref


# ---- report --------------------------------------------------------------------------------------


def p(x, nd=1):
    return "--" if x is None else f"{100 * x:.{nd}f}"


def ci(c):
    return "--" if not c or c[0] is None else f"[{p(c[0])}, {p(c[1])}]"


def yn(x):
    return "yes" if x else "no"


def cells_v21(r, tag):
    """Short evidence strings for a v2.1-rules result."""
    V, E, t = r["verdicts"], r["evidence"], r["table"]
    out = {}
    for dp in ("D1", "D3"):
        e = E["H1"][dp]
        ok = bool(e.get("ci95") and e["ci95"][1] is not None and e["ci95"][1] < R21.MARGIN_H1)
        out[f"H1 {dp}"] = (f"{yn(ok)}: dev-best {e['best_llm']} − {e['best_dm']} = {p(e.get('diff'))} {ci(e.get('ci95'))} "
                           f"(needs upper < 5)")
    out["H1"] = yn(V["H1"])
    e = E["H2"]
    lows = {d: x["ci95"][0] for d, x in e.items() if d != "best_llm"}
    worst = min(lows, key=lows.get)
    out["H2"] = (f"{yn(V['H2'])}: best LLM (dev) {e['best_llm']} − each DM: "
                 + "; ".join(f"{d} {p(x['diff'])} {ci(x['ci95'])}" for d, x in e.items() if d != "best_llm")
                 + f"; smallest lower bound {p(lows[worst])} ({worst})")
    top = max(E["H3"].items(), key=lambda kv: (kv[1][1] or 0, kv[0]))
    out["H3"] = f"{yn(V['H3'])}: highest upper bound {top[0]} {ci(top[1])} (needs ≤ 70)"
    c = E["H4"]["cost_list"]
    out["H4"] = (f"{yn(V['H4'])}: list price median LLM ${c['median_llm']:.3f} / max DM ({c['max_dm_model']}) "
                 f"${c['max_dm']:.3f} = {c['ratio']:.1f}× (need ≥ 10); DM p50 all below median LLM p50 "
                 f"{E['H4']['latency_median_llm_p50']:.2f} s: {yn(E['H4']['all_dm_faster'])}")
    for k, x in E["H5"].items():
        out[f"H5 {k}"] = (f"{yn(x['equivalent'])}: mean DM − base {p(x['diff'])}, 90% {ci(x['ci90'])} (95% {ci(x['ci95'])}), n={x['n']}; "
                          f"non-inferior {yn(x['non_inferior'])}")
    out["H5"] = yn(V["H5"]) + " (both pairs equivalent required)"
    h6 = E["H6"]
    out["H6"] = f"{yn(V['H6'])}: {h6['improved']}/{h6['nonzero']} gain, sign test p = {h6['p']:.4f} (needs < 0.05)"
    h7 = E["H7"]
    out["H7"] = (f"{yn(V['H7'])}: models with FNR > FPR " + "; ".join(f"{dp} {x['cautious']}/{x['models']}" for dp, x in h7.items())
                 + " (needs > half on each)")
    return out


def cells_v2(r):
    V, E = r["verdicts"], r["evidence"]
    out = {}
    for dp in ("D1", "D3"):
        e = E[f"H1 {dp}"]
        out[f"H1 {dp}"] = (f"{yn(V[f'H1 {dp}'])}: test-best {e['best_llm']} {p(e['best_llm_ba'])} − "
                           f"{e['best_dm']} {p(e['best_dm_ba'])} = {p(e['gap'])} (needs ≤ 5)")
    out["H1"] = yn(V["H1"])
    e = E["H2"]
    out["H2"] = f"{yn(V['H2'])}: test-best LLM {e['best_llm']} {p(e['best_llm_ba'])}; smallest gap {p(e['min_gap'])} (needs ≥ 5)"
    out["H3"] = f"{yn(V['H3'])}: top D4 BA {E['H3']['best']} {p(E['H3']['ba'])} (pooled, point; needs ≤ 70)"
    h4 = E["H4"]
    out["H4"] = (f"{yn(V['H4'])}: recorded cost median LLM ${h4['median_llm_cost']:.3f} / max DM ${h4['max_dm_cost']:.3f} = "
                 f"{h4['ratio']:.1f}× (needs ≥ 10); max DM p50 {h4['max_dm_p50']:.2f} s vs median LLM {h4['median_llm_p50']:.2f} s")
    for k, x in E["H5"].items():
        out[f"H5 {k}"] = f"{yn(x['non_inferior'])}: macro {p(x['diff'])} 95% {ci(x['ci'])}, n={x['n']} (non-inferior at −3)"
    out["H5"] = (yn(all(x["non_inferior"] for x in E["H5"].values())) + " (no combination rule registered; "
                 "'yes' only if both pairs)")
    out["H6"] = f"{yn(V['H6'])}: {E['H6']['improved']}/{E['H6']['models']} gain (majority)"
    out["H7"] = (f"{yn(V['H7'])}: {E['H7']['cautious_cells']}/{E['H7']['cells']} cells (D2 {E['H7']['per_dp']['D2']}, "
                 f"D4 {E['H7']['per_dp']['D4']}); needs > half of cells")
    return out


def cells_pub_v2(ref):
    v = ref["verdicts"]
    out = {k: f"{yn(x[0])}: {x[1]}" for k, x in v.items()}
    out["H1"] = yn(v["H1 D1"][0] and v["H1 D3"][0])
    out["H2"] = out.pop("H2 D2")
    out["H3"] = out.pop("H3 D4")
    out["H5"] = yn(all(x[0] for k, x in v.items() if k.startswith("H5"))) + " (not registered; 'yes' only if both pairs)"
    return out


ROWS = ["H1 D1", "H1 D3", "H1", "H2", "H3", "H4", "H5 openai-decisions vs gpt-6-luna",
        "H5 decision-1 vs qwen3.5-9b", "H5", "H6", "H7"]


def verdict_of(cell):
    return cell.split(":")[0].split(" ")[0]


def report(res):
    L = ["# v2 data under the v2.1 decision rules", "", f"**{HEADER}**", "",
         "Reviewer question: *can the stored v2 data be scored under the v2.1 decision rules, so readers can "
         "separate the data corrections from the rule changes?* Each hypothesis is decided four ways: "
         "{v2, v2.1 data} × {v2, v2.1 rules}. The two diagonal cells are the published results; the two "
         "off-diagonal cells are new and exploratory. Script: `code/v2/revision21_v2rules.py`; numbers: "
         "`revision/V2-UNDER-V21-RULES.json`. BA and differences in percentage points; intervals are the "
         "task-clustered percentile bootstrap (2,000 resamples, seed 21031), paired on shared answered cases, "
         "computed by v2.1's own functions (`results21.ba`, `boot`, `interval`, `paired`, `paired_rows`, `rows_of`, "
         "`_macro_diff`, `scored_strata`, `best`, `sign_test_p`).", ""]
    rc = res["reproduction"]
    L += ["## Reproduction check", "",
          f"- **v2 data, v2 rules** recomputed here vs `paper/experiments/v2/results.json` (every model × decision point "
          f"default and tuned BA, FPR, FNR; macro BA; pooled cost; latency p50; H5 macro difference, 95% interval and n; "
          f"all published verdicts) and the dev BA of each locked configuration vs `v2/TUNING.md`: "
          f"**{rc['v2']['passed']}/{rc['v2']['checks']} exact**.",
          f"- **v2.1 data, v2.1 rules** recomputed here by the same code that scores v2 data under v2.1 rules, vs "
          f"`paper/experiments/v2.1/results.json` (every verdict; dev-best choice; every dev BA; every model × decision "
          f"point BA, FPR, FNR; every D4 tuned interval; list cost per 1k; H1, H2, H5 differences and intervals; H4 "
          f"ratio and latency median; H6 counts and p; H7 counts): **{rc['v2.1']['passed']}/{rc['v2.1']['checks']} exact**.",
          f"- Final-record rule: (arm, config, case) whose v2 rule (last in file) and v2.1 rule (highest attempt) pick "
          f"different records: v2 data {res['final_rule_differences']['v2']}, v2.1 data {res['final_rule_differences']['v2.1']}.",
          "- Exact means equal as Python floats (or strings, for the 1-decimal TUNING.md values); failures are listed in the JSON.", ""]
    c = res["cells"]
    L += ["## Verdicts", "",
          "| Hypothesis | v2 data, v2 rules (published) | v2 data, **v2.1 rules** (new) | v2.1 data, v2 rules (new) | "
          "v2.1 data, v2.1 rules (published) |", "|---|---|---|---|---|"]
    for k in ROWS:
        L.append(f"| {k} | {c['v2_v2'].get(k, '')} | {c['v2_v21'].get(k, '')} | {c['v21_v2'].get(k, '')} | {c['v21_v21'].get(k, '')} |")
    L += ["", "Rows `H1 D1` / `H1 D3` and the two H5 pairs show the deciding numbers; `H1` and `H5` are the verdicts "
          "(v2.1: H1 needs both D1 and D3; H5 needs both pairs equivalent). In the v2 columns, H5 per pair is v2's "
          "published reading (non-inferior at −3, 95% interval); v2 registered no rule for combining the pairs.", ""]
    ch = [k for k, x in res["attribution"].items() if x["v2_v2"] != x["v21_v21"]]
    L += ["## Summary", "", "Published verdicts that change from v2 to v2.1: " + (", ".join(ch) or "none") + ". "
          + " ".join(f"**{k}**: {x['source']}." for k, x in res["attribution"].items() if x["source"] != "no change in any cell"), ""]
    L += ["## Attribution (v2 → v2.1, published verdicts)", "", "| Hypothesis | v2 data, v2 rules | v2 data, v2.1 rules | "
          "v2.1 data, v2 rules | v2.1 data, v2.1 rules | Change comes from |", "|---|---|---|---|---|---|"]
    for k, x in res["attribution"].items():
        L.append(f"| {k} | {x['v2_v2']} | {x['v2_v21']} | {x['v21_v2']} | {x['v21_v21']} | {x['source']} |")
    L += ["", "Reading: the rule change alone is the move from column 1 to column 2; the data change alone is the move "
          "from column 1 to column 3. 'Data' here means everything that differs between the rounds other than the "
          "decision rules: corrected labels and exclusions, the outcome-blind D4 design, fixed tuning cards and new "
          "locked configurations, the new latency run, the price snapshot. The 2×2 is not an additive decomposition.", ""]
    s = res["sensitivity_v2_v21"]
    L += ["## Sensitivity of the new cell (v2 data, v2.1 rules)", ""]
    L += ["**Dev ties for 'best'.** " + ("; ".join(f"{k.replace('|', ' ')}: {', '.join(v['tied'])} tie at dev BA "
                                                    f"{p(v['dev_ba'])}, {v['used']} used" for k, v in s["ties"].items()) or "none") + ".", ""]
    if s["h1_tie_candidates"]:
        L += ["H1 with every tied dev-best candidate (upper 95% bound must be < 5 on both D1 and D3):", "",
              "| D1 LLM | D1 DM | D1 diff [95%] | D3 LLM | D3 DM | D3 diff [95%] | H1 |", "|---|---|---|---|---|---|---|"]
        for x in s["h1_tie_candidates"]:
            L.append(f"| {x['D1']['best_llm']} | {x['D1']['best_dm']} | {p(x['D1']['diff'])} {ci(x['D1']['ci95'])} | "
                     f"{x['D3']['best_llm']} | {x['D3']['best_dm']} | {p(x['D3']['diff'])} {ci(x['D3']['ci95'])} | {yn(x['H1'])} |")
        L.append("")
    pd = s["pooled_d4"]
    L += [f"**Pooled D4 BA (v2's D4 measure) under the v2.1 rules.** H3: {pd['H3']}. H5: {pd['H5']}. H6: {pd['H6']}.", "",
          f"**H4 at the v2.1 price snapshot** (v2 tokens): {s['h4_v21_prices']}.", "",
          f"**H4 latency without dropping the first call** (v2's computation): {s['h4_no_warmup']}.", "",
          f"**D4 strata on v2 data**: scored {', '.join(f'{b}@{k}' for b, k in s['d4_strata']['scored'])}; "
          f"unscored {', '.join(f'{b}@{k}' for b, k in s['d4_strata']['unscored']) or 'none'}.", ""]
    L += ["## Deviations from a faithful application", ""]
    for k, v in DEVIATIONS:
        L.append(f"- **{k}.** {v}")
    L += ["", "## Discrepancies found", ""] + [f"- {x}" for x in res["discrepancies"]] + [""]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=str(OUT_DIR / "V2-UNDER-V21-RULES.md"))
    ap.add_argument("--json", default=str(OUT_DIR / "V2-UNDER-V21-RULES.json"))
    a = ap.parse_args(argv)
    t0 = time.time()
    v2_inst = read_instances(V2_INST, V2_INST_SHA, v2=True)
    v21_inst = read_instances(V21_INST, V21_INST_SHA, v2=False)
    B2 = bundle("v2", v2_inst, V2_REC, "main", ["tune", "tune-reason"], "latency",
                json.loads((schema.V2 / "locked-configs.json").read_text()), v2_prices(), alt_prices=v21_prices())
    B21 = bundle("v2.1", v21_inst, V21_REC, "main", ["tune", "tune-reason"], "latency-2",
                 json.loads((schema.STUDY / "locked-configs.json").read_text()), v21_prices())
    print(f"loaded in {time.time() - t0:.0f} s", file=sys.stderr)

    r_v2_v2 = rules2(B2)
    r_v21_v2 = rules2(B21)
    r_v21_v21 = rules21(B21)
    r_v2_v21 = rules21(B2)
    print(f"rules in {time.time() - t0:.0f} s", file=sys.stderr)

    chk = Checker()
    check_v2(chk, r_v2_v2, B2)
    ref21 = check_v21(chk, r_v21_v21, B21)
    ref2 = json.loads((schema.V2 / "results.json").read_text())

    # sensitivity of the new cell
    ties = dev_ties(B2, r_v2_v21["table"])
    cand = []
    opts = {}
    for dp in ("D1", "D3"):
        b = r_v2_v21["evidence"]["best"][dp]
        opts[dp] = [(l, d) for l in ties.get(f"{dp}|llm", {"tied": [b["llm"]]})["tied"]
                    for d in ties.get(f"{dp}|dm", {"tied": [b["dm"]]})["tied"]]
    if len(opts["D1"]) * len(opts["D3"]) > 1:
        for l1, d1 in opts["D1"]:
            for l3, d3 in opts["D3"]:
                r = rules21(B2, table=r_v2_v21["table"], best_override={"D1": {"llm": l1, "dm": d1}, "D3": {"llm": l3, "dm": d3}})
                cand.append({"D1": r["evidence"]["H1"]["D1"], "D3": r["evidence"]["H1"]["D3"], "H1": r["verdicts"]["H1"]})
    rp = rules21(B2, pooled_d4=True)
    top = max(rp["evidence"]["H3"].items(), key=lambda kv: (kv[1][1] or 0, kv[0]))
    pooled = {"H3": f"{yn(rp['verdicts']['H3'])} (highest upper bound {top[0]} {ci(top[1])})",
              "H5": "; ".join(f"{k} {p(x['diff'])} 90% {ci(x['ci90'])} -> {'equivalent' if x['equivalent'] else 'not equivalent'}"
                              for k, x in rp["evidence"]["H5"].items()) + f" -> H5 {yn(rp['verdicts']['H5'])}",
              "H6": f"{yn(rp['verdicts']['H6'])} ({rp['evidence']['H6']['improved']}/{rp['evidence']['H6']['nonzero']}, "
                    f"p = {rp['evidence']['H6']['p']:.4f})"}
    t_alt = table21(B2, list_key="list_alt")
    r_alt = rules21(B2, table=t_alt)
    c_alt = r_alt["evidence"]["H4"]["cost_list"]
    r_nw = rules21(B2, table=r_v2_v21["table"], lat_key="lat2")
    sens = {"ties": ties, "h1_tie_candidates": cand, "pooled_d4": pooled,
            "h4_v21_prices": f"median LLM ${c_alt['median_llm']:.3f} / max DM ${c_alt['max_dm']:.3f} = {c_alt['ratio']:.1f}× -> "
                             f"H4 {yn(r_alt['verdicts']['H4'])}",
            "h4_no_warmup": f"median LLM p50 {r_nw['evidence']['H4']['latency_median_llm_p50']:.2f} s; DM p50 "
                            + ", ".join(f"{k} {v:.2f}" for k, v in r_nw["evidence"]["H4"]["dm_p50"].items())
                            + f" -> all faster {yn(r_nw['evidence']['H4']['all_dm_faster'])}, H4 {yn(r_nw['verdicts']['H4'])}",
            "d4_strata": {"scored": sorted(map(list, B2["scored"])),
                          "unscored": sorted({(c["benchmark"], c["meta"]["checkpoint"]) for c in B2["test"] if c["dp"] == "D4"} - B2["scored"])}}

    cells = {"v2_v2": cells_pub_v2(ref2), "v2_v21": cells_v21(r_v2_v21, "v2"), "v21_v2": cells_v2(r_v21_v2),
             "v21_v21": cells_v21(r_v21_v21, "v2.1")}
    # the recomputed v2/v2 cell must say what v2 published
    mine_v2 = cells_v2(r_v2_v2)
    att = {}
    for k in ("H1", "H2", "H3", "H4", "H5", "H6", "H7"):
        a_, b_, c_ = verdict_of(cells["v2_v2"][k]), verdict_of(cells["v21_v21"][k]), verdict_of(cells["v2_v21"][k])
        d_ = verdict_of(cells["v21_v2"][k])
        if a_ == b_:
            if c_ == a_ and d_ == a_:
                src = "no change in any cell"
            else:
                src = ("no net change, but " + " and ".join(x for x in (
                    f"the rule change alone would give '{c_}' (v2 data, v2.1 rules)" if c_ != a_ else "",
                    f"the data change alone would give '{d_}' (v2.1 data, v2 rules)" if d_ != a_ else "") if x))
        elif c_ == b_ and d_ == b_:
            src = "either change alone flips it: rules (v2 data, v2.1 rules) and data (v2.1 data, v2 rules) both give the v2.1 verdict"
        elif c_ == b_:
            src = "rule change: v2 data under v2.1 rules already give the v2.1 verdict; v2.1 data under v2 rules keep the v2 verdict"
        elif d_ == b_:
            src = "data change: v2.1 data under v2 rules already give the v2.1 verdict; v2 data under v2.1 rules keep the v2 verdict"
        else:
            src = "only the combination: neither change alone flips it (interaction of rules and data)"
        att[k] = {"v2_v2": a_, "v21_v21": b_, "v2_v21": c_, "v21_v2": d_, "source": src}
    disc = []
    for k in ("H1", "H2", "H3", "H4", "H5", "H6", "H7"):
        if verdict_of(mine_v2[k]) != verdict_of(cells["v2_v2"][k]):
            disc.append(f"{k}: recomputed v2/v2 verdict {verdict_of(mine_v2[k])} differs from published {verdict_of(cells['v2_v2'][k])}")
    fails = [i for i in chk.items if not i["pass"]]
    disc += [f"reproduction mismatch: {i['check']} (mine {i['mine']}, published {i['published']})" for i in fails[:20]]
    unp = r_v2_v21["evidence"]["H4"]["unpriced_calls"]
    if unp:
        disc.append(f"v2 records without list-priceable usage (H4 list price excludes nothing; v2.1 would refuse): {unp}")
    if not disc:
        disc.append("None: every published v2 and v2.1 number checked above is reproduced exactly, and the recomputed "
                    "v2/v2 verdicts equal the published ones.")
    passed2, n2 = chk.summary("v2/")
    passed21, n21 = chk.summary("v2.1/")
    res = {"header": HEADER, "script": "code/v2/revision21_v2rules.py",
           "inputs": {"v2_instances_sha256": V2_INST_SHA, "v21_instances_sha256": V21_INST_SHA,
                      "v2_locked_sha256": schema.sha256_file(schema.V2 / "locked-configs.json"),
                      "v21_locked_sha256": schema.sha256_file(schema.STUDY / "locked-configs.json"),
                      "v2_prices_sha256": schema.sha256_file(schema.V2 / "prices-2026-12-06.json"),
                      "v21_prices_sha256": schema.sha256_file(schema.STUDY / "prices-v2.1.json"),
                      "v2_phases": {"test": "main", "dev": "tune,tune-reason", "latency": "latency"},
                      "v21_phases": {"test": "main", "dev": "tune,tune-reason", "latency": "latency-2"}},
           "reproduction": {"v2": {"passed": passed2, "checks": n2}, "v2.1": {"passed": passed21, "checks": n21},
                            "failures": fails},
           "final_rule_differences": {"v2": B2["final_rule_differences"], "v2.1": B21["final_rule_differences"]},
           "cells": cells, "attribution": att, "discrepancies": disc, "deviations": dict(DEVIATIONS),
           "sensitivity_v2_v21": sens,
           "v2_data_v21_rules": {"verdicts": r_v2_v21["verdicts"], "evidence": r_v2_v21["evidence"],
                                 "dev": B2["dev"], "latency_p50_first_call_dropped": B2["lat21"],
                                 "table": {a: {dp: {v: {f: x[f] for f in ("bal_acc", "eager", "cautious", "config", "answered")}
                                                    for v, x in r_v2_v21["table"][a][dp].items()} for dp in DPS}
                                           | {"subsampled": r_v2_v21["table"][a]["subsampled"],
                                              "macro": r_v2_v21["table"][a]["macro"],
                                              "cost_per_1k_list": r_v2_v21["table"][a]["cost_per_1k_list"]}
                                           for a in r_v2_v21["table"]}},
           "v21_data_v2_rules": {"verdicts": r_v21_v2["verdicts"], "evidence": r_v21_v2["evidence"]},
           "v2_data_v2_rules_recomputed": {"verdicts": r_v2_v2["verdicts"], "evidence": r_v2_v2["evidence"]},
           "v21_published_verdicts": ref21["verdicts"]}
    Path(a.json).write_text(json.dumps(res, indent=1, sort_keys=True, default=str) + "\n")
    Path(a.out).write_text(report(res))
    print(f"done in {time.time() - t0:.0f} s; reproduction v2 {passed2}/{n2}, v2.1 {passed21}/{n21}", file=sys.stderr)


if __name__ == "__main__":
    main()
