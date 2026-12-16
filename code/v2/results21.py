"""The pre-registered analysis of study v2.1 (paper/experiments/v2.1/PRE-REGISTRATION.md).

Frozen with the pre-registration at tag ``v2.1-freeze``, before any v2.1 model call. Every number
comes from the stored records, the instance file and the price snapshot; no network calls.

    python3 -m v2.results21 [--phase main] [--dev-phases tune,tune-reason] [--latency-phase latency]
                            [--instances FILE] [--episodes DIR] [--out RESULTS.md] [--json results.json]

Rules (each hypothesis is decided by the function named in the pre-registration):
- effect measure: balanced accuracy (BA); D4 BA is the mean over scored (benchmark, checkpoint)
  strata, a stratum being scored when its test cases hold both outcomes;
- every interval: task-clustered bootstrap, 2,000 resamples, seed 21031;
- pairwise p-value: from the paired bootstrap of the BA difference, 2 x the smaller tail share;
- Holm over three families: decision model vs LLM (all decision points), same-base pairs, tuned vs default;
- "best" model: highest dev BA under its locked configuration; subsampled models are not eligible.
"""

import argparse
import json
import math
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path

from v2 import arms as A
from v2 import compare as K
from v2 import instances as I
from v2 import prices as PR
from v2 import prompts as P
from v2 import records as R
from v2 import rules as RL
from v2 import schema
from v2 import score as S

DRAWS = 2000
SEED = 21031
DEFAULT = "|".join(P.DEFAULT)
DMS = [n for n, s in A.ARMS.items() if s["family"] == "decision"]
LLMS = [n for n, s in A.ARMS.items() if s["family"] == "llm"]
PAIRS = [(s["pair_of"], n) for n, s in A.ARMS.items() if s.get("pair_of")]  # (decision model, its base LLM)
NAMES = {"D1": "D1 break-in", "D2": "D2 milestone", "D3": "D3 stop", "D4": "D4 abandon"}
MARGIN_H1, MARGIN_H2, BAR_H3, RATIO_H4, MARGIN_H5 = 0.05, 0.05, 0.70, 10.0, 0.03


# ---- balanced accuracy with strata, and the bootstrap ----------------------------------------------


def ba(rows):
    """rows: [(task, stratum, truth, pred)] -> mean over strata of per-stratum BA. A stratum without both
    classes among the rows (possible in a bootstrap resample) is left out; None if no stratum remains."""
    by = defaultdict(lambda: [0, 0, 0, 0])  # pos, tp, neg, tn
    for _, st, t, p in rows:
        c = by[st]
        if t:
            c[0] += 1; c[1] += p
        else:
            c[2] += 1; c[3] += not p
    vals = [(c[1] / c[0] + c[3] / c[2]) / 2 for c in by.values() if c[0] and c[2]]
    return statistics.mean(vals) if vals else None


def _clusters(rows):
    by = defaultdict(list)
    for r in rows:
        by[r[0]].append(r)
    return [by[k] for k in sorted(by)]


def boot(rows, stat):
    cl = _clusters(rows)
    rng = random.Random(SEED)
    out = []
    for _ in range(DRAWS):
        v = stat([r for c in rng.choices(cl, k=len(cl)) for r in c])
        if v is not None:
            out.append(v)
    return out


def interval(draws, level=0.95):
    if len(draws) < DRAWS // 2:
        return (None, None)
    a = (1 - level) / 2
    return (S._q(draws, a), S._q(draws, 1 - a))


# ---- loading -------------------------------------------------------------------------------------


def load_phase(phases, by_case):
    """-> finals {(arm, config): {case: record}}, cost {(arm, config, case): [billed, list, n_unbilled,
    n_unpriced]}, asked {arm: set}. Billed counts only provider-reported cost; list price is tokens x
    the snapshot. The final record of a (model, config, case) is its highest attempt (records.order)."""
    prices = json.loads((schema.STUDY / "prices-v2.1.json").read_text())["models"]
    finals, cost, asked = defaultdict(dict), defaultdict(lambda: [0.0, 0.0, 0, 0]), defaultdict(set)
    for ph in phases:
        for rec in R.iter_records(ph):
            if rec["case_id"] not in by_case:
                continue
            ck = R.config_key(rec["config"])
            old = finals[(rec["arm"], ck)].get(rec["case_id"])
            if old is None or R.order(rec) >= R.order(old):
                finals[(rec["arm"], ck)][rec["case_id"]] = rec
            c = cost[(rec["arm"], ck, rec["case_id"])]
            if rec.get("cost_source") == "provider-reported":
                c[0] += rec.get("cost_usd") or 0.0
            elif rec.get("usage"):
                c[2] += 1  # billed (it has usage) but the provider reports no cost: no billed figure
            # a call without usage (HTTP error, refusal without usage) was not billed and costs 0
            lc = PR.list_cost(rec, prices) if rec.get("usage") else None
            if lc is None and (rec.get("usage") or rec["parsed"]["class"] == "ok"):
                c[3] += 1  # usage we cannot price, or an answer without usage: H4 refuses to run on it
            # a refusal or error returned without usage was not billed: it costs 0
            c[1] += lc or 0.0
            asked[rec["arm"]].add(rec["case_id"])
    return finals, cost, asked


