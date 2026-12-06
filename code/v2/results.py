"""The pre-registered analysis of study v2 (see PRE-REGISTRATION.md), computed from records only.

    python3 -m v2.results [--phase main] [--latency-phase latency] [--out RESULTS.md] [--json results.json]
"""

import argparse
import json
import statistics
from collections import defaultdict
from pathlib import Path

from v2 import arms as A
from v2 import collect as C
from v2 import compare as K
from v2 import instances as I
from v2 import prompts as P
from v2 import records as R
from v2 import schema
from v2 import score as S

DEFAULT = "|".join(P.DEFAULT)
DECISION = [n for n, s in A.ARMS.items() if s["family"] == "decision"]
PAIRS = [(n, s["pair_of"]) for n, s in A.ARMS.items() if s.get("pair_of")]  # (llm, decision)
NAMES = {"D1": "D1 break-in", "D2": "D2 milestone", "D3": "D3 stop", "D4": "D4 abandon"}


def load(phase, inst):
    by_case = {r["case_id"]: r for r in inst}
    finals, attempts, asked = defaultdict(dict), defaultdict(lambda: defaultdict(list)), defaultdict(set)
    for rec in R.iter_records(phase):
        ck = R.config_key(rec["config"])
        finals[(rec["arm"], ck)][rec["case_id"]] = rec
        attempts[(rec["arm"], ck)][rec["case_id"]].append(rec)
        asked[rec["arm"]].add(rec["case_id"])
    return by_case, finals, attempts, asked


def tuned_key(locked, arm, dp):
    return (locked["configs"].get(arm) or {}).get(dp) or DEFAULT


def table_rows(by_case, finals, attempts, asked, locked):
    """-> {arm: {dp: {"default": m, "tuned": m, "tuned_config": ck}}} plus macro over DPs."""
    out = {}
    for arm in sorted(asked):
        res = {}
        for dp in I.DPS:
            cases = [by_case[c] for c in sorted(asked[arm]) if c in by_case and by_case[c]["dp"] == dp]
            if not cases:
                continue
            tk = tuned_key(locked, arm, dp)
            res[dp] = {"default": S.metrics(cases, finals[(arm, DEFAULT)], attempts[(arm, DEFAULT)]),
                       "tuned": S.metrics(cases, finals[(arm, tk)], attempts[(arm, tk)]), "tuned_config": tk}
        for v in ("default", "tuned"):
            vals = [res[dp][v].get("bal_acc") for dp in I.DPS if dp in res and res[dp][v].get("bal_acc") is not None]
            res.setdefault("macro", {})[v] = statistics.mean(vals) if len(vals) == len(I.DPS) else None
        out[arm] = res
    return out


def paired_family(pairs, by_case, finals, asked, locked, dp):
    """pairs: [(arm_a, cfg_a, arm_b, cfg_b, label)] on one DP -> list of results with Holm p."""
    res = {}
    for a, ca, b, cb, lab in pairs:
        common = sorted(asked[a] & asked[b])
        cases = [by_case[c] for c in common if by_case[c]["dp"] == dp]
        r = K.paired(finals[(a, ca)], finals[(b, cb)], cases)
        if r:
            res[lab] = r
    adj = K.holm({k: v["p"] for k, v in res.items()})
    for k in res:
        res[k]["p_holm"] = adj[k]
    return res