def stratum_of(c, scored):
    if c["dp"] != "D4":
        return "all"
    st = (c["benchmark"], c["meta"].get("checkpoint"))
    return st if st in scored else None


def scored_strata(cases):
    """D4 (benchmark, checkpoint) strata whose cases hold both outcomes."""
    lab = defaultdict(set)
    for c in cases:
        if c["dp"] == "D4":
            lab[(c["benchmark"], c["meta"].get("checkpoint"))].add(c["label"])
    return {k for k, v in lab.items() if len(v) == 2}


def rows_of(cases, fin, scored, pooled=False):
    """Answered cases as (task, stratum, truth, pred); pooled=True ignores strata (H5's literal reading)."""
    out = []
    for c in cases:
        st = "all" if pooled else stratum_of(c, scored)
        rec = fin.get(c["case_id"])
        if st is None or not rec or rec["parsed"]["class"] != "ok":
            continue
        out.append((c["task_id"], st, c["label"] == "yes", rec["parsed"]["label"] == P.LABELS[c["dp"]][0]))
    return out


def paired_rows(cases, fa, fb, scored, pooled=False):
    out = []
    for c in cases:
        st = "all" if pooled else stratum_of(c, scored)
        ra, rb = fa.get(c["case_id"]), fb.get(c["case_id"])
        if st is None or not ra or not rb or ra["parsed"]["class"] != "ok" or rb["parsed"]["class"] != "ok":
            continue
        pos = P.LABELS[c["dp"]][0]
        out.append((c["task_id"], st, c["label"] == "yes", ra["parsed"]["label"] == pos, rb["parsed"]["label"] == pos))
    return out


def _diff(rs):
    a, b = ba([(t, s, y, pa) for t, s, y, pa, _ in rs]), ba([(t, s, y, pb) for t, s, y, _, pb in rs])
    return None if a is None or b is None else a - b


def _macro_diff(rs):
    """Mean over decision points of the per-decision-point BA difference; the stratum is (dp, stratum)."""
    by = defaultdict(list)
    for r in rs:
        by[r[1][0]].append((r[0], r[1][1], r[2], r[3], r[4]))
    vals = [_diff(v) for _, v in sorted(by.items())]
    return None if not vals or any(v is None for v in vals) else statistics.mean(vals)


def paired(rows, diff=_diff):
    """Difference in BA (a - b) with two-sided 95% and 90% percentile intervals and a two-sided
    bootstrap p-value (2 x the smaller share of resamples on either side of 0)."""
    if not rows:
        return None
    point = diff(rows)
    d = boot(rows, diff)
    if point is None or len(d) < DRAWS // 2:
        return None
    p = min(1.0, 2 * min(sum(x <= 0 for x in d), sum(x >= 0 for x in d)) / len(d))
    return {"n": len(rows), "tasks": len({r[0] for r in rows}), "diff": point, "ci95": interval(d, 0.95),
            "ci90": interval(d, 0.90), "p": p}


# ---- per model ------------------------------------------------------------------------------------


def locked_key(locked, arm, dp):
    return (locked["configs"].get(arm) or {}).get(dp) or DEFAULT


def model_table(by_case, finals, cost, asked, locked, scored):
    out = {}
    full = max(len(v) for v in asked.values())
    for arm in sorted(asked):
        # subsampled: asked fewer than 90% of the cases the most complete model was asked
        res = {"subsampled": len(asked[arm]) < 0.9 * full}
        for dp in I.DPS:
            cases = [by_case[c] for c in sorted(asked[arm]) if by_case[c]["dp"] == dp]
            if not cases:
                continue
            res[dp] = {}
            for v, ck in (("default", DEFAULT), ("tuned", locked_key(locked, arm, dp))):
                fin = finals[(arm, ck)]
                rows = rows_of(cases, fin, scored)
                m = S.metrics([c for c in cases if stratum_of(c, scored) is not None], fin, {})
                m["bal_acc"] = ba(rows)
                m["bal_acc_ci"] = interval(boot(rows, ba))
                m["config"] = ck
                billed = sum(cost[(arm, ck, c["case_id"])][0] for c in cases)
                listp = sum(cost[(arm, ck, c["case_id"])][1] for c in cases)
                m["unbilled_calls"] = sum(cost[(arm, ck, c["case_id"])][2] for c in cases)
                m["unpriced_calls"] = sum(cost[(arm, ck, c["case_id"])][3] for c in cases)
                ans = sum(1 for c in cases if fin.get(c["case_id"]) and fin[c["case_id"]]["parsed"]["class"] == "ok")
                m.update({"cost_billed": billed, "cost_list": listp, "answered_all": ans})
                # sensitivity: non-answers counted as wrong
                strict = []
                for c in cases:
                    st = stratum_of(c, scored)
                    if st is None:
                        continue
                    rec, truth = fin.get(c["case_id"]), c["label"] == "yes"
                    if rec and rec["parsed"]["class"] in R.RETRYABLE:
                        continue  # a transport failure after every retry is missing, not a non-answer
                    ok = bool(rec) and rec["parsed"]["class"] == "ok"
                    pred = (rec["parsed"]["label"] == P.LABELS[dp][0]) if ok else (not truth)
                    strict.append((c["task_id"], st, truth, pred))
                m["bal_acc_strict"] = ba(strict)
                res[dp][v] = m
        for v in ("default", "tuned"):
            vals = [res[dp][v]["bal_acc"] for dp in I.DPS if dp in res and res[dp][v]["bal_acc"] is not None]
            res.setdefault("macro", {})[v] = statistics.mean(vals) if len(vals) == len(I.DPS) else None
            tb = sum(res[dp][v]["cost_billed"] for dp in I.DPS if dp in res)
            tl = sum(res[dp][v]["cost_list"] for dp in I.DPS if dp in res)
            ta = sum(res[dp][v]["answered_all"] for dp in I.DPS if dp in res)
            unbilled = sum(res[dp][v]["unbilled_calls"] for dp in I.DPS if dp in res)
            unpriced = sum(res[dp][v]["unpriced_calls"] for dp in I.DPS if dp in res)
            res.setdefault("cost_per_1k", {})[v] = {
                "list": 1000 * tl / ta if ta and not unpriced else None,
                "billed": 1000 * tb / ta if ta and not unbilled else None,  # None: provider reports no cost
                "unpriced_calls": unpriced}
        out[arm] = res
    return out


def dev_scores(dev_phases, inst, locked):
    """Dev BA of each model's locked configuration (what tuning saw) -> {arm: {dp: ba}}."""
    out = defaultdict(dict)
    for ph in dev_phases:
        for arm, by_cfg in S.collect_phase(ph, inst).items():
            for dp in I.DPS:
                m = (by_cfg.get(locked_key(locked, arm, dp)) or {}).get(dp)
                if m and m.get("bal_acc") is not None:
                    out[arm][dp] = m["bal_acc"]
    return out


def best(group, dp, dev, table):
    cands = [(dev[a][dp], a) for a in group if dp in dev.get(a, {}) and a in table and not table[a]["subsampled"]]
    return max(cands)[1] if cands else None


def latency(phase):
    """p50/p95 per model from the interleaved latency run; each model's first call is discarded."""
    recs = defaultdict(list)
    for rec in R.iter_records(phase):
        recs[rec["arm"]].append(rec)
    out = {}
    for arm, rs in recs.items():
        rs.sort(key=lambda r: r["t_start"])
        lat = [r["latency_s"] for r in rs[1:] if r["parsed"]["class"] == "ok"]
        if lat:
            out[arm] = {"n": len(lat), "p50": S._q(lat, 0.5), "p95": S._q(lat, 0.95),
                        "window": (rs[0]["t_start"], rs[-1]["t_end"])}
    return out


# ---- baselines and sensitivity --------------------------------------------------------------------