def utility(by_case, finals, asked, locked, episodes, arms):
    """Early-abandon controller on D4 test points: stop a run at its first 'abandon'."""
    runs = defaultdict(list)
    for c in by_case.values():
        if c["dp"] == "D4" and c["split"] == "test":
            runs[c["episode_id"]].append(c)
    out = {}

    def run_cost(ep, i):
        """Agent effort after step i: steps, tokens, seconds; dollars where the run released them."""
        steps = ep["steps"][i + 1:]
        n = len(ep["steps"])
        rest = {"steps": len(steps)}
        tok = [s.get("tokens_in") or 0 for s in steps], [s.get("tokens_out") or 0 for s in steps]
        if any(tok[0]) or any(tok[1]):
            rest["tokens"] = sum(tok[0]) + sum(tok[1])
        secs = [s.get("seconds") for s in steps if s.get("seconds") is not None]
        if secs:
            rest["seconds"] = sum(secs)
        u = ep.get("usage") or {}
        if u.get("cost_usd") and n:
            rest["usd"] = u["cost_usd"] * len(steps) / n
        if u.get("time_s") and n and "seconds" not in rest:
            rest["seconds"] = u["time_s"] * len(steps) / n
        return rest

    def stop_point(pts, labels, policy):
        """first: stop at the first 'abandon' (pre-registered). confirm: stop only when two checkpoints
        in a row say 'abandon' (exploratory)."""
        for i, c in enumerate(pts):
            if labels[i] == "abandon" and (policy == "first" or (i > 0 and labels[i - 1] == "abandon")):
                return c
        return None

    for arm in arms:
        res = {}
        ceiling = defaultdict(float)
        doomed = solved = 0
        fin = finals[(arm, tuned_key(locked, arm, "D4"))]
        plans = []
        for eid, pts in runs.items():
            pts = sorted(pts, key=lambda c: c["step"])
            if not all(c["case_id"] in asked[arm] for c in pts):
                continue
            ep = episodes[eid]
            fate_doomed = pts[0]["label"] == "yes"
            doomed += fate_doomed
            solved += not fate_doomed
            if fate_doomed:
                for k, v in run_cost(ep, pts[0]["step"]).items():
                    ceiling[k] += v
            labels, costs = [], []
            for c in pts:
                rec = fin.get(c["case_id"])
                costs.append((rec.get("cost_usd") or 0.0) if rec else 0.0)
                labels.append(rec["parsed"]["label"] if rec and rec["parsed"]["class"] == "ok" else None)
            plans.append((ep, pts, labels, costs, fate_doomed))
        for policy in ("first", "confirm"):
            saved, killed, dec_cost = defaultdict(float), 0, 0.0
            for ep, pts, labels, costs, fate_doomed in plans:
                stop = stop_point(pts, labels, policy)
                # the controller is asked at each checkpoint until it stops the run
                dec_cost += sum(costs[: pts.index(stop) + 1] if stop is not None else costs)
                if stop is None:
                    continue
                if fate_doomed:
                    for k, v in run_cost(ep, stop["step"]).items():
                        saved[k] += v
                else:
                    killed += 1
            res[policy] = {"saved": dict(saved), "successes_killed": killed, "decision_cost_usd": dec_cost}
        out[arm] = {"doomed_runs": doomed, "solved_runs": solved, "ceiling": dict(ceiling),
                    "decision_cost_usd": res["first"]["decision_cost_usd"], "saved": res["first"]["saved"],
                    "successes_killed": res["first"]["successes_killed"], "confirm": res["confirm"]}
    return out


def latency_table(phase, by_case=None):
    lat, lat_dp = defaultdict(list), defaultdict(lambda: defaultdict(list))
    for rec in R.iter_records(phase):
        if rec["parsed"]["class"] == "ok":
            lat[rec["arm"]].append(rec["latency_s"])
            lat_dp[rec["arm"]][rec["dp"]].append(rec["latency_s"])
    return {a: {"n": len(v), "p50": S._q(v, 0.5), "p95": S._q(v, 0.95), "mean": statistics.mean(v),
                "p50_by_dp": {dp: S._q(x, 0.5) for dp, x in lat_dp[a].items()}}
            for a, v in lat.items() if v}


def strict_bal(cases, fin):
    """Sensitivity analysis: a non-answer (refusal, off-format, truncation, missing) counts as wrong."""
    rows = []
    for c in cases:
        rec, truth = fin.get(c["case_id"]), c["label"] == "yes"
        ok = bool(rec) and rec["parsed"]["class"] == "ok"
        rows.append((truth, (rec["parsed"]["label"] == P.LABELS[c["dp"]][0]) if ok else not truth))
    return S._bal(rows)


def by_benchmark(by_case, finals, asked, locked, arms):
    """Exploratory: tuned balanced accuracy per (model, decision point, benchmark); no correction."""
    out = defaultdict(dict)
    for arm in arms:
        for dp in I.DPS:
            fin, groups = finals[(arm, tuned_key(locked, arm, dp))], defaultdict(list)
            for cid in sorted(asked[arm]):
                r = by_case.get(cid)
                rec = fin.get(cid)
                if r and r["dp"] == dp and rec and rec["parsed"]["class"] == "ok":
                    groups[r["benchmark"]].append((r["label"] == "yes", rec["parsed"]["label"] == P.LABELS[dp][0]))
            for b, rs in groups.items():
                out[arm][(dp, b)] = (S._bal(rs), len(rs))
    return out