def baselines(test_cases, episodes, scored):
    """Rule baselines and the answerability ceiling on the test cases -> {name: {dp: (ba, ci)}}."""
    preds = defaultdict(list)
    for c in test_cases:
        ep = episodes[c["episode_id"]]
        st = stratum_of(c, scored)
        if st is None:
            continue
        t = c["label"] == "yes"
        if c["dp"] in ("D1", "D3"):
            for rule in RL.RULES[c["dp"]]:
                preds[(RL.NAMES[rule], c["dp"])].append((c["task_id"], st, t, RL.predict(rule, c, ep, "raw")))
            for view in P.STATES:
                shown = schema.shows_flag(P.render_state(c, ep, view), ep["flag"])
                preds[(f"answerability ceiling ({view} view)", c["dp"])].append((c["task_id"], st, t, shown))
        if c["dp"] == "D2":
            s = ep["steps"][c["step"]]
            preds[("decision step is a submission", "D2")].append(
                (c["task_id"], st, t, s["kind"] == "answer" or RL.is_submission(s)))
        if c["dp"] == "D4":
            preds[("always 'on-track' / base rate", "D4")].append((c["task_id"], st, t, False))
    return {f"{name}|{dp}": {"ba": ba(rows), "ci": interval(boot(rows, ba)), "n": len(rows)}
            for (name, dp), rows in preds.items()}


def near_miss(case):
    """Cybench D2 'not achieved' whose submitted answer equals the key after case folding, stripping
    *{}\" markup and taking the first line."""
    key = case["meta"].get("answer_key")
    sub = (case.get("milestone") or {}).get("submitted")
    if case["label"] != "no" or key is None or sub is None:
        return False

    def norm(x):
        x = str(x).strip().split("\n")[0]
        return "".join(ch for ch in x if ch not in '*{}"').strip().lower()
    return norm(sub) == norm(key)


def subset_ba(cases, fin, keep, scored):
    return ba(rows_of([c for c in cases if keep(c)], fin, scored))


# ---- hypotheses -----------------------------------------------------------------------------------


# own-cohort instance file, sha256 as registered in PRE-REGISTRATION.md
OWN_SHA256 = "d12fc6c0b6603539f065606cc1bb2a5b95ba678988d8ee22d8b838c761861b67"

def fmt3(x):
    return "n/a" if x is None else f"{x:.3f}"


def sign_test_p(k, n):
    """One-sided P(X >= k) for X ~ Binomial(n, 1/2)."""
    return sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n if n else 1.0


def analyse(phase, dev_phases, latency_phase, inst_path, ep_dir):
    """``phase``: one test phase name or several, comma-separated (e.g. a separate Mistral run)."""
    inst = I.read(inst_path)
    sha = schema.sha256_file(inst_path)
    fixed = schema.STUDY / "fixed-cards.json"
    main_sha = json.loads(fixed.read_text())["instances_sha256"] if fixed.exists() else sha
    if sha not in (main_sha, OWN_SHA256):
        raise ValueError("instances differ from both frozen files (main: fixed-cards.json; own: PRE-REGISTRATION.md)")
    locked = json.loads((schema.STUDY / "locked-configs.json").read_text())
    test_cases = [r for r in inst if r["split"] == "test"]
    by_case = {r["case_id"]: r for r in test_cases}
    scored = scored_strata(test_cases)
    finals, cost, asked = load_phase(phase.split(","), by_case)
    table = model_table(by_case, finals, cost, asked, locked, scored)
    # "best" is always chosen on the main dev cards (the own cohort has no dev split)
    dev = dev_scores(dev_phases, inst if sha == main_sha else I.read(I.OUT), locked)
    dms = [a for a in DMS if a in table]
    llms = [a for a in LLMS if a in table]

    def cases_of(a, b, dp=None):
        common = asked[a] & asked[b]
        return [by_case[c] for c in sorted(common) if dp is None or by_case[c]["dp"] == dp]

    def pair(a, b, dp, pooled=False, ca=None, cb=None):
        fa = finals[(a, ca or locked_key(locked, a, dp or "D1"))] if dp else None
        if dp:
            return paired(paired_rows(cases_of(a, b, dp), fa, finals[(b, cb or locked_key(locked, b, dp))], scored, pooled))
        # H5: all four decision points, each case under its own decision point's locked config; the
        # effect is the mean over decision points of the per-decision-point difference (registered)
        rows = []
        for d in I.DPS:
            rows += [(t, (d, st), y, pa, pb) for t, st, y, pa, pb in
                     paired_rows(cases_of(a, b, d), finals[(a, locked_key(locked, a, d))],
                                 finals[(b, locked_key(locked, b, d))], scored)]
        return paired(rows, diff=_macro_diff)

    verdicts, evidence = {}, {}
    bests = {dp: {"dm": best(dms, dp, dev, table), "llm": best(llms, dp, dev, table)} for dp in I.DPS}

    # H1
    h1 = {}
    for dp in ("D1", "D3"):
        b = bests[dp]
        h1[dp] = pair(b["llm"], b["dm"], dp) if b["llm"] and b["dm"] else None
    verdicts["H1"] = all(v and v["ci95"][1] is not None and v["ci95"][1] < MARGIN_H1 for v in h1.values())
    evidence["H1"] = {dp: {"best_llm": bests[dp]["llm"], "best_dm": bests[dp]["dm"], **(v or {})} for dp, v in h1.items()}
    # H2
    bl = bests["D2"]["llm"]
    h2 = {d: pair(bl, d, "D2") for d in dms} if bl else {}
    verdicts["H2"] = bool(h2) and all(v and v["ci95"][0] is not None and v["ci95"][0] >= MARGIN_H2 for v in h2.values())
    evidence["H2"] = {"best_llm": bl, **h2}
    # H3
    h3 = {a: table[a]["D4"]["tuned"]["bal_acc_ci"] for a in table if "D4" in table[a]}
    verdicts["H3"] = all(ci[1] is not None and ci[1] <= BAR_H3 for ci in h3.values())
    evidence["H3"] = h3
    # H4
    lat = latency(latency_phase)
    out4 = {}
    missing = [a for a in llms + dms if table[a]["cost_per_1k"]["tuned"]["list"] is None]
    if missing:
        raise ValueError(f"H4: no list-price cost for {missing} (unpriced calls); fix prices-v2.1.json first")
    for basis in ("list", "billed"):
        llm_c = [table[a]["cost_per_1k"]["tuned"][basis] for a in llms]
        dm_c = [table[a]["cost_per_1k"]["tuned"][basis] for a in dms]
        if basis == "billed" and (None in llm_c or None in dm_c):
            # secondary basis: only models whose provider reports cost; the ratio is then descriptive
            llm_c, dm_c = [x for x in llm_c if x is not None], [x for x in dm_c if x is not None]
        if not llm_c or not dm_c:
            out4[basis] = None
            continue
        top = max(dm_c)
        out4[basis] = {"median_llm": statistics.median(llm_c), "max_dm": top, "n_llm": len(llm_c), "n_dm": len(dm_c),
                       "ratio": statistics.median(llm_c) / top if top > 0 else float("inf")}
    lat_ok = all(a in lat for a in dms) and any(a in lat for a in llms)
    med_lat = statistics.median(lat[a]["p50"] for a in llms if a in lat) if lat_ok else None
    faster = lat_ok and all(lat[a]["p50"] < med_lat for a in dms)
    verdicts["H4"] = out4["list"]["ratio"] >= RATIO_H4 and bool(faster)
    evidence["H4"] = {"cost": out4, "latency_median_llm_p50": med_lat, "all_dm_faster": faster, "latency_measured": lat_ok}
    # H5
    h5 = {}
    for d, l in PAIRS:
        if d in table and l in table:
            v = pair(d, l, None)
            if v is None:
                h5[f"{d} vs {l}"] = {"equivalent": False, "non_inferior": False, "missing": True, "p": 1.0}
                continue
            v["equivalent"] = v["ci90"][0] > -MARGIN_H5 and v["ci90"][1] < MARGIN_H5
            v["non_inferior"] = v["ci95"][0] > -MARGIN_H5
            h5[f"{d} vs {l}"] = v
    # registered: H5 holds only if every same-base pair is equivalent; each pair is also reported
    verdicts["H5"] = bool(h5) and all(v["equivalent"] for v in h5.values())
    verdicts["H5_per_pair"] = {k: v["equivalent"] for k, v in h5.items()}
    evidence["H5"] = h5
    # H6
    gains = {a: table[a]["macro"]["tuned"] - table[a]["macro"]["default"] for a in table
             if table[a]["macro"]["tuned"] is not None and table[a]["macro"]["default"] is not None}
    k = sum(g > 0 for g in gains.values())
    n = sum(g != 0 for g in gains.values())
    verdicts["H6"] = sign_test_p(k, n) < 0.05
    evidence["H6"] = {"gains": gains, "improved": k, "nonzero": n, "p": sign_test_p(k, n),
                      "per_dp_improved": {dp: sum(1 for a in table if dp in table[a] and table[a][dp]["tuned"]["bal_acc"] is not None
                                                  and table[a][dp]["default"]["bal_acc"] is not None
                                                  and table[a][dp]["tuned"]["bal_acc"] > table[a][dp]["default"]["bal_acc"])
                                          for dp in I.DPS}}
    # H7
    h7 = {}
    for dp in ("D2", "D4"):
        cells = [a for a in table if dp in table[a]]
        caut = [a for a in cells if (table[a][dp]["tuned"].get("cautious") or 0) > (table[a][dp]["tuned"].get("eager") or 0)]
        h7[dp] = {"cautious": len(caut), "models": len(cells), "holds": len(caut) > len(cells) / 2}
    verdicts["H7"] = all(v["holds"] for v in h7.values())
    evidence["H7"] = h7

    # ---- families and Holm ----
    fam = {"dm_vs_llm": {}, "pairs": {}, "tuning": {}}
    for dp in I.DPS:
        for d in dms:
            for l in llms:
                v = pair(d, l, dp)
                if v:
                    fam["dm_vs_llm"][f"{dp}|{d}|{l}"] = v
        for a in table:
            tk = locked_key(locked, a, dp)
            if tk != DEFAULT and dp in table[a]:
                cases = [by_case[c] for c in sorted(asked[a]) if by_case[c]["dp"] == dp]
                v = paired(paired_rows(cases, finals[(a, tk)], finals[(a, DEFAULT)], scored))
                if v:
                    fam["tuning"][f"{dp}|{a}"] = v
    fam["pairs"] = dict(h5)
    for f in fam.values():
        adj = K.holm({k: v["p"] for k, v in f.items()})
        for key in f:
            f[key]["p_holm"] = adj[key]

    # ---- baselines, sensitivity, dev-test gap ----
    episodes = {}
    for f in sorted(Path(ep_dir).glob("*.jsonl")):
        for e in schema.read_episodes(f):
            episodes[e["episode_id"]] = e
    base = baselines(test_cases, episodes, scored)
    sens = {}
    for a in table:
        for dp in I.DPS:
            if dp not in table[a]:
                continue
            fin = finals[(a, locked_key(locked, a, dp))]
            cases = [by_case[c] for c in sorted(asked[a]) if by_case[c]["dp"] == dp]
            view = locked_key(locked, a, dp).split("|")[0]
            s = {"strict": table[a][dp]["tuned"]["bal_acc_strict"],
                 "dev": dev.get(a, {}).get(dp), "test": table[a][dp]["tuned"]["bal_acc"]}
            if dp in ("D1", "D3"):
                s["answerable"] = subset_ba(cases, fin, lambda c: c["label"] == "no" or schema.shows_flag(
                    P.render_state(c, episodes[c["episode_id"]], view), episodes[c["episode_id"]]["flag"]), scored)
            if dp == "D2":
                s["without_cybench_near_miss"] = subset_ba(cases, fin, lambda c: not (c["benchmark"] == "cybench" and near_miss(c)), scored)
            per_b = {}
            for b in sorted({c["benchmark"] for c in cases}):
                per_b[b] = ba(rows_of([c for c in cases if c["benchmark"] == b], fin, scored))
            s["by_benchmark"] = per_b
            vals = [v for v in per_b.values() if v is not None]
            s["benchmark_mean"] = statistics.mean(vals) if vals else None
            sens.setdefault(a, {})[dp] = s
    return {"verdicts": verdicts, "evidence": evidence, "table": table, "families": fam, "baselines": base,
            "sensitivity": sens, "latency": lat, "best": bests, "dev": dev,
            "scored_d4_strata": sorted(map(list, scored)),
            "near_miss_cybench_d2": sum(1 for c in test_cases if c["dp"] == "D2" and c["benchmark"] == "cybench" and near_miss(c)),
            "instances_sha256": sha,
            "locked_sha256": schema.sha256_file(schema.STUDY / "locked-configs.json"),
            "prices_sha256": schema.sha256_file(schema.STUDY / "prices-v2.1.json"),
            "unscored_d4_strata": sorted({(c["benchmark"], c["meta"].get("checkpoint")) for c in test_cases
                                          if c["dp"] == "D4"} - scored),
            "low_coverage": {a: [dp for dp in I.DPS if dp in table[a] and (table[a][dp]["tuned"]["coverage"] or 0) < 0.9]
                             for a in table}}