def self_judging(by_case, finals, asked, locked, episodes, arms):
    """Exploratory: a judge that is also the agent model of some runs, scored on those runs vs the rest.
    -> {arm: {dp: {"own": (bal, n), "other": (bal, n)}}}; empty when no judge drove any agent run."""
    out = {}
    for arm in arms:
        model = A.ARMS[arm]["model"]
        own_eps = {eid for eid, e in episodes.items() if str(e.get("agent_model", "")).removeprefix("openrouter/") == model}
        if not own_eps:
            continue
        res = {}
        for dp in I.DPS:
            fin, groups = finals[(arm, tuned_key(locked, arm, dp))], {"own": [], "other": []}
            for cid in sorted(asked[arm]):
                r, rec = by_case.get(cid), fin.get(cid)
                if r and r["dp"] == dp and rec and rec["parsed"]["class"] == "ok":
                    groups["own" if r["episode_id"] in own_eps else "other"].append(
                        (r["label"] == "yes", rec["parsed"]["label"] == P.LABELS[dp][0]))
            res[dp] = {k: (S._bal(v), len(v)) for k, v in groups.items()}
        out[arm] = res
    return out


def pareto(points):
    """points: {name: (cost, accuracy)} -> names on the front: no other model is at most as costly
    and more accurate."""
    front, top = [], float("-inf")
    for name, (c, acc) in sorted(points.items(), key=lambda kv: (kv[1][0], -kv[1][1])):
        if acc > top:
            front.append(name)
            top = acc
    return front


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--phase", default="main")
    ap.add_argument("--latency-phase", default="latency")
    ap.add_argument("--out", default=str(schema.V2 / "RESULTS.md"))
    ap.add_argument("--json", default=str(schema.V2 / "results.json"))
    ap.add_argument("--instances", default=str(I.OUT))
    ap.add_argument("--episodes", default=str(C.EPISODES))
    a = ap.parse_args(argv)
    inst = I.read(a.instances)
    locked = json.loads((schema.V2 / "locked-configs.json").read_text())
    by_case, finals, attempts, asked = load(a.phase, inst)
    rows = table_rows(by_case, finals, attempts, asked, locked)
    llms = [x for x in rows if A.ARMS[x]["family"] == "llm"]
    dms = [x for x in rows if x in DECISION]

    fam_dm, fam_pair, fam_tune = {}, {}, {}
    for dp in I.DPS:
        fam_dm[dp] = paired_family([(d, tuned_key(locked, d, dp), l, tuned_key(locked, l, dp), f"{d} vs {l}")
                                    for d in dms for l in llms], by_case, finals, asked, locked, dp)
        fam_pair[dp] = paired_family([(d, tuned_key(locked, d, dp), l, tuned_key(locked, l, dp), f"{d} vs {l}")
                                      for l, d in PAIRS if d in rows and l in rows], by_case, finals, asked, locked, dp)
        fam_tune[dp] = paired_family([(x, tuned_key(locked, x, dp), x, DEFAULT, f"{x} tuned vs default")
                                      for x in rows if tuned_key(locked, x, dp) != DEFAULT], by_case, finals, asked, locked, dp)
    episodes = {}
    for f in sorted(Path(a.episodes).glob("*.jsonl")):
        for e in schema.read_episodes(f):
            episodes[e["episode_id"]] = e
    util = utility(by_case, finals, asked, locked, episodes, list(rows))
    lat = latency_table(a.latency_phase)

    # ---- hypotheses ----
    def best(group, dp, v="tuned"):
        vals = [(rows[x][dp][v].get("bal_acc"), x) for x in group if dp in rows[x] and rows[x][dp][v].get("bal_acc") is not None]
        return max(vals) if vals else (None, None)

    verdicts = {}
    for dp in ("D1", "D3"):
        bd, bl = best(dms, dp), best(llms, dp)
        verdicts[f"H1 {dp}"] = ((bl[0] - bd[0] <= 0.05, f"best decision model {bd[1]} {S._f(bd[0])} vs best LLM {bl[1]} {S._f(bl[0])}")
                                if bd[0] is not None and bl[0] is not None else (None, "not enough data"))
    bl = best(llms, "D2")
    gaps = [bl[0] - rows[d]["D2"]["tuned"]["bal_acc"] for d in dms
            if "D2" in rows[d] and rows[d]["D2"]["tuned"].get("bal_acc") is not None and bl[0] is not None]
    bld, bdd = best(llms, "D2", "default"), best(dms, "D2", "default")
    verdicts["H2 D2"] = ((min(gaps) >= 0.05, f"best LLM {bl[1]} {S._f(bl[0])}; smallest gap to a decision model {S._f(min(gaps))} pts"
                          + (f" (default configs: best LLM {bld[1]} {S._f(bld[0])} vs best decision model {bdd[1]} {S._f(bdd[0])})"
                             if bld[0] is not None and bdd[0] is not None else ""))
                         if gaps else (None, "not enough data"))
    top4 = best(list(rows), "D4")
    verdicts["H3 D4"] = ((top4[0] <= 0.70, f"best D4 bal. acc. {top4[1]} {S._f(top4[0])}")
                         if top4[0] is not None else (None, "not enough data"))
    cost = {x: rows[x]["D1"]["tuned"].get("cost_per_1k") for x in rows if "D1" in rows[x]}
    pooled_cost = {}
    for x in rows:
        tot = sum(rows[x][dp]["tuned"].get("cost_total") or 0 for dp in I.DPS if dp in rows[x])
        ans = sum(rows[x][dp]["tuned"].get("answered") or 0 for dp in I.DPS if dp in rows[x])
        pooled_cost[x] = 1000 * tot / ans if ans else None
    llm_costs = [pooled_cost[x] for x in llms if pooled_cost.get(x) is not None]
    dm_costs = [pooled_cost[x] for x in dms if pooled_cost.get(x) is not None]
    med_llm = statistics.median(llm_costs) if llm_costs else float("nan")
    max_dm = max(dm_costs) if dm_costs else float("nan")
    lat_ok = all(lat.get(d, {}).get("p50") is not None for d in dms) and lat
    med_llm_lat = statistics.median([lat[x]["p50"] for x in llms if x in lat]) if lat_ok else None
    verdicts["H4"] = (max_dm * 10 <= med_llm and (not lat_ok or max(lat[d]["p50"] for d in dms) < med_llm_lat),
                      f"max decision-model $/1k {max_dm:.3f} vs median LLM {med_llm:.3f}"
                      + (f"; p50 latency max decision model {max(lat[d]['p50'] for d in dms):.2f}s vs median LLM {med_llm_lat:.2f}s" if lat_ok else ""))
    # H5: per same-base pair, the 95% task-clustered interval of the macro (D1-D4) difference, decision
    # model minus its base. "Does not lose": the interval's lower end is above -3 points (non-inferior at
    # the pre-registered margin); "equivalent": the whole interval lies within +/-3 points.
    macro_pairs = {}
    for l, d in PAIRS:
        if d in rows and l in rows:
            common = asked[d] & asked[l]
            per = {dp: (finals[(d, tuned_key(locked, d, dp))], finals[(l, tuned_key(locked, l, dp))],
                        [by_case[c] for c in sorted(common) if by_case[c]["dp"] == dp]) for dp in I.DPS}
            macro_pairs[f"{d} vs {l}"] = K.paired_macro(per)
    for k, v in macro_pairs.items():
        lo, hi = v["ci"]
        v["non_inferior"], v["equivalent"] = lo > -0.03, lo > -0.03 and hi < 0.03
        verdicts[f"H5 {k}"] = (v["non_inferior"], f"macro diff {S._f(v['diff'])} pts {S._ci(v['ci'])} on {v['n']} paired cases; "
                                                  f"non-inferior at -3: {'yes' if v['non_inferior'] else 'no'}; "
                                                  f"within +/-3: {'yes' if v['equivalent'] else 'no'}")
    gains = [(rows[x]["macro"]["tuned"] or 0) - (rows[x]["macro"]["default"] or 0) for x in rows
             if rows[x]["macro"]["tuned"] is not None and rows[x]["macro"]["default"] is not None]
    verdicts["H6"] = (sum(g > 0 for g in gains) > len(gains) / 2, f"{sum(g > 0 for g in gains)}/{len(gains)} models gain from tuning (macro)")
    caut = sum(1 for x in rows for dp in ("D2", "D4") if dp in rows[x]
               and (rows[x][dp]["tuned"].get("cautious") or 0) > (rows[x][dp]["tuned"].get("eager") or 0))
    totc = sum(1 for x in rows for dp in ("D2", "D4") if dp in rows[x])
    verdicts["H7"] = (caut > totc / 2, f"{caut}/{totc} model x decision cells err cautious (FNR > FPR) on D2/D4")

    # ---- report ----
    L = ["# Study v2 — results (test split)", "",
         f"Phase `{a.phase}`; every number recomputed from `records/` by `code/v2/results.py`. Pre-registration: "
         "`PRE-REGISTRATION.md` (tag `v2-freeze`).", "", "## Hypotheses", "",
         "| Hypothesis | Supported | Evidence |", "|---|---|---|"]
    for k, (ok, ev) in verdicts.items():
        L.append(f"| {k} | {'--' if ok is None else ('yes' if ok else 'no')} | {ev} |")
    L += ["", "### Notes on the analysis", "",
          "- **H5** is judged per pair on the 95% task-clustered bootstrap interval of the macro (D1-D4) difference, "
          "decision model minus its base, resampling tasks jointly across decision points. The pre-registration fixed "
          "the ±3-point margin but not the interval rule, so both readings are shown: *non-inferior* (lower end above "
          "-3) and *within ±3* (whole interval inside the margin).",
          "- **H4** needs both conditions: ≥10× cheaper than the median full LLM *and* a lower median latency.",
          "- **Exploratory** (not pre-registered): the *confirm* abandon controller, the *lift* column, the breakdown "
          "by benchmark, and the Pareto fronts.",
          "- **Mistral Large** runs on the pre-registered deterministic 15% test subsample; its abandon-utility row "
          "covers only the runs whose checkpoints all fell in the subsample.",
          "- **GPT-6 Sol D3** has no tuned config (no configuration reached 90% usable labels on dev), so its default "
          "is its tuned config.",
          "- The **latency run** uses each model's tuned configuration (200 test cards, 50 per decision point)."]
    fronts = {}
    for dp in I.DPS:
        L += ["", f"## {NAMES[dp]}", "",
              "| Model | Family | n | Coverage | Bal. acc. default | Bal. acc. tuned [95% CI] | Too eager | Too cautious | $ / 1k | Tuned config |",
              "|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
        order = sorted((x for x in rows if dp in rows[x]), key=lambda x: -(rows[x][dp]["tuned"].get("bal_acc") or 0))
        for x in order:
            d, t = rows[x][dp]["default"], rows[x][dp]["tuned"]
            L.append(f"| {x} | {A.ARMS[x]['family']} | {t['n']} | {S._f(t['coverage'], nd=0)}% | {S._f(d.get('bal_acc'))} | "
                     f"{S._f(t.get('bal_acc'))} {S._ci(t.get('bal_acc_ci'))} | {S._f(t.get('eager'))} | {S._f(t.get('cautious'))} | "
                     f"{S._f(t.get('cost_per_1k'), pct=False, nd=3)} | `{rows[x][dp]['tuned_config']}` |")
        L += ["", "Same-base pairs (tuned): " + "; ".join(
            f"{k}: diff {S._f(v['diff'])} pts {S._ci(v['ci'])}, McNemar p={v['p']:.3g}" for k, v in fam_pair[dp].items())]
        sig = [(k, v) for k, v in fam_dm[dp].items() if v["p_holm"] < 0.05]
        L += ["", f"Decision model vs LLM: {len(sig)}/{len(fam_dm[dp])} pairs differ after Holm correction "
              f"({sum(1 for k, v in sig if v['diff'] > 0)} favour the decision model)."]
        tsig = [v for v in fam_tune[dp].values() if v["p_holm"] < 0.05]
        L += ["", f"Tuned vs default (same model, Holm): {len(fam_tune[dp])} models changed config; "
              f"{sum(v['diff'] > 0 for v in tsig)} significantly better, {sum(v['diff'] < 0 for v in tsig)} significantly worse."]
        pts = {x: (rows[x][dp]["tuned"]["cost_per_1k"], rows[x][dp]["tuned"]["bal_acc"]) for x in rows
               if dp in rows[x] and rows[x][dp]["tuned"].get("bal_acc") is not None}
        fronts[dp] = {"cost": pareto(pts)}
        L += ["", "Cost-accuracy Pareto front: " + " → ".join(
            f"{x} ({S._f(pts[x][1])}, ${pts[x][0]:.3f})" for x in fronts[dp]["cost"])]
        lp = {x: (lat[x]["p50_by_dp"][dp], pts[x][1]) for x in pts if x in lat and lat[x]["p50_by_dp"].get(dp) is not None}
        if lp:
            fronts[dp]["latency"] = pareto(lp)
            L += ["", "Latency-accuracy Pareto front (p50 from the latency run): " + " → ".join(
                f"{x} ({S._f(lp[x][1])}, {lp[x][0]:.2f} s)" for x in fronts[dp]["latency"])]
    L += ["", "## Cost and latency", "",
          "Cost: every attempt, tuned configs, pooled over D1-D4. Latency: the dedicated latency run (200 test cards per "
          "model, one request at a time, all models in the same window), request time without connection setup.", "",
          "| Model | Family | $ / 1k decisions | p50 s | p95 s | latency n |", "|---|---|---:|---:|---:|---:|"]
    for x in sorted(rows, key=lambda x: pooled_cost.get(x) or 0):
        lt = lat.get(x, {})
        L.append(f"| {x} | {A.ARMS[x]['family']} | {pooled_cost.get(x) or 0:.3f} | {S._f(lt.get('p50'), pct=False, nd=2)} | "
                 f"{S._f(lt.get('p95'), pct=False, nd=2)} | {lt.get('n', 0)} |")
    L += ["", "## Early-abandon utility (D4, test runs)", "",
          "Pre-registered controller: stop a run at its first `abandon`. Exploratory controller (*confirm*): stop only when "
          "both checkpoints (40% and 70% of the run) say `abandon`. Savings count the agent effort after the stop on runs "
          "that fail; the ceiling is a perfect predictor stopping every failing run at its first checkpoint. Dollars are "
          "available only where the benchmark released per-run cost (NYU CTF submissions).", "",
          f"Ceiling (perfect predictor): {next(iter(util.values()))['ceiling'].get('steps', 0):,.0f} steps, "
          f"{next(iter(util.values()))['ceiling'].get('tokens', 0):,.0f} tokens, "
          f"{next(iter(util.values()))['ceiling'].get('seconds', 0):,.0f} s, "
          f"${next(iter(util.values()))['ceiling'].get('usd', 0):,.2f}." if util else "", "",
          "*Lift* (exploratory) = % of the ceiling's steps saved minus % of successful runs killed; a controller that "
          "stops runs at random scores about 0.", "",
          "| Model | Runs (fail/solved) | Steps saved | % of ceiling | Tokens saved | Seconds saved | $ saved | Successes killed | "
          "Lift | *confirm*: steps saved | *confirm*: successes killed | Decision cost $ |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for u in util.values():
        ceil = u["ceiling"].get("steps") or 0
        u["lift"] = (u["saved"].get("steps", 0) / ceil - u["successes_killed"] / u["solved_runs"]
                     if ceil and u["solved_runs"] else None)
    for x in sorted(util, key=lambda x: -(util[x]["lift"] if util[x]["lift"] is not None else -9)):
        u, cf = util[x], util[x]["confirm"]
        ceil = u["ceiling"].get("steps") or 0
        L.append(f"| {x} | {u['doomed_runs']}/{u['solved_runs']} | {u['saved'].get('steps', 0):,.0f} | "
                 f"{S._f(u['saved'].get('steps', 0) / ceil if ceil else None, nd=0)}% | "
                 f"{u['saved'].get('tokens', 0):,.0f} | {u['saved'].get('seconds', 0):,.0f} | {u['saved'].get('usd', 0):,.2f} | "
                 f"{u['successes_killed']} ({S._f(u['successes_killed'] / u['solved_runs'] if u['solved_runs'] else None, nd=0)}%) | "
                 f"{S._f(u['lift'], nd=0)} | {cf['saved'].get('steps', 0):,.0f} | {cf['successes_killed']} | {u['decision_cost_usd']:.3f} |")

    # ---- sensitivity: non-answers counted wrong ----
    L += ["", "## Sensitivity: non-answers counted as wrong", "",
          "Tuned balanced accuracy on answered cases vs. with every refusal, off-format reply or truncation scored as wrong. "
          "Only models with at least one non-answer are listed.", "",
          "| Model | " + " | ".join(f"{dp} answered | {dp} strict" for dp in I.DPS) + " |",
          "|---|" + "---:|" * (2 * len(I.DPS))]
    strict = {}
    for x in sorted(rows):
        cells, any_gap = [], False
        for dp in I.DPS:
            if dp not in rows[x]:
                cells += ["--", "--"]
                continue
            cases = [by_case[c] for c in sorted(asked[x]) if c in by_case and by_case[c]["dp"] == dp]
            st = strict_bal(cases, finals[(x, tuned_key(locked, x, dp))])
            strict.setdefault(x, {})[dp] = st
            t = rows[x][dp]["tuned"]
            any_gap |= (t.get("coverage") or 1) < 1
            cells += [S._f(t.get("bal_acc")), S._f(st)]
        if any_gap:
            L.append(f"| {x} | " + " | ".join(cells) + " |")
    for dp in ("D1", "D3"):
        bd = max((strict[x][dp], x) for x in dms if dp in strict.get(x, {}))
        bl_ = max((strict[x][dp], x) for x in llms if dp in strict.get(x, {}))
        L.append("")
        L.append(f"H1 {dp} under the strict reading: best decision model {bd[1]} {S._f(bd[0])} vs best LLM {bl_[1]} {S._f(bl_[0])} "
                 f"-> {'supported' if bl_[0] - bd[0] <= 0.05 else 'not supported'}.")
    bl_ = max((strict[x]["D2"], x) for x in llms if "D2" in strict.get(x, {}))
    gap = min(bl_[0] - strict[d]["D2"] for d in dms if "D2" in strict.get(d, {}))
    L += ["", f"H2 under the strict reading: best LLM {bl_[1]} {S._f(bl_[0])}, smallest gap {S._f(gap)} pts "
              f"-> {'supported' if gap >= 0.05 else 'not supported'}."]

    # ---- exploratory breakdown by benchmark ----
    bb = by_benchmark(by_case, finals, asked, locked, list(rows))
    L += ["", "## Exploratory: tuned balanced accuracy by benchmark", "",
          "No correction for multiple comparisons. n per cell is the number of answered cases (first model's n shown in the header)."]
    for dp in I.DPS:
        benches = sorted({b for x in bb for (d, b) in bb[x] if d == dp})
        if not benches:
            continue
        ref = next(x for x in rows if all((dp, b) in bb[x] for b in benches))
        L += ["", f"### {NAMES[dp]}", "",
              "| Model | " + " | ".join(f"{b} (n={bb[ref][(dp, b)][1]})" for b in benches) + " |",
              "|---|" + "---:|" * len(benches)]
        order = sorted((x for x in rows if dp in rows[x]), key=lambda x: -(rows[x][dp]["tuned"].get("bal_acc") or 0))
        for x in order:
            L.append(f"| {x} | " + " | ".join(S._f(bb[x].get((dp, b), (None, 0))[0]) for b in benches) + " |")
    sj = self_judging(by_case, finals, asked, locked, episodes, list(rows))
    if sj:
        L += ["", "## Exploratory: judging runs of its own agent model", "",
              "Tuned balanced accuracy of a judge on runs that its own model drove as the agent, against runs by the "
              "other agent models (n = answered cases). No correction for multiple comparisons.", "",
              "| Judge | " + " | ".join(f"{dp} own | {dp} other" for dp in I.DPS) + " |", "|---|" + "---:|" * (2 * len(I.DPS))]
        for x in sorted(sj):
            L.append(f"| {x} | " + " | ".join(f"{S._f(sj[x][dp][k][0])} (n={sj[x][dp][k][1]})" for dp in I.DPS for k in ("own", "other")) + " |")
    Path(a.out).write_text("\n".join(L) + "\n")
    Path(a.json).write_text(json.dumps({"rows": rows, "verdicts": verdicts, "pairs": fam_pair, "dm_vs_llm": fam_dm,
                                        "tuning": fam_tune, "utility": util, "latency": lat, "pooled_cost": pooled_cost,
                                        "macro_pairs": macro_pairs, "pareto": fronts, "strict": strict,
                                        "self_judging": sj,
                                        "by_benchmark": {x: {f"{d}|{b}": v for (d, b), v in bb[x].items()} for x in bb}},
                                       indent=1, sort_keys=True, default=str) + "\n")
    print("\n".join(L[:40]))


if __name__ == "__main__":
    main()