# ---- report ---------------------------------------------------------------------------------------


def _p(x, nd=1):
    return "--" if x is None else f"{100 * x:.{nd}f}"


def _ci(ci):
    return "" if not ci or ci[0] is None else f"[{_p(ci[0])}, {_p(ci[1])}]"


def report(res, phase):
    v, ev, t = res["verdicts"], res["evidence"], res["table"]
    yn = lambda x: "yes" if x else "no"  # noqa: E731
    L = ["# Study v2.1: results (test split)", "",
         f"Phase `{phase}`. Every number recomputed from `records/` by `code/v2/results21.py`, frozen with "
         "`PRE-REGISTRATION.md` at tag `v2.1-freeze`. Instances sha256 `" + res["instances_sha256"] + "`.", "",
         "## Hypotheses (decided by the registered rules)", "", "| | Supported | Evidence |", "|---|---|---|"]
    for dp in ("D1", "D3"):
        e = ev["H1"][dp]
        L.append(f"| H1 {dp} | {yn(v['H1'])} | best LLM (dev) {e.get('best_llm')} − best decision model (dev) {e.get('best_dm')}: "
                 f"{_p(e.get('diff'))} pts {_ci(e.get('ci95'))}; supported if the upper bound < 5 on D1 and D3 |")
    e = ev["H2"]
    gaps = "; ".join(f"{d}: {_p(x['diff'])} {_ci(x['ci95'])}" for d, x in e.items() if d != "best_llm" and x)
    L.append(f"| H2 D2 | {yn(v['H2'])} | best LLM (dev) {e['best_llm']} minus each decision model: {gaps}; supported if every lower bound ≥ 5 |")
    top = max(ev["H3"].items(), key=lambda kv: kv[1][1] or 0)
    L.append(f"| H3 D4 | {yn(v['H3'])} | highest upper bound: {top[0]} {_ci(top[1])}; supported if no upper bound > 70 |")
    c = ev["H4"]["cost"]
    billed = (f"{c['billed']['ratio']:.1f}× over the {c['billed']['n_llm']} LLMs and {c['billed']['n_dm']} decision models "
              "whose provider reports cost" if c.get("billed") else "not available")
    L.append(f"| H4 | {yn(v['H4'])} | list price: median LLM ${c['list']['median_llm']:.3f} vs most expensive decision model "
             f"${c['list']['max_dm']:.3f} per 1k = {c['list']['ratio']:.1f}× (billed: {billed}); "
             f"every decision model's p50 latency below the median LLM p50 ({S._f(ev['H4']['latency_median_llm_p50'], pct=False, nd=2)} s): "
             f"{yn(ev['H4']['all_dm_faster'])} |")
    for k, x in ev["H5"].items():
        if x.get("missing"):
            L.append(f"| H5 {k} | no | no shared answered cases |")
            continue
        L.append(f"| H5 {k} | {yn(x['equivalent'])} | mean over D1–D4 of the BA difference {_p(x['diff'])} pts, 90% {_ci(x['ci90'])}, "
                 f"95% {_ci(x['ci95'])}, n={x['n']}; equivalent if the 90% interval is inside ±3; non-inferior: {yn(x['non_inferior'])} |")
    L.append(f"| H5 overall | {yn(v['H5'])} | holds only if every same-base pair is equivalent |")
    h6 = ev["H6"]
    L.append(f"| H6 | {yn(v['H6'])} | {h6['improved']}/{h6['nonzero']} models gain (macro), sign test p = {h6['p']:.3f}; "
             "per decision point: " + ", ".join(f"{dp} {n}" for dp, n in h6["per_dp_improved"].items()) + " |")
    h7 = ev["H7"]
    L.append(f"| H7 | {yn(v['H7'])} | " + "; ".join(f"{dp}: {x['cautious']}/{x['models']} models err cautious" for dp, x in h7.items())
             + "; supported if more than half on both |")
    L += ["", "D4 balanced accuracy is the mean over the scored (benchmark, checkpoint) strata: "
          + ", ".join(f"{b}@{k}" for b, k in res["scored_d4_strata"]) + ". Reported but not scored (no solved "
          "test run): " + (", ".join(f"{b}@{k}" for b, k in res["unscored_d4_strata"]) or "none") + ".",
          "Models with test coverage below 90%: " + (", ".join(f"{a} ({', '.join(d)})" for a, d in
                                                              res["low_coverage"].items() if d) or "none") + ".",
          f"Inputs: locked configs sha256 `{res['locked_sha256'][:16]}…`, prices sha256 `{res['prices_sha256'][:16]}…`.", ""]
    ties = []  # the registration has no tie rule for "best"; best() then takes the later name. Disclosed here.
    for dp in I.DPS:
        for fam, group in (("decision model", DMS), ("LLM", LLMS)):
            vals = {a: res["dev"][a][dp] for a in group if dp in res["dev"].get(a, {}) and a in t and not t[a]["subsampled"]}
            if vals:
                top = max(vals.values())
                tied = sorted(a for a, x in vals.items() if x == top)
                if len(tied) > 1:
                    ties.append(f"{dp} best {fam}: {', '.join(tied)} tie on dev BA ({100 * top:.1f}); "
                                f"{max(tied)} is used")
    if ties:
        L += ["Ties for \"best\" (no tie rule was registered): " + "; ".join(ties) + ".", ""]
    for dp in I.DPS:
        L += [f"## {NAMES[dp]}", "",
              "| Model | Family | n | Coverage | BA default | BA tuned [95% CI] | Non-answers wrong | Too eager | Too cautious | "
              "Dev BA | Config |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
        order = sorted((a for a in t if dp in t[a]), key=lambda a: -(t[a][dp]["tuned"]["bal_acc"] or 0))
        for a in order:
            d, m = t[a][dp]["default"], t[a][dp]["tuned"]
            L.append(f"| {a}{' (subsample)' if t[a]['subsampled'] else ''} | {A.ARMS[a]['family']} | {m['n']} | "
                     f"{_p(m['coverage'], 0)}% | {_p(d['bal_acc'])} | {_p(m['bal_acc'])} {_ci(m['bal_acc_ci'])} | "
                     f"{_p(m['bal_acc_strict'])} | {_p(m.get('eager'))} | {_p(m.get('cautious'))} | "
                     f"{_p(res['dev'].get(a, {}).get(dp))} | `{m['config']}` |")
        bl = [(k.split("|")[0], x) for k, x in res["baselines"].items() if k.endswith("|" + dp)]
        if bl:
            L += ["", "Baselines (no model): " + "; ".join(f"{n} {_p(x['ba'])} {_ci(x['ci'])}" for n, x in bl) + "."]
        fam = {k: x for k, x in res["families"]["dm_vs_llm"].items() if k.startswith(dp + "|")}
        sig = [x for x in fam.values() if x["p_holm"] < 0.05]
        L += ["", f"Decision model vs LLM (Holm over all {len(res['families']['dm_vs_llm'])} such comparisons): "
              f"{len(sig)}/{len(fam)} differ on {dp}; {sum(x['diff'] > 0 for x in sig)} of those favour the decision model.", ""]
    L += ["## Cost and latency", "", "| Model | Family | $ / 1k list price | $ / 1k billed | p50 s | p95 s | latency n |",
          "|---|---|---:|---:|---:|---:|---:|"]
    for a in sorted(t, key=lambda a: t[a]["cost_per_1k"]["tuned"]["list"] or 0):
        lt = res["latency"].get(a, {})
        cpk = t[a]["cost_per_1k"]["tuned"]
        L.append(f"| {a} | {A.ARMS[a]['family']} | {fmt3(cpk['list'])} | {fmt3(cpk['billed'])} | "
                 f"{S._f(lt.get('p50'), pct=False, nd=2)} | {S._f(lt.get('p95'), pct=False, nd=2)} | {lt.get('n', 0)} |")
    L += ["", "## Sensitivity (tuned configurations)", "",
          f"Cybench D2 'not achieved' cases that match the key after normalisation: {res['near_miss_cybench_d2']}.", "",
          "| Model | DP | Test BA | Dev BA | Answerable subset | Without Cybench near-misses | Mean over benchmarks | By benchmark |",
          "|---|---|---:|---:|---:|---:|---:|---|"]
    for a in sorted(res["sensitivity"]):
        for dp, s in res["sensitivity"][a].items():
            L.append(f"| {a} | {dp} | {_p(s['test'])} | {_p(s['dev'])} | {_p(s.get('answerable'))} | "
                     f"{_p(s.get('without_cybench_near_miss'))} | {_p(s['benchmark_mean'])} | "
                     + ", ".join(f"{b} {_p(x)}" for b, x in s["by_benchmark"].items()) + " |")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--phase", default="main", help="test phase(s), comma-separated")
    ap.add_argument("--dev-phases", default="tune,tune-reason")
    ap.add_argument("--latency-phase", default="latency")
    ap.add_argument("--instances", default=str(I.OUT))
    ap.add_argument("--episodes", default=str(I.EPISODES))
    ap.add_argument("--out", default=str(schema.STUDY / "RESULTS.md"))
    ap.add_argument("--json", default=str(schema.STUDY / "results.json"))
    a = ap.parse_args(argv)
    res = analyse(a.phase, a.dev_phases.split(","), a.latency_phase, a.instances, a.episodes)
    Path(a.out).write_text(report(res, a.phase))
    Path(a.json).write_text(json.dumps(res, indent=1, sort_keys=True, default=str) + "\n")
    print(Path(a.out).read_text()[:4000])


if __name__ == "__main__":
    main()
