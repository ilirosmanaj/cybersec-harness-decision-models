"""Decision-model probabilities, cascades, test-retest and non-answers in study v2.1 (exploratory).

POST HOC: written on 2026-12-17 for the IEEE Access revision, after the results. Not registered;
no verdict uses it. The registered results are in RESULTS.md / results.json and the registered
cascade in CASCADE.md / cascade.json; nothing here changes them. Every number comes from the stored
records, the instance file, locked-configs.json, cascade.json and results.json; no network calls.
Deterministic: every interval is a task-clustered bootstrap with the registered 2,000 resamples and
seed 21031 (results21.DRAWS / results21.SEED).

A. Calibration and discrimination of the decision models' probabilities (test split, locked config):
   AUROC of P(positive option), Brier score, Brier score of the constant test-prevalence predictor,
   ECE (10 equal-width bins), reliability bins, task-clustered 95% intervals for AUROC, Brier and
   ECE; the share of probabilities exactly 0 or 1 and at most 0.001 or at least 0.999; the share of
   cases whose API label is the argmax of the probabilities. D4 pooled over its scored
   (benchmark, checkpoint) strata and as the mean over strata. Comparator: GPT-4o's label
   probability from its first-token log-probabilities (read as v2.abandon.confidence reads them), on
   every label-mode configuration stored for the test split.
B. Operating point (D1-D4, reported for D1 and D3): false-negative rate, false-positive rate and BA at
   the API's own label, and at a threshold on P(positive) chosen on dev (maximum dev BA under the
   locked configuration; ties to the threshold closest to 0.5), applied unchanged to test.
C. Cascades (from cascade.json and v2.cascade, re-derived from the records and asserted equal):
   1. every stored curve point -> cascade_curves.csv;
   2. pairings whose dev-chosen tau escalates 0% / >= 99% of test cases;
   3. the "closed gap" count exactly as in the paper (pipeline/stage4/analyses/cascade_paired.py),
      then without pairings that escalate >= 99% of cases (those are the LLM alone);
   4. closures expected with no real benefit: under H0 "the cascade equals the decision model", the
      criterion "cascade - DM 95% lower bound > 0" is a one-sided 2.5% test, so at most 0.025 x m
      false passes are expected among the m gap pairings with any escalation; and the closures
      recounted with the cascade-vs-DM paired bootstrap p-values Holm-corrected within each decision;
   5. the saturation cap: the largest share of cases any tau <= 1 can escalate (cases whose
      probability for their own answer is below 1, plus non-answers);
   6. expected end-to-end latency at the dev tau: DM p50 + escalated share x LLM p50 (latency-2,
      single-stream, as in results.json);
   7. a fixed-budget rule (exploratory): tau chosen on dev to escalate about 10% and 20% of cases;
   8. notable intermediate points of the stored test curves (chosen on test, so optimistic).
D. Test-retest: label agreement and Cohen's kappa between the re-asked latency runs (``latency``,
   ``latency-2``) and the main test run, same case and configuration, and between the two latency runs.
E. Non-answers and parsing: test non-answers under the locked configuration split into refusal,
   truncated, empty, rejected label and transport/missing; the output-token caps actually sent; a
   lenient re-parse (DeepSeek V4 Flash's ``reasoning`` field when its content is empty; Claude label
   outputs whose first line is a label) and what it changes in BA, H1, H2, H5 and the 156-comparison
   Holm family.

    cd code && python3 -m v2.revision21_dm

Writes paper/experiments/v2.1/revision/{dm.json, DM.md, reliability_bins.csv, cascade_curves.csv}.
"""

import csv
import json
import math
import random
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path

from v2 import arms as A
from v2 import cascade as C
from v2 import compare as K
from v2 import instances as I
from v2 import prices as PR
from v2 import prompts as P
from v2 import records as R
from v2 import results21 as X
from v2 import schema
from v2 import score as S
from v2 import textfree as TF

OUT = schema.STUDY / "revision"
PRIVATE = TF.PRIVATE / schema.STUDY.relative_to(schema.ROOT) / "records"
DEFAULT = X.DEFAULT
POS = {dp: P.LABELS[dp][0] for dp in I.DPS}
DEV_PHASES = ("tune", "tune-reason")
NOTE = ("Post hoc: written on 2026-12-17 for the IEEE Access revision, after the results. Not registered; "
        "no verdict uses it.")
BUDGETS = (0.10, 0.20)
MARGINS = (0.01, 0.03)
PAPER_CASCADE = ("pipeline/stage4/analyses/cascade_paired.py (criteria fixed before its first run): a gap exists "
                 "when LLM alone minus DM alone has a 95% lower bound > 0; the cascade closes it when, in addition, "
                 "cascade minus DM alone has a 95% lower bound > 0 and cascade minus LLM alone a 90% lower bound "
                 "above -margin (1 point; 3 points also reported)")


# ---- loading ----------------------------------------------------------------------------------------


def _choice(body):
    if isinstance(body, dict) and isinstance(body.get("choices"), list) and body["choices"] \
            and isinstance(body["choices"][0], dict):
        return body["choices"][0]
    return None


def slim(rec, prices):
    """The fields these analyses read, so that every phase fits in memory."""
    p = rec["parsed"]
    resp = rec.get("response") or {}
    ch = _choice(resp.get("body"))
    msg = (ch or {}).get("message")
    msg = msg if isinstance(msg, dict) else {}
    lc = PR.list_cost(rec, prices) if rec.get("usage") else None
    s = {"arm": rec["arm"], "case_id": rec["case_id"], "dp": rec["dp"], "benchmark": rec["benchmark"],
         "split": rec["split"], "ck": R.config_key(rec["config"]), "output": rec["config"].get("output"),
         "record_id": rec.get("record_id"), "attempt": rec.get("attempt"), "t_start": rec.get("t_start"),
         "latency_s": rec.get("latency_s"), "status": resp.get("status"),
         "parsed": {"class": p["class"], "label": p["label"], "probabilities": p.get("probabilities")},
         # as v2.cascade.load: list price from usage, else the provider's cost, else 0
         "cost": lc if lc is not None else (rec.get("cost_usd") or 0.0),
         "finish": ch.get("finish_reason") if ch else None}
    if p["class"] != "ok":
        u = rec.get("usage") or {}
        s.update({"text": p.get("text"), "content": msg.get("content"), "reasoning": msg.get("reasoning"),
                  "completion_tokens": u.get("completion_tokens", u.get("output_tokens")),
                  "reasoning_tokens": (u.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                  "error": rec.get("error")})
        body = resp.get("body")
        if isinstance(body, dict) and "answers" in body:
            ans = body["answers"]
            a0 = ans[0] if isinstance(ans, list) and ans else (ans.get("q") if isinstance(ans, dict) else None)
            s["answer_type"] = a0.get("type") if isinstance(a0, dict) else None
    if rec["arm"] == "gpt-4o" and s["output"] == "label" and p["class"] == "ok" and ch:
        # exactly as v2.abandon.confidence: recomputed from the stored first-token log-probabilities
        s["lp"] = A._logprob_probs(ch, P.LABELS[rec["dp"]])
    return s


def load(phases, keep=lambda arm, ck: True, root=R.ROOT, caps=None):
    """-> fin {(arm, config): {case: slim final record}}, cost {(arm, config, case): every attempt},
    asked {arm: set(case)} (any configuration). The final record is the highest records.order."""
    prices = json.loads((schema.STUDY / "prices-v2.1.json").read_text())["models"]
    fin, cost, asked = defaultdict(dict), defaultdict(float), defaultdict(set)
    for ph in phases:
        for rec in R.iter_records(ph, root=root):
            arm, ck = rec["arm"], R.config_key(rec["config"])
            asked[arm].add(rec["case_id"])
            if caps is not None:
                body = (rec.get("request") or {}).get("body") or {}
                if not TF.is_textfree(body):
                    for fld in ("max_tokens", "max_completion_tokens"):
                        if fld in body:
                            caps[(arm, rec["config"].get("output"), fld, body[fld])] += 1
            if not keep(arm, ck):
                continue
            s = slim(rec, prices)
            cost[(arm, ck, rec["case_id"])] += s["cost"]
            old = fin[(arm, ck)].get(rec["case_id"])
            if old is None or R.order(s) >= R.order(old):
                fin[(arm, ck)][rec["case_id"]] = s
    return fin, cost, asked


# ---- statistics -------------------------------------------------------------------------------------


def auroc(ps, ys):
    """Mann-Whitney AUROC with mid-ranks for ties; None without both classes."""
    npos = sum(ys)
    nneg = len(ys) - npos
    if not npos or not nneg:
        return None
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    rank_pos, i = 0.0, 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and ps[order[j + 1]] == ps[order[i]]:
            j += 1
        r = (i + j) / 2 + 1
        rank_pos += r * sum(ys[order[k]] for k in range(i, j + 1))
        i = j + 1
    return (rank_pos - npos * (npos + 1) / 2) / (npos * nneg)


def brier(ps, ys):
    return statistics.fmean((p - y) ** 2 for p, y in zip(ps, ys)) if ps else None


def ece_bins(ps, ys, bins=10):
    """(ECE, [(bin, n, mean predicted, observed frequency)]) with equal-width bins; p = 1 goes in the top bin."""
    b = defaultdict(list)
    for p, y in zip(ps, ys):
        b[min(int(p * bins), bins - 1)].append((p, y))
    n, e, rel = len(ps), 0.0, []
    for k in range(bins):
        v = b.get(k)
        if not v:
            continue
        mp, my = statistics.fmean(p for p, _ in v), statistics.fmean(y for _, y in v)
        e += abs(mp - my) * len(v) / n
        rel.append((k, len(v), mp, my))
    return (e if n else None), rel


def cal_stats(rows):
    """rows [(task, stratum, y, p)] -> pooled and (with several strata) stratum-mean metrics."""
    ps, ys = [r[3] for r in rows], [int(r[2]) for r in rows]
    out = {"auroc": auroc(ps, ys), "brier": brier(ps, ys), "ece": ece_bins(ps, ys)[0]}
    by = defaultdict(list)
    for r in rows:
        by[r[1]].append(r)
    if len(by) > 1:
        au, br, base, ec = [], [], [], []
        for st in sorted(by, key=str):
            sp, sy = [r[3] for r in by[st]], [int(r[2]) for r in by[st]]
            a = auroc(sp, sy)
            if a is None:
                continue  # as X.ba: a stratum without both classes is left out
            au.append(a)
            br.append(brier(sp, sy))
            prev = statistics.fmean(sy)
            base.append(prev * (1 - prev))
            ec.append(ece_bins(sp, sy)[0])
        out.update({"auroc_macro": statistics.fmean(au) if au else None, "brier_macro": statistics.fmean(br) if br else None,
                    "brier_base_macro": statistics.fmean(base) if base else None, "ece_macro": statistics.fmean(ec) if ec else None})
    return out


def boot_stats(rows, stat):
    """The resamples of results21.boot (same clusters, same seed, same draws), several statistics per
    resample -> {name: [draws]} (None values dropped, as results21.boot drops them)."""
    cl = X._clusters(rows)
    rng = random.Random(X.SEED)
    out = defaultdict(list)
    for _ in range(X.DRAWS):
        v = stat([r for c in rng.choices(cl, k=len(cl)) for r in c])
        for k, x in v.items():
            if x is not None:
                out[k].append(x)
    return out


def _count_boot(rows, two):
    """Exactly results21.boot(rows, ba) (two=False, rows (task, stratum, y, p)) or results21.boot(rows,
    _diff) (two=True, rows (task, stratum, y, pa, pb)): the same resamples and the same arithmetic, from
    per-task counts so that it runs fast."""
    sid = {}
    for r in rows:
        sid.setdefault(r[1], len(sid))
    ns = len(sid)
    by = defaultdict(lambda: [0] * (6 * ns))  # per stratum: pos, tp_a, tp_b, neg, tn_a, tn_b
    for r in rows:
        v, o = by[r[0]], 6 * sid[r[1]]
        pa = r[3]
        pb = r[4] if two else r[3]
        if r[2]:
            v[o] += 1; v[o + 1] += pa; v[o + 2] += pb  # noqa: E702
        else:
            v[o + 3] += 1; v[o + 4] += not pa; v[o + 5] += not pb  # noqa: E702
    keys = sorted(by)
    vecs = [by[k] for k in keys]
    rng = random.Random(X.SEED)
    n, draws = len(keys), []
    for _ in range(X.DRAWS):
        tot = [sum(col) for col in zip(*[vecs[i] for i in rng.choices(range(n), k=n)])]
        va, vb = [], []
        for s in range(ns):
            c = tot[6 * s: 6 * s + 6]
            if c[0] and c[3]:
                va.append((c[1] / c[0] + c[4] / c[3]) / 2)
                vb.append((c[2] / c[0] + c[5] / c[3]) / 2)
        if va:
            draws.append(statistics.mean(va) - statistics.mean(vb) if two else statistics.mean(va))
    return draws


def fast_paired(rows):
    """results21.paired(rows), bit for bit (checked against it and against results.json at run time)."""
    if not rows:
        return None
    point = X._diff(rows)
    d = _count_boot(rows, True)
    if point is None or len(d) < X.DRAWS // 2:
        return None
    p = min(1.0, 2 * min(sum(x <= 0 for x in d), sum(x >= 0 for x in d)) / len(d))
    return {"n": len(rows), "tasks": len({r[0] for r in rows}), "diff": point, "ci95": X.interval(d, 0.95),
            "ci90": X.interval(d, 0.90), "p": p}


def ba_ci(rows):
    return X.interval(_count_boot(rows, False))


def rates(rows):
    """(FNR, FPR) pooled over strata; rows (task, stratum, y, pred)."""
    tp = sum(1 for r in rows if r[2] and r[3])
    fn = sum(1 for r in rows if r[2] and not r[3])
    fp = sum(1 for r in rows if not r[2] and r[3])
    tn = sum(1 for r in rows if not r[2] and not r[3])
    return (fn / (fn + tp) if fn + tp else None, fp / (fp + tn) if fp + tn else None)


def kappa(pairs):
    """Cohen's kappa for two binary raters; pairs [(a, b)] of bools."""
    n = len(pairs)
    if not n:
        return None
    po = sum(a == b for a, b in pairs) / n
    pa, pb = sum(a for a, _ in pairs) / n, sum(b for _, b in pairs) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return None if pe == 1 else (po - pe) / (1 - pe)


# ---- formatting -------------------------------------------------------------------------------------


def pt(x, nd=1, sign=False):
    return "--" if x is None else (f"{100 * x:+.{nd}f}" if sign else f"{100 * x:.{nd}f}")


def ci_pt(ci, sign=False):
    return "" if not ci or ci[0] is None else f"[{pt(ci[0], sign=sign)}, {pt(ci[1], sign=sign)}]"


def f3(x):
    return "--" if x is None else f"{x:.3f}"


def ci3(ci):
    return "" if not ci or ci[0] is None else f"[{ci[0]:.3f}, {ci[1]:.3f}]"


def pct(x, nd=1):
    return "--" if x is None else f"{100 * x:.{nd}f}%"


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"] + \
        ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]


# ---- A. calibration and discrimination --------------------------------------------------------------


def prob_rows(cases, fin, scored, probs_of):
    """[(task, stratum, y, P(positive), api label is positive)] over answered cases with a probability."""
    rows, answered, noprob = [], 0, 0
    for c in cases:
        st = X.stratum_of(c, scored)
        rec = fin.get(c["case_id"])
        if st is None or not rec or rec["parsed"]["class"] != "ok":
            continue
        answered += 1
        pr = probs_of(rec)
        if not pr:
            noprob += 1
            continue
        rows.append((c["task_id"], st, c["label"] == "yes", float(pr[POS[c["dp"]]]), rec["parsed"]["label"] == POS[c["dp"]]))
    return rows, answered, noprob


def calibration_cell(rows, dp):
    r4 = [r[:4] for r in rows]
    ps, ys = [r[3] for r in rows], [int(r[2]) for r in rows]
    prev = statistics.fmean(ys)
    point = cal_stats(r4)
    e, rel = ece_bins(ps, ys)
    draws = boot_stats(r4, cal_stats)
    out = {"n": len(rows), "tasks": len({r[0] for r in rows}), "prevalence": prev,
           "auroc": point["auroc"], "auroc_ci": X.interval(draws["auroc"]),
           "brier": point["brier"], "brier_ci": X.interval(draws["brier"]), "brier_base_rate": prev * (1 - prev),
           "ece": e, "ece_ci": X.interval(draws["ece"]),
           "share_exact_0_or_1": sum(p in (0.0, 1.0) for p in ps) / len(ps),
           "share_le_0.001_or_ge_0.999": sum(p <= 0.001 or p >= 0.999 for p in ps) / len(ps),
           "distinct_probabilities": len({round(p, 9) for p in ps}),
           "reliability": [{"bin": k, "lo": k / 10, "hi": (k + 1) / 10, "n": nb, "mean_predicted": mp, "observed": my}
                           for k, nb, mp, my in rel]}
    out["brier_skill"] = 1 - out["brier"] / out["brier_base_rate"] if out["brier_base_rate"] else None
    if dp == "D4":
        for k in ("auroc_macro", "brier_macro", "brier_base_macro", "ece_macro"):
            out[k] = point.get(k)
        for k in ("auroc_macro", "brier_macro", "ece_macro"):
            out[k + "_ci"] = X.interval(draws[k])
        out["strata"] = len({r[1] for r in rows})
    return out


def label_argmax(fin, cases, scored):
    """Share of answered cases whose API label is the argmax of its probabilities (ties reported)."""
    n = same = ties = 0
    for c in cases:
        rec = fin.get(c["case_id"])
        if X.stratum_of(c, scored) is None or not rec or rec["parsed"]["class"] != "ok" or not rec["parsed"]["probabilities"]:
            continue
        pr = rec["parsed"]["probabilities"]
        top = max(pr.values())
        arg = [k for k, v in pr.items() if v == top]
        n += 1
        ties += len(arg) > 1
        same += rec["parsed"]["label"] in arg
    return {"n": n, "label_is_argmax": same, "share": same / n if n else None, "ties": ties}


def analysis_a(ctx):
    res, csv_rows = {}, []
    for dm in ctx["dms"]:
        for dp in I.DPS:
            ck = X.locked_key(ctx["locked"], dm, dp)
            cases = ctx["test_by_dp"][dp]
            rows, answered, noprob = prob_rows(cases, ctx["fin"][(dm, ck)], ctx["scored"], lambda r: r["parsed"]["probabilities"])
            cell = calibration_cell(rows, dp)
            cell.update({"config": ck, "answered": answered, "no_probabilities": noprob,
                         "argmax": label_argmax(ctx["fin"][(dm, ck)], cases, ctx["scored"])})
            res[f"{dm}|{dp}"] = cell
            for b in cell["reliability"]:
                csv_rows.append({"model": dm, "family": "decision", "decision": dp, "config": ck, "probability": "api",
                                 **{k: b[k] for k in ("bin", "lo", "hi", "n", "mean_predicted", "observed")}})
    # comparator: GPT-4o's first-token label probability, every label-mode configuration it has on test
    g = {}
    for dp in I.DPS:
        cks = sorted({X.locked_key(ctx["locked"], "gpt-4o", dp), DEFAULT})
        for ck in cks:
            if ck.split("|")[2] != "label":
                continue
            fin = ctx["fin"].get(("gpt-4o", ck), {})
            rows, answered, noprob = prob_rows(ctx["test_by_dp"][dp], fin, ctx["scored"], lambda r: r.get("lp"))
            if not rows:
                continue
            cell = calibration_cell(rows, dp)
            role = "locked" if ck == X.locked_key(ctx["locked"], "gpt-4o", dp) else "default"
            # missing log-probabilities (the other label's first token outside the top 5) imputed at the
            # chosen label's extreme, as the review probe B3 did
            imp = []
            for c in ctx["test_by_dp"][dp]:
                rec = fin.get(c["case_id"])
                if X.stratum_of(c, ctx["scored"]) is None or not rec or rec["parsed"]["class"] != "ok":
                    continue
                p = rec.get("lp")
                q = float(p[POS[dp]]) if p else (1.0 if rec["parsed"]["label"] == POS[dp] else 0.0)
                imp.append((q, int(c["label"] == "yes")))
            cell.update({"config": ck, "config_role": role + (" (= locked)" if ck == X.locked_key(ctx["locked"], "gpt-4o", dp) and ck == DEFAULT else ""),
                         "answered": answered, "no_probabilities": noprob,
                         "auroc_imputed_missing": auroc([q for q, _ in imp], [y for _, y in imp]), "n_imputed": len(imp)})
            g[f"{dp}|{ck}"] = cell
            for b in cell["reliability"]:
                csv_rows.append({"model": "gpt-4o", "family": "llm", "decision": dp, "config": ck, "probability": "first-token logprob",
                                 **{k: b[k] for k in ("bin", "lo", "hi", "n", "mean_predicted", "observed")}})
    return {"decision_models": res, "gpt-4o": g}, csv_rows


# ---- B. operating point -----------------------------------------------------------------------------


def pick_threshold(rows):
    """rows (task, stratum, y, p): threshold on p (predict positive when p >= t) with the highest BA;
    candidates 0.5, midpoints between distinct values and both extremes; ties -> closest to 0.5,
    then the lower threshold."""
    vals = sorted({r[3] for r in rows})
    cands = sorted({0.5, vals[0] - 1e-9, vals[-1] + 1e-9} | {(a + b) / 2 for a, b in zip(vals, vals[1:])})
    best = None
    for t in cands:
        b = X.ba([(r[0], r[1], r[2], r[3] >= t) for r in rows])
        if b is None:
            continue
        key = (b, -abs(t - 0.5), -t)
        if best is None or key > best[0]:
            best = (key, t, b)
    return best[1], best[2]


def analysis_b(ctx):
    out = {}
    for dm in ctx["dms"]:
        for dp in I.DPS:
            ck = X.locked_key(ctx["locked"], dm, dp)
            rows, _, _ = prob_rows(ctx["test_by_dp"][dp], ctx["fin"][(dm, ck)], ctx["scored"], lambda r: r["parsed"]["probabilities"])
            drows, _, _ = prob_rows(ctx["dev_by_dp"][dp], ctx["dev_fin"].get((dm, ck), {}), ctx["dev_scored"],
                                    lambda r: r["parsed"]["probabilities"])
            t, dev_ba = pick_threshold([r[:4] for r in drows])
            api = [(r[0], r[1], r[2], r[4]) for r in rows]
            thr = [(r[0], r[1], r[2], r[3] >= t) for r in rows]
            half = [(r[0], r[1], r[2], r[3] >= 0.5) for r in rows]
            d = fast_paired([(r[0], r[1], r[2], r[3] >= t, r[4]) for r in rows])
            fa, pa_ = rates(api)
            ft, pt_ = rates(thr)
            out[f"{dm}|{dp}"] = {
                "config": ck, "n_test": len(rows), "n_dev": len(drows),
                "dev_ba_api_label": X.ba([(r[0], r[1], r[2], r[4]) for r in drows]), "dev_threshold": t, "dev_ba_at_threshold": dev_ba,
                "api_label": {"ba": X.ba(api), "ba_ci": ba_ci(api), "fnr": fa, "fpr": pa_},
                "threshold_0.5": {"ba": X.ba(half), "fnr": rates(half)[0], "fpr": rates(half)[1]},
                "dev_threshold_on_test": {"ba": X.ba(thr), "ba_ci": ba_ci(thr), "fnr": ft, "fpr": pt_},
                "threshold_minus_api": d}
    return out


# ---- C. cascades ------------------------------------------------------------------------------------


def cascade_data(fin, cost, locked, arms):
    """{(arm, case): (final record, cost of every attempt)} under each arm's locked config, as v2.cascade.load."""
    data = {}
    for arm in arms:
        for dp in I.DPS:
            ck = X.locked_key(locked, arm, dp)
            for cid, s in fin.get((arm, ck), {}).items():
                if s["dp"] == dp:
                    data[(arm, cid)] = (s, cost[(arm, ck, cid)])
    return data


def budget_tau(dev_rows, target):
    """tau (never above 1, so a case the DM is certain of is never escalated) whose dev escalation share
    is closest to target; ties -> the smaller tau."""
    cands = [0.0] + [t for t in C.taus(dev_rows) if t <= 1.0]
    best = None
    for t in cands:
        e = C.at(dev_rows, t)["escalated"]
        key = (abs(e - target), t)
        if best is None or key < best[0]:
            best = (key, t, e)
    return best[1], best[2]


def analysis_c(ctx):
    cas = json.loads((schema.STUDY / "cascade.json").read_text())
    lat = ctx["results"]["latency"]
    out = {"curves_csv": "cascade_curves.csv", "pairings": {}, "per_decision": {}, "saturation_cap": {},
           "reproduced": 0, "notable_curve_points": {}}
    csv_rows = []
    dev_data = cascade_data(ctx["dev_fin"], ctx["dev_cost"], ctx["locked"], ctx["dms"] + ctx["llms"])
    test_data = cascade_data(ctx["fin"], ctx["cost"], ctx["locked"], ctx["dms"] + ctx["llms"])
    for key in sorted(cas, key=lambda k: (k.split("|")[0], ctx["dms"].index(k.split("|")[1]), ctx["llms"].index(k.split("|")[2]))):
        dp, dm, llm = key.split("|")
        v = cas[key]
        for i, p in enumerate(v["curve"]):
            csv_rows.append({"decision": dp, "dm": dm, "llm": llm, "point": i, "tau": repr(p["tau"]), "escalated": p["escalated"],
                             "bal_acc": p["bal_acc"], "cost_per_1k": p["cost_per_1k"], "dev_tau": repr(v["tau"]),
                             "dm_alone_bal_acc": v["dm_alone"]["bal_acc"], "llm_alone_bal_acc": v["llm_alone"]["bal_acc"]})
        dr = C.rows_for(dm, llm, dp, ctx["dev_by_dp"][dp], dev_data)
        tr = C.rows_for(dm, llm, dp, ctx["test_by_dp"][dp], test_data)
        tau, _ = C.choose_tau(dr)
        r = C.at(tr, tau)
        # re-derived from the records, then checked against the registered cascade.json
        assert tau == v["tau"] and len(tr) == v["n_test"] and len(dr) == v["n_dev"], key
        assert abs(r["bal_acc"] - v["bal_acc"]) < 1e-12 and abs(r["escalated"] - v["escalated"]) < 1e-12, key
        out["reproduced"] += 1
        casc = [(t, st, y, lp if conf < tau else dpred) for t, st, y, dpred, conf, lp, _, _ in tr]
        a = fast_paired([(t, st, y, cp, rr[3]) for (t, st, y, cp), rr in zip(casc, tr)])
        b = fast_paired([(t, st, y, cp, rr[5]) for (t, st, y, cp), rr in zip(casc, tr)])
        g = fast_paired([(rr[0], rr[1], rr[2], rr[5], rr[3]) for rr in tr])
        rec = {"tau": tau, "n_test": len(tr), "escalated": v["escalated"], "bal_acc": v["bal_acc"],
               "dm_alone": v["dm_alone"]["bal_acc"], "llm_alone": v["llm_alone"]["bal_acc"],
               "cost_per_1k": v["cost_per_1k"], "llm_alone_cost_per_1k": v["llm_alone"]["cost_per_1k"],
               "cascade_minus_dm": a, "cascade_minus_llm": b, "llm_minus_dm": g,
               "gap_exists": bool(g and g["ci95"][0] is not None and g["ci95"][0] > 0),
               "escalates_all": v["escalated"] >= 0.99, "escalates_none": v["escalated"] == 0.0,
               "saturation_cap": C.at(tr, 1.0)["escalated"]}
        for m in MARGINS:
            rec[f"closed_{round(100 * m)}"] = bool(rec["gap_exists"] and a["ci95"][0] > 0 and b["ci90"][0] > -m)
            rec[f"noninferior_{round(100 * m)}"] = bool(b["ci90"][0] > -m)
        # expected latency (single-stream p50s from latency-2, as results.json)
        if dm in lat and llm in lat:
            rec["latency"] = {"dm_p50": lat[dm]["p50"], "llm_p50": lat[llm]["p50"],
                              "expected_s": lat[dm]["p50"] + v["escalated"] * lat[llm]["p50"]}
            rec["latency"]["ratio_to_llm_alone"] = rec["latency"]["expected_s"] / lat[llm]["p50"]
        # fixed budgets (exploratory)
        rec["budget"] = {}
        for bud in BUDGETS:
            t, e_dev = budget_tau(dr, bud)
            rt = C.at(tr, t)
            rec["budget"][str(bud)] = {"tau": t, "dev_escalated": e_dev, "test_escalated": rt["escalated"],
                                       "test_bal_acc": rt["bal_acc"], "test_cost_per_1k": rt["cost_per_1k"],
                                       "gain_vs_dm": rt["bal_acc"] - v["dm_alone"]["bal_acc"],
                                       "diff_vs_llm": rt["bal_acc"] - v["llm_alone"]["bal_acc"]}
        # stored test curve: best point at <= 10% / <= 20% escalation (chosen on test: optimistic)
        best = {}
        for lim in BUDGETS:
            pts = [p for p in v["curve"] if p["escalated"] <= lim + 1e-12 and p["bal_acc"] is not None]
            if pts:
                p = max(pts, key=lambda p: (p["bal_acc"], -p["escalated"]))
                best[str(lim)] = {**p, "diff_vs_llm": p["bal_acc"] - v["llm_alone"]["bal_acc"],
                                  "gain_vs_dm": p["bal_acc"] - v["dm_alone"]["bal_acc"]}
        rec["curve_best_at_most"] = best
        out["pairings"][key] = rec
    # per decision: counts, Holm
    for dp in I.DPS:
        ks = [k for k in out["pairings"] if k.startswith(dp + "|")]
        adj = K.holm({k: out["pairings"][k]["cascade_minus_dm"]["p"] for k in ks})
        for k in ks:
            out["pairings"][k]["cascade_minus_dm"]["p_holm"] = adj[k]
            rr = out["pairings"][k]
            for m in MARGINS:
                rr[f"closed_{round(100 * m)}_holm"] = bool(rr["gap_exists"] and rr["cascade_minus_dm"]["diff"] > 0 and adj[k] < 0.05
                                                           and rr["cascade_minus_llm"]["ci90"][0] > -m)
        vs = [out["pairings"][k] for k in ks]
        m_any = [x for x in vs if x["gap_exists"] and x["escalated"] > 0]
        pd = {"pairings": len(vs), "gap_exists": sum(x["gap_exists"] for x in vs),
              "dev_tau_escalates_none": sum(x["escalates_none"] for x in vs),
              "dev_tau_escalates_ge_99pct": sum(x["escalates_all"] for x in vs),
              "median_escalated": statistics.median(x["escalated"] for x in vs),
              "gap_pairings_with_escalation": len(m_any),
              "expected_false_cascade_gt_dm_bound": 0.025 * len(m_any),
              "cascade_gt_dm_95": sum(x["cascade_minus_dm"]["ci95"][0] > 0 for x in vs),
              "cascade_gt_dm_holm": sum(x["cascade_minus_dm"]["diff"] > 0 and x["cascade_minus_dm"]["p_holm"] < 0.05 for x in vs),
              "by_dm": {}}
        for m in MARGINS:
            t = round(100 * m)
            pd[f"closed_{t}"] = sum(x[f"closed_{t}"] for x in vs)
            pd[f"closed_{t}_excluding_ge_99pct"] = sum(x[f"closed_{t}"] and not x["escalates_all"] for x in vs)
            pd[f"closed_{t}_holm"] = sum(x[f"closed_{t}_holm"] for x in vs)
            pd[f"closed_{t}_holm_excluding_ge_99pct"] = sum(x[f"closed_{t}_holm"] and not x["escalates_all"] for x in vs)
            pd[f"closed_{t}_pairings"] = [k for k in ks if out["pairings"][k][f"closed_{t}"]]
        for dm in ctx["dms"]:
            dv = [out["pairings"][k] for k in ks if k.split("|")[1] == dm]
            lt = [x["latency"] for x in dv if "latency" in x]
            pd["by_dm"][dm] = {
                "pairings": len(dv), "escalates_none": sum(x["escalates_none"] for x in dv),
                "escalates_ge_99pct": sum(x["escalates_all"] for x in dv),
                "median_escalated": statistics.median(x["escalated"] for x in dv),
                "latency_expected_median_s": statistics.median(x["expected_s"] for x in lt) if lt else None,
                "latency_expected_range_s": [min(x["expected_s"] for x in lt), max(x["expected_s"] for x in lt)] if lt else None,
                "latency_llm_alone_median_s": statistics.median(x["llm_p50"] for x in lt) if lt else None,
                "latency_ratio_median": statistics.median(x["ratio_to_llm_alone"] for x in lt) if lt else None,
                "budget": {str(bud): {
                    "median_dev_escalated": statistics.median(x["budget"][str(bud)]["dev_escalated"] for x in dv),
                    "median_test_escalated": statistics.median(x["budget"][str(bud)]["test_escalated"] for x in dv),
                    "test_escalated_range": [min(x["budget"][str(bud)]["test_escalated"] for x in dv),
                                             max(x["budget"][str(bud)]["test_escalated"] for x in dv)],
                    "median_test_bal_acc": statistics.median(x["budget"][str(bud)]["test_bal_acc"] for x in dv),
                    "median_gain_vs_dm": statistics.median(x["budget"][str(bud)]["gain_vs_dm"] for x in dv),
                    "median_diff_vs_llm": statistics.median(x["budget"][str(bud)]["diff_vs_llm"] for x in dv),
                    "within_1pt_of_llm_point": sum(x["budget"][str(bud)]["diff_vs_llm"] >= -0.01 for x in dv)} for bud in BUDGETS}}
        out["per_decision"][dp] = pd
    # saturation cap per DM x decision, on all test (and dev) cases the DM answered under its locked config
    for dm in ctx["dms"]:
        for dp in I.DPS:
            ck = X.locked_key(ctx["locked"], dm, dp)
            res = {}
            for split, cases, fin in (("test", ctx["test_by_dp"][dp], ctx["fin"].get((dm, ck), {})),
                                      ("dev", ctx["dev_by_dp"][dp], ctx["dev_fin"].get((dm, ck), {}))):
                confs = []
                for c in cases:
                    rec = fin.get(c["case_id"])
                    if not rec:
                        continue
                    lab = rec["parsed"]["label"] if rec["parsed"]["class"] == "ok" else None
                    conf = (rec["parsed"]["probabilities"] or {}).get(lab) if lab else None
                    confs.append(-1.0 if conf is None else float(conf))
                res[split] = {"n": len(confs), "cap": sum(x < 1.0 for x in confs) / len(confs) if confs else None,
                              "share_conf_ge_0.999": sum(x >= 0.999 for x in confs) / len(confs) if confs else None}
            pcap = [out["pairings"][k]["saturation_cap"] for k in out["pairings"] if k.startswith(f"{dp}|{dm}|")]
            res["per_pairing_range"] = [min(pcap), max(pcap)] if pcap else None
            out["saturation_cap"][f"{dm}|{dp}"] = res
    # notable intermediate curve points: among pairings with a gap, the share of the gap that the best stored
    # test-curve point at <= 20% escalation recovers (chosen on test, so optimistic)
    for dp in I.DPS:
        cand = []
        for k, v in out["pairings"].items():
            b = v["curve_best_at_most"].get("0.2")
            if not k.startswith(dp + "|") or not v["gap_exists"] or not b:
                continue
            gap = v["llm_alone"] - v["dm_alone"]
            cand.append(((b["bal_acc"] - v["dm_alone"]) / gap, k, b))
        cand.sort(key=lambda x: (-x[0], x[1]))
        out["notable_curve_points"][dp] = [
            {"pairing": k, "tau": b["tau"], "escalated": b["escalated"], "bal_acc": b["bal_acc"], "share_of_gap_recovered": sh,
             "llm_alone": out["pairings"][k]["llm_alone"], "dm_alone": out["pairings"][k]["dm_alone"], "diff_vs_llm": b["diff_vs_llm"],
             "best_at_most_10pct": out["pairings"][k]["curve_best_at_most"].get("0.1"),
             "dev_tau_escalated": out["pairings"][k]["escalated"], "dev_tau_bal_acc": out["pairings"][k]["bal_acc"]}
            for sh, k, b in cand[:5]]
    jx = out["pairings"].get("D3|jev|gpt-6-sol")
    out["check_jev_sol_d3"] = [p for p in cas["D3|jev|gpt-6-sol"]["curve"] if abs(p["tau"] - 0.99) < 1e-9] if jx else None
    return out, csv_rows


# ---- D. test-retest ---------------------------------------------------------------------------------


def analysis_d(ctx):
    lat = {ph: load([ph])[0] for ph in ("latency", "latency-2")}
    out = {}
    arms = sorted({a for ph in lat for (a, _) in lat[ph]})
    for arm in arms:
        res = {}
        for name, fa, fb in (("latency_vs_main", lat["latency"], ctx["fin"]), ("latency-2_vs_main", lat["latency-2"], ctx["fin"]),
                             ("latency_vs_latency-2", lat["latency"], lat["latency-2"])):
            pairs, n_cases, both_ok, dp_diff, cfgs, ident = [], 0, 0, [], set(), 0
            pos_of = {}
            for (a, ck), recs in fa.items():
                if a != arm:
                    continue
                other = fb.get((arm, ck), {})
                for cid, ra in recs.items():
                    rb = other.get(cid)
                    if rb is None:
                        continue
                    n_cases += 1
                    cfgs.add(ck)
                    if ra["parsed"]["class"] != "ok" or rb["parsed"]["class"] != "ok":
                        continue
                    both_ok += 1
                    pos = POS[ra["dp"]]
                    pairs.append((ra["parsed"]["label"] == pos, rb["parsed"]["label"] == pos))
                    pa, pb = ra["parsed"]["probabilities"], rb["parsed"]["probabilities"]
                    if A.ARMS[arm]["family"] == "decision" and pa and pb:
                        dp_diff.append(abs(pa[pos] - pb[pos]))
                        ident += pa[pos] == pb[pos]
                    pos_of[cid] = pos
            ok_a = sum(1 for (a, ck), recs in fa.items() if a == arm for r in recs.values() if r["parsed"]["class"] == "ok")
            res[name] = {"matched_cases": n_cases, "configs": len(cfgs), "both_answered": both_ok, "first_run_answered": ok_a,
                         "agreement": sum(x == y for x, y in pairs) / len(pairs) if pairs else None,
                         "kappa": kappa(pairs), "disagreements": sum(x != y for x, y in pairs)}
            if dp_diff:
                res[name].update({"mean_abs_prob_diff": statistics.fmean(dp_diff), "max_abs_prob_diff": max(dp_diff),
                                  "identical_probability_share": ident / len(dp_diff)})
        out[arm] = res
    meta = {ph: {"records": sum(len(v) for v in lat[ph].values()),
                 "answered": sum(1 for v in lat[ph].values() for r in v.values() if r["parsed"]["class"] == "ok")} for ph in lat}
    lost = sorted(a for a in arms if not any(r["parsed"]["class"] == "ok" for (x, _), v in lat["latency"].items() if x == a
                                             for r in v.values()))
    return {"models": out, "phases": meta, "lost_in_latency": lost}


# ---- E. non-answers and parsing ---------------------------------------------------------------------


def kind_of(rec):
    if rec is None:
        return "transport/missing"
    cls = rec["parsed"]["class"]
    if cls == "ok":
        return "ok"
    if cls == "refusal" or rec.get("answer_type") == "refusal":
        return "refusal"  # a decision API answer of type "refusal" is parsed as invalid-label by arms.parse_response
    if cls == "incomplete" or rec.get("finish") == "length":
        return "truncated"
    if cls == "invalid-label":
        t = rec.get("text")
        return "empty" if not (t if isinstance(t, str) else (t or {}).get("chars")) else "rejected label"
    return "transport/missing"  # http-*, transport-error, invalid-response


_LABEL_RE = {dp: re.compile("|".join(re.escape(x).replace("\\-", "[- ]") for x in sorted(P.LABELS[dp], key=len, reverse=True)), re.I)
             for dp in I.DPS}


def lenient(rec, private):
    """-> (rule, label) for a non-answer the lenient reading accepts, else None. Rules:
    deepseek answer-line: content empty, the reasoning field holds 'ANSWER: <label>' (the last one);
    deepseek last-mention: content empty, the last label word in the reasoning (longest label first);
    claude first-line: label-mode output whose first non-empty line is exactly a label."""
    if rec is None or rec["parsed"]["class"] != "invalid-label":
        return None
    labels = P.LABELS[rec["dp"]]
    if rec["arm"] == "deepseek-v4-flash" and not rec.get("text"):
        r = rec.get("reasoning")
        if TF.is_textfree(r):
            r = private.get(rec["record_id"])
        if not isinstance(r, str) or not r.strip():
            return None
        m = A._ANSWER.findall(r)
        lab = A._match_label(m[-1], labels) if m else None
        if lab:
            return ("answer-line", lab)
        hits = _LABEL_RE[rec["dp"]].findall(r)
        return ("last-mention", hits[-1].lower().replace(" ", "-")) if hits else None
    if rec["arm"] == "claude-opus-4.8" and rec["output"] == "label" and isinstance(rec.get("text"), str):
        lines = [ln for ln in rec["text"].splitlines() if ln.strip()]
        lab = A._match_label(lines[0], labels) if lines else None
        return ("first-line", lab) if lab else None
    return None


def with_lenient(fin, private, rules):
    """A copy of fin in which the non-answers that a rule in `rules` accepts become answers."""
    out, n = {}, Counter()
    for cid, rec in fin.items():
        lv = lenient(rec, private)
        if lv and lv[0] in rules:
            rec = dict(rec, parsed={"class": "ok", "label": lv[1], "probabilities": None})
            n[lv[0]] += 1
        out[cid] = rec
    return out, n


def private_reasoning(phases, arm):
    out = {}
    for ph in phases:
        for rec in R.iter_records(ph, arm, root=PRIVATE):
            ch = _choice((rec.get("response") or {}).get("body"))
            msg = (ch or {}).get("message") or {}
            if isinstance(msg, dict) and isinstance(msg.get("reasoning"), str):
                out[rec["record_id"]] = msg["reasoning"]
    return out


def analysis_e(ctx):
    locked, scored, by_case = ctx["locked"], ctx["scored"], ctx["by_case"]
    res = ctx["results"]
    out = {"breakdown": {}, "caps": {}, "lenient": {}, "decision_api_refusals_parsed_invalid": {}}
    # 1. breakdown, every model, locked config, test cases it was asked (as results21's n)
    for arm in ctx["dms"] + ctx["llms"]:
        row = {}
        for dp in I.DPS:
            ck = X.locked_key(locked, arm, dp)
            fin = ctx["fin"].get((arm, ck), {})
            cases = [by_case[c] for c in sorted(ctx["asked"][arm]) if by_case[c]["dp"] == dp]
            k = Counter(kind_of(fin.get(c["case_id"])) for c in cases)
            row[dp] = {"n": len(cases), **{x: k[x] for x in ("ok", "refusal", "truncated", "empty", "rejected label", "transport/missing")}}
            trunc = [fin[c["case_id"]] for c in cases if kind_of(fin.get(c["case_id"])) == "truncated"]
            row[dp]["truncated_completion_tokens_median"] = statistics.median(r["completion_tokens"] for r in trunc
                                                                              if r.get("completion_tokens") is not None) if trunc else None
            # check against results21 (answered_all counts every asked case, D4 strata included)
            assert row[dp]["ok"] == res["table"][arm][dp]["tuned"]["answered_all"], (arm, dp)
            row[dp]["config"] = ck
        tot = Counter()
        for dp in I.DPS:
            tot.update({x: row[dp][x] for x in ("n", "ok", "refusal", "truncated", "empty", "rejected label", "transport/missing")})
        row["total"] = dict(tot)
        out["breakdown"][arm] = row
        nref = sum(1 for dp in I.DPS for r in ctx["fin"].get((arm, X.locked_key(locked, arm, dp)), {}).values()
                   if r["split"] == "test" and r["parsed"]["class"] != "refusal" and r.get("answer_type") == "refusal")
        if nref:
            out["decision_api_refusals_parsed_invalid"][arm] = nref
    # 2. output-token caps actually sent (non-NYU requests; NYU requests are stored text-free)
    caps = defaultdict(dict)
    for (arm, output, fld, val), n in sorted(ctx["caps"].items()):
        caps[f"{arm}|{output}"][f"{fld}={val}"] = n
    expected, mismatch = {}, []
    for key, vals in caps.items():
        arm, output = key.split("|")
        _, body = A.build_request(arm, "i", {"a": "x", "b": "y"}, "s", output)
        exp = {f"{f}={body[f]}" for f in ("max_tokens", "max_completion_tokens") if f in body}
        expected[key] = sorted(exp)
        if set(vals) != exp:
            mismatch.append(key)
    out["caps"] = {"sent": dict(caps), "expected_from_code": expected, "mismatches": mismatch, "code": {"LABEL_MAX_TOKENS": A.LABEL_MAX_TOKENS, "REASON_MAX_TOKENS": A.REASON_MAX_TOKENS,
                   "rule": "arms.build_request: OpenAI chat sends max_completion_tokens (1024 label / 4096 reason); OpenRouter chat "
                           "sends max_tokens (1024 label, 2048 label for always-reasoning GLM 5.3 and gpt-oss-120b, 4096 reason). "
                           "Decision APIs take no token cap."}}
    # 3. lenient re-parse
    models = ("deepseek-v4-flash", "claude-opus-4.8")
    priv = {m: private_reasoning(("main",) + DEV_PHASES, m) for m in models}
    variants = {"lenient": {"answer-line", "first-line"}}
    fams = res["families"]["dm_vs_llm"]
    for vname, rules in variants.items():
        V = {"per_model": {}, "dev": {}, "best_changes": {}}
        lfin = dict(ctx["fin"])
        ldev = {}
        for m in models:
            for dp in I.DPS:
                ck = X.locked_key(locked, m, dp)
                base = ctx["fin"].get((m, ck), {})
                new, n = with_lenient(base, priv[m], rules)
                lfin[(m, ck)] = new
                cases = [by_case[c] for c in sorted(ctx["asked"][m]) if by_case[c]["dp"] == dp]
                rows_s, rows_l = X.rows_of(cases, base, scored), X.rows_of(cases, new, scored)
                rec_ok = []
                for c in cases:
                    lv = lenient(base.get(c["case_id"]), priv[m])
                    if lv and lv[0] in rules and X.stratum_of(c, scored) is not None:
                        rec_ok.append((lv[1] == POS[dp]) == (c["label"] == "yes"))
                strict_ba = X.ba(rows_s)
                assert abs(strict_ba - res["table"][m][dp]["tuned"]["bal_acc"]) < 1e-12, (m, dp)
                V["per_model"][f"{m}|{dp}"] = {"config": ck, "recovered": dict(n), "recovered_scored": len(rec_ok),
                                               "recovered_correct": sum(rec_ok), "answered_strict": len(rows_s), "answered_lenient": len(rows_l),
                                               "ba_registered": strict_ba, "ba_lenient": X.ba(rows_l), "ba_lenient_ci": ba_ci(rows_l),
                                               "change": X.ba(rows_l) - strict_ba}
                # dev BA of the locked config (what "best" is chosen on), strict and lenient
                dfin = ctx["dev_fin"].get((m, ck), {})
                dcases = [ctx["by_case_all"][c] for c in sorted(dfin) if ctx["by_case_all"][c]["dp"] == dp]
                dstrict = S.metrics(dcases, dfin, {})["bal_acc"]
                assert abs(dstrict - res["dev"][m][dp]) < 1e-12, (m, dp, "dev")
                dnew, dn = with_lenient(dfin, priv[m], rules)
                ldev[(m, dp)] = S.metrics(dcases, dnew, {})["bal_acc"]
                V["dev"][f"{m}|{dp}"] = {"registered": dstrict, "lenient": ldev[(m, dp)], "recovered": dict(dn)}
        # does "best" (highest dev BA among LLMs, ties -> later name, as results21.best) change?
        newbest = {}
        for dp in I.DPS:
            cands = []
            for a in ctx["llms"]:
                if res["table"][a]["subsampled"] or dp not in res["dev"].get(a, {}):
                    continue
                cands.append((ldev.get((a, dp), res["dev"][a][dp]), a))
            newbest[dp] = max(cands)[1]
            V["best_changes"][dp] = {"registered": res["best"][dp]["llm"], "lenient": newbest[dp]}

        def pair(a, b, dp, fins):
            cases = [by_case[c] for c in sorted(ctx["asked"][a] & ctx["asked"][b]) if by_case[c]["dp"] == dp]
            return fast_paired(X.paired_rows(cases, fins[(a, X.locked_key(locked, a, dp))], fins[(b, X.locked_key(locked, b, dp))], scored))

        # H1 (D1, D3) and H2 (D2): best LLM - DM
        h = {}
        for dp in ("D1", "D3"):
            bd = res["best"][dp]["dm"]
            reg = res["evidence"]["H1"][dp]
            h[f"H1|{dp}"] = {"best_llm_registered": reg["best_llm"], "registered": {k: reg[k] for k in ("diff", "ci95")},
                             "same_best_lenient_parse": pair(reg["best_llm"], bd, dp, lfin),
                             "best_llm_lenient": newbest[dp], "lenient_best": pair(newbest[dp], bd, dp, lfin)}
        for d in ctx["dms"]:
            reg = res["evidence"]["H2"][d]
            h[f"H2|{d}"] = {"best_llm_registered": res["best"]["D2"]["llm"], "registered": {k: reg[k] for k in ("diff", "ci95")},
                            "same_best_lenient_parse": pair(res["best"]["D2"]["llm"], d, "D2", lfin),
                            "best_llm_lenient": newbest["D2"], "lenient_best": pair(newbest["D2"], d, "D2", lfin)}
        V["hypotheses"] = h
        V["verdicts"] = {
            "H1_registered": res["verdicts"]["H1"],
            "H1_lenient": all(v["lenient_best"]["ci95"][1] < X.MARGIN_H1 for k, v in h.items() if k.startswith("H1")),
            "H2_registered": res["verdicts"]["H2"],
            "H2_lenient": all(v["lenient_best"]["ci95"][0] >= X.MARGIN_H2 for k, v in h.items() if k.startswith("H2")),
            "H5": "unchanged: its pairs (OpenAI Decisions vs GPT-6 Luna, Decision-1 vs Qwen 3.5 9B) involve neither model"}
        # Holm family: the 24 comparisons that involve the two models are recomputed; the other 132 kept
        ps, changed = {k: v["p"] for k, v in fams.items()}, {}
        for k in fams:
            dp, d, l = k.split("|")
            if l not in models:
                continue
            strict = pair(d, l, dp, ctx["fin"])
            assert strict["p"] == fams[k]["p"] and abs(strict["diff"] - fams[k]["diff"]) < 1e-12, k
            new = pair(d, l, dp, lfin)
            ps[k] = new["p"]
            changed[k] = {"registered": {"diff": fams[k]["diff"], "ci95": fams[k]["ci95"], "p": fams[k]["p"], "p_holm": fams[k]["p_holm"]},
                          "lenient": new}
        adj = K.holm(ps)
        for k in changed:
            changed[k]["lenient"]["p_holm"] = adj[k]
        sig_reg = sorted(k for k, v in fams.items() if v["p_holm"] < 0.05)
        sig_new = sorted(k for k, v in adj.items() if v < 0.05)
        V["holm_family"] = {"registered_significant": len(sig_reg), "lenient_significant": len(sig_new),
                            "gained": sorted(set(sig_new) - set(sig_reg)), "lost": sorted(set(sig_reg) - set(sig_new)),
                            "favour_dm_lenient": sum(1 for k in sig_new if (changed[k]["lenient"]["diff"] if k in changed else fams[k]["diff"]) > 0),
                            "recomputed": changed}
        out["lenient"] = V
    # a looser fallback (the last label word anywhere in DeepSeek's reasoning) would be needed only for
    # empty-content outputs without an ANSWER line; count them
    need = Counter()
    for ph, fins in (("test", ctx["fin"]), ("dev", ctx["dev_fin"])):
        for dp in I.DPS:
            for rec in fins.get(("deepseek-v4-flash", X.locked_key(locked, "deepseek-v4-flash", dp)), {}).values():
                lv = lenient(rec, priv["deepseek-v4-flash"])
                if rec["parsed"]["class"] == "invalid-label" and not rec.get("text"):
                    need[f"{ph}_empty_content"] += 1
                    need[f"{ph}_{lv[0] if lv else 'unrecoverable'}"] += 1
    out["deepseek_empty_content"] = dict(need)
    return out


# ---- report -----------------------------------------------------------------------------------------


SHORT = {"openai-decisions": "OpenAI Decisions", "decision-1": "Decision-1", "jev": "Jev", "gpt-4o": "GPT-4o",
         "gpt-6-luna": "GPT-6 Luna", "gpt-6-sol": "GPT-6 Sol", "qwen3.5-9b": "Qwen 3.5 9B", "qwen3.5-397b": "Qwen 3.5 397B",
         "deepseek-v4-flash": "DeepSeek V4 Flash", "kimi-k3": "Kimi K3", "glm-5.3": "GLM 5.3", "llama-4-maverick": "Llama 4 Maverick",
         "mistral-large": "Mistral Large", "gpt-oss-120b": "gpt-oss-120b", "hermes-4-405b": "Hermes 4 405B",
         "claude-opus-4.8": "Claude Opus 4.8"}


def nm(a):
    return SHORT.get(a, a)


def report(res):
    L = ["# Study v2.1: decision-model probabilities, cascades, test-retest and non-answers (exploratory)", "",
         NOTE + " Registered results are in `RESULTS.md` and `CASCADE.md`; nothing here changes them. Code: "
         "`code/v2/revision21_dm.py`; numbers: `revision/dm.json` (key paths given per section). Intervals: 95%, "
         "task-clustered bootstrap, 2,000 resamples, seed 21031. BA in points.", ""]
    a = res["A"]
    L += ["## A. Calibration and discrimination of decision-model probabilities (test, locked configuration)", "",
          "P(positive option) as returned by the API. Brier (base rate) is the Brier score of always predicting the test "
          "prevalence; a Brier score above it is worse than knowing only the base rate. ECE: 10 equal-width bins. "
          "D4 rows are pooled over the scored (benchmark, checkpoint) strata. Key: `A.decision_models.<dm>|<dp>`.", ""]
    rows = []
    for k, v in a["decision_models"].items():
        dm, dp = k.split("|")
        rows.append([nm(dm), dp, v["n"], pct(v["prevalence"]), f"{f3(v['auroc'])} {ci3(v['auroc_ci'])}",
                     f"{f3(v['brier'])} {ci3(v['brier_ci'])}", f3(v["brier_base_rate"]), f"{f3(v['ece'])} {ci3(v['ece_ci'])}",
                     pct(v["share_exact_0_or_1"]), pct(v["share_le_0.001_or_ge_0.999"]), pct(v["argmax"]["share"])])
    L += table(["DM", "Decision", "n", "Prevalence", "AUROC [95% CI]", "Brier [95% CI]", "Brier (base rate)", "ECE [95% CI]",
                "p exactly 0 or 1", "p ≤0.001 or ≥0.999", "Label = argmax"], rows)
    L += ["", "D4 pooled vs mean over strata (key `..|D4.auroc_macro`, `brier_macro`, `brier_base_macro`, `ece_macro`):", ""]
    rows = []
    for dm in res["meta"]["dms"]:
        v = a["decision_models"][f"{dm}|D4"]
        rows.append([nm(dm), v["strata"], f"{f3(v['auroc'])} / {f3(v['auroc_macro'])} {ci3(v['auroc_macro_ci'])}",
                     f"{f3(v['brier'])} vs {f3(v['brier_base_rate'])} / {f3(v['brier_macro'])} vs {f3(v['brier_base_macro'])}",
                     f"{f3(v['ece'])} / {f3(v['ece_macro'])}"])
    L += table(["DM", "Strata", "AUROC pooled / macro [95% CI]", "Brier vs base rate: pooled / macro", "ECE pooled / macro"], rows)
    L += ["", "Comparator, GPT-4o first-token label probability (key `A.gpt-4o.<dp>|<config>`). Only cases whose top-5 first "
          "tokens contain both labels have a probability; the last column imputes the others at the chosen label's extreme.", ""]
    rows = []
    for k, v in a["gpt-4o"].items():
        dp, ck = k.split("|", 1)
        rows.append([dp, f"`{ck}` ({v['config_role']})", f"{v['n']}/{v['answered']}", f"{f3(v['auroc'])} {ci3(v['auroc_ci'])}",
                     f"{f3(v['brier'])} {ci3(v['brier_ci'])}", f3(v["brier_base_rate"]), f"{f3(v['ece'])} {ci3(v['ece_ci'])}",
                     pct(v["share_le_0.001_or_ge_0.999"]), f3(v["auroc_imputed_missing"])])
    L += table(["Decision", "Config", "With probability / answered", "AUROC [95% CI]", "Brier [95% CI]", "Brier (base rate)",
                "ECE [95% CI]", "p ≤0.001 or ≥0.999", "AUROC, missing imputed"], rows)
    L += ["", "Reliability bins (n, mean predicted, observed frequency) for every row above: `revision/reliability_bins.csv`.", ""]

    b = res["B"]
    L += ["## B. Operating point (test; threshold chosen on dev)", "",
          "The API label against a threshold on P(positive) that maximises dev BA under the locked configuration (ties: closest "
          "to 0.5), applied unchanged to test. FNR: missed positives (cautious errors); FPR: false positives (eager). "
          "Key: `B.<dm>|<dp>`.", ""]
    rows = []
    for dp in ("D1", "D3"):
        for dm in res["meta"]["dms"]:
            v = b[f"{dm}|{dp}"]
            al, th, d = v["api_label"], v["dev_threshold_on_test"], v["threshold_minus_api"]
            rows.append([nm(dm), dp, v["n_dev"], f"{pt(al['ba'])} {ci_pt(al['ba_ci'])}", pt(al["fnr"]), pt(al["fpr"]),
                         f"{v['dev_threshold']:.3f}", f"{pt(th['ba'])} {ci_pt(th['ba_ci'])}", pt(th["fnr"]), pt(th["fpr"]),
                         f"{pt(d['diff'], sign=True)} {ci_pt(d['ci95'], sign=True)}"])
    L += table(["DM", "Decision", "Dev n", "API label: BA", "FNR", "FPR", "Dev threshold", "Threshold: BA", "FNR", "FPR",
                "Threshold − API, BA [95% CI]"], rows)
    L += ["", "D2 and D4 are in `dm.json` under the same keys.", ""]

    c = res["C"]
    L += ["## C. Cascades", "", f"All {c['reproduced']} registered cascades were re-derived from the records (dev τ, test BA, "
          "escalation and n asserted equal to `cascade.json`). Every stored test-curve point is in `revision/cascade_curves.csv`.", ""]
    L += ["### C2. Escalation at the dev-chosen τ (test)", "", "Key: `C.per_decision.<dp>.by_dm.<dm>`.", ""]
    rows = []
    for dp in I.DPS:
        pd = c["per_decision"][dp]
        for dm in res["meta"]["dms"]:
            v = pd["by_dm"][dm]
            rows.append([dp, nm(dm), v["pairings"], v["escalates_none"], v["escalates_ge_99pct"], pct(v["median_escalated"])])
        rows.append([dp, "**all**", pd["pairings"], pd["dev_tau_escalates_none"], pd["dev_tau_escalates_ge_99pct"], pct(pd["median_escalated"])])
    L += table(["Decision", "DM", "Pairings", "Escalate 0%", "Escalate ≥99%", "Median escalated"], rows)
    L += ["", "### C3–C4. Closed gaps", "", "Definition, as in the paper: " + PAPER_CASCADE + ". The Holm columns replace "
          "\"cascade − DM 95% lower bound > 0\" by \"cascade − DM > 0 with Holm-adjusted paired-bootstrap p < 0.05\", Holm over the "
          "39 pairings of each decision. Null bound: if every cascade equalled its DM in expectation, each pairing with any "
          "escalation passes the one-sided 2.5% criterion \"cascade − DM 95% lower bound > 0\" with probability ≤ 0.025, so at "
          "most 0.025 × m closures are expected by chance among the m gap pairings with escalation > 0 (pairings that escalate "
          "nothing have cascade ≡ DM and cannot pass). Key: `C.per_decision.<dp>`.", ""]
    rows = []
    for dp in I.DPS:
        pd = c["per_decision"][dp]
        rows.append([dp, pd["gap_exists"], f"{pd['closed_1']} ({pd['closed_3']})",
                     f"{pd['closed_1_excluding_ge_99pct']} ({pd['closed_3_excluding_ge_99pct']})",
                     f"{pd['closed_1_holm']} ({pd['closed_3_holm']})",
                     f"{pd['closed_1_holm_excluding_ge_99pct']} ({pd['closed_3_holm_excluding_ge_99pct']})",
                     pd["gap_pairings_with_escalation"], f"{pd['expected_false_cascade_gt_dm_bound']:.2f}",
                     f"{pd['cascade_gt_dm_95']} / {pd['cascade_gt_dm_holm']}"])
    L += table(["Decision", "Gap exists", "Closed, 1 pt (3 pt)", "… excl. ≥99% escalation", "Closed, Holm, 1 pt (3 pt)",
                "Holm, excl. ≥99%", "m (gap, escalation > 0)", "Expected by chance ≤", "Cascade > DM: 95% / Holm"], rows)
    L += ["", "Closed at 1 point: " + "; ".join(f"{dp}: " + (", ".join(
        f"{nm(k.split('|')[1])} → {nm(k.split('|')[2])} ({pct(c['pairings'][k]['escalated'], 0)})" for k in c["per_decision"][dp]["closed_1_pairings"]) or "none")
        for dp in I.DPS) + ".", ""]
    L += ["### C5. Saturation cap (largest share any τ ≤ 1 can escalate)", "",
          "Share of cases whose probability for the DM's own answer is below 1 (plus non-answers), all test cases of the "
          "decision under the locked configuration (dev in brackets); beyond it only τ > 1, i.e. every case, is possible. "
          "Key: `C.saturation_cap.<dm>|<dp>`.", ""]
    rows = []
    for dm in res["meta"]["dms"]:
        rows.append([nm(dm)] + [f"{pct(c['saturation_cap'][f'{dm}|{dp}']['test']['cap'])} ({pct(c['saturation_cap'][f'{dm}|{dp}']['dev']['cap'])})"
                                for dp in I.DPS])
    L += table(["DM", "D1", "D2", "D3", "D4"], rows)
    L += ["", "### C6. Expected end-to-end latency at the dev τ", "",
          "DM p50 + escalated share × LLM p50 (p50s from `latency-2`, one call at a time, so queueing and rate limits under load are "
          "not included). Key: `C.pairings.<dp>|<dm>|<llm>.latency`, summaries `C.per_decision.<dp>.by_dm.<dm>`.", ""]
    rows = []
    for dp in I.DPS:
        for dm in res["meta"]["dms"]:
            v = c["per_decision"][dp]["by_dm"][dm]
            if v["latency_expected_median_s"] is None:
                continue
            rows.append([dp, nm(dm), f"{v['latency_expected_median_s']:.2f}",
                         f"{v['latency_expected_range_s'][0]:.2f}–{v['latency_expected_range_s'][1]:.2f}",
                         f"{v['latency_llm_alone_median_s']:.2f}", f"{v['latency_ratio_median']:.2f}"])
    L += table(["Decision", "DM first", "Median expected s", "Range s", "Median LLM alone s", "Median ratio to LLM alone"], rows)
    L += ["", "### C7. Fixed escalation budget (exploratory)", "",
          "τ ≤ 1 chosen on dev so that dev escalation is closest to 10% or 20%, then applied to test. Medians over the 13 LLMs. "
          "Key: `C.per_decision.<dp>.by_dm.<dm>.budget.<0.1|0.2>`, per pairing `C.pairings.<key>.budget`.", ""]
    rows = []
    for dp in I.DPS:
        for dm in res["meta"]["dms"]:
            for bud in BUDGETS:
                v = c["per_decision"][dp]["by_dm"][dm]["budget"][str(bud)]
                rows.append([dp, nm(dm), pct(bud, 0), pct(v["median_dev_escalated"]), pct(v["median_test_escalated"]),
                             f"{pct(v['test_escalated_range'][0])}–{pct(v['test_escalated_range'][1])}", pt(v["median_test_bal_acc"]),
                             pt(v["median_gain_vs_dm"], sign=True), pt(v["median_diff_vs_llm"], sign=True), v["within_1pt_of_llm_point"]])
    L += table(["Decision", "DM", "Budget", "Median dev esc.", "Median test esc.", "Test esc. range", "Median BA", "Gain vs DM",
                "vs LLM alone", "Within 1 pt of LLM (point)"], rows)
    caps_low = [f"{nm(dm)} on {dp} ({pct(c['saturation_cap'][f'{dm}|{dp}']['dev']['cap'])})" for dm in res["meta"]["dms"] for dp in I.DPS
                if c["saturation_cap"][f"{dm}|{dp}"]["dev"]["cap"] < max(BUDGETS)]
    L += ["", "Where the dev saturation cap is below the budget, the rule can only escalate up to the cap: " + "; ".join(caps_low) + ".", ""]
    L += ["### C8. Notable intermediate points of the stored test curves (τ chosen on test: optimistic)", "",
          "Among pairings with a gap (LLM − DM 95% lower bound > 0), the five per decision whose best stored test-curve point at "
          "≤ 20% escalation recovers the largest share of the gap (stored curves hold about 40–50 of the τ values). "
          "Key: `C.notable_curve_points.<dp>`.", ""]
    rows = []
    for dp in I.DPS:
        for v in c["notable_curve_points"][dp]:
            _, dm, llm = v["pairing"].split("|")
            b10 = v["best_at_most_10pct"]
            rows.append([dp, f"{nm(dm)} → {nm(llm)}", pt(v["dm_alone"]), pt(v["llm_alone"]), f"{min(v['tau'], 1.0):.3f}",
                         pct(v["escalated"]), pt(v["bal_acc"]), pct(v["share_of_gap_recovered"], 0),
                         f"{pt(b10['bal_acc'])} at {pct(b10['escalated'])}" if b10 else "--",
                         f"{pct(v['dev_tau_escalated'])}, {pt(v['dev_tau_bal_acc'])}"])
    L += table(["Decision", "Cascade", "DM alone", "LLM alone", "τ (test)", "Escalated", "BA", "Gap recovered",
                "Best at ≤10%", "Dev τ: escalated, BA"], rows)
    chk = c.get("check_jev_sol_d3")
    if chk:
        L += ["", f"Check: Jev → GPT-6 Sol on D3 at τ = 0.99 reaches {pt(chk[0]['bal_acc'])} at {pct(chk[0]['escalated'])} escalation "
              f"(LLM alone {pt(c['pairings']['D3|jev|gpt-6-sol']['llm_alone'])}); its dev τ escalates every case."]
    L += [""]

    d = res["D"]
    L += ["## D. Test–retest (latency re-asks vs the main test run; same case and configuration)", "",
          "Agreement and Cohen's kappa on the label, over cases answered in both runs. In the first `latency` run "
          f"{len(d['lost_in_latency'])} models answered nothing (HTTP 402: " + ", ".join(nm(a) for a in d["lost_in_latency"]) + "), so the "
          "comparisons with it cover only the other models. Re-asks ran one call at a time; main ran 4 at a time. "
          "Key: `D.models.<model>.<comparison>`.", ""]
    rows = []
    for arm, v in d["models"].items():
        cells = []
        for name in ("latency-2_vs_main", "latency_vs_main", "latency_vs_latency-2"):
            x = v[name]
            cells.append("--" if not x["both_answered"] else f"{x['both_answered']}/{x['matched_cases']}, {pct(x['agreement'])}, κ {f3(x['kappa'])}")
        pdiff = v["latency-2_vs_main"].get("mean_abs_prob_diff")
        cells.append("--" if pdiff is None else f"{pdiff:.4f} ({pct(v['latency-2_vs_main']['identical_probability_share'], 0)} identical)")
        rows.append([nm(arm), v["latency-2_vs_main"]["configs"]] + cells)
    L += table(["Model", "Configs", "latency-2 vs main: both answered / matched, agreement, κ", "latency vs main", "latency vs latency-2",
                "DM mean |Δp| latency-2 vs main"], rows)
    L += [""]

    e = res["E"]
    L += ["## E. Non-answers and parsing (test, locked configuration)", "",
          "Truncated: the output hit its token cap (finish reason `length`). Empty: no content. Rejected label: text present but not "
          "a valid label under the registered parser. Transport/missing: HTTP or transport failure after every retry, or no "
          "final record. Key: `E.breakdown.<model>.total` (per decision under `.<dp>`).", ""]
    rows = []
    for arm, v in e["breakdown"].items():
        t = v["total"]
        na = t["n"] - t["ok"]
        if not na:
            continue
        rows.append([nm(arm), t["n"], na, t["refusal"], t["truncated"], t["empty"], t["rejected label"], t["transport/missing"]])
    L += table(["Model", "n", "Non-answers", "Refusal", "Truncated", "Empty", "Rejected label", "Transport/missing"], rows)
    ref = e["decision_api_refusals_parsed_invalid"]
    L += ["", "Models with no non-answer: " + ", ".join(nm(a) for a, v in e["breakdown"].items() if v["total"]["n"] == v["total"]["ok"]) + "."]
    if ref:
        L += ["", "Counted as refusals above although the registered parser files them as `invalid-label`: " + ", ".join(
            f"{nm(a)} {n}" for a, n in ref.items()) + " (the decision API returned an answer of type `refusal`, which "
            "`arms.parse_response` does not check; no BA changes, both are non-answers). Key: `E.decision_api_refusals_parsed_invalid`."]
    rows = []
    for arm, v in e["breakdown"].items():
        for dp in I.DPS:
            x = v[dp]
            if x["truncated"]:
                rows.append([nm(arm), dp, f"`{x['config']}`", x["truncated"], f"{x['truncated_completion_tokens_median']:.0f}"])
    L += ["", "Truncated outputs by decision (median completion tokens reported by the provider):", ""]
    L += table(["Model", "Decision", "Locked config", "Truncated", "Median completion tokens"], rows)
    L += ["", "Output-token caps (`E.caps`): " + e["caps"]["code"]["rule"] + " The caps in the stored requests "
          + ("match the code for every model and output mode" if not e["caps"]["mismatches"] else "differ from the code for "
             + ", ".join(e["caps"]["mismatches"])) + " (non-NYU requests; NYU requests are stored text-free). In reasoning mode "
          "every chat model, OpenAI or OpenRouter, got the same 4,096-token cap; it counts reasoning tokens where the model reasons.", ""]
    V = e["lenient"]
    dsc = e["deepseek_empty_content"]
    L += ["### Lenient re-parse", "",
          "Rules: DeepSeek V4 Flash outputs with empty content: the last `ANSWER: <label>` in the reasoning field (answer-line; "
          f"{dsc.get('test_answer-line', 0)} of {dsc.get('test_empty_content', 0)} such test outputs and "
          f"{dsc.get('dev_answer-line', 0)} of {dsc.get('dev_empty_content', 0)} dev outputs have one, so no looser rule is "
          "needed); Claude Opus 4.8 label-mode outputs whose first non-empty line is a label (first-line). Dev and test are "
          "re-parsed alike, so \"best\" is re-chosen too. Key: `E.lenient`.", ""]
    rows = []
    for k, v in V["per_model"].items():
        m, dp = k.split("|")
        if not v["recovered"]:
            continue
        rows.append([nm(m), dp, ", ".join(f"{r} {n}" for r, n in sorted(v["recovered"].items())),
                     f"{v['recovered_correct']}/{v['recovered_scored']}", pt(v["ba_registered"]),
                     f"{pt(v['ba_lenient'])} {ci_pt(v['ba_lenient_ci'])}", pt(v["change"], sign=True)])
    L += table(["Model", "Decision", "Recovered (test)", "Recovered correct", "BA registered", "BA lenient [95% CI]", "Change"], rows)
    L += [""]
    rows = []
    for k, v in V["hypotheses"].items():
        reg = v["registered"]
        s = v["same_best_lenient_parse"]
        lb = v["lenient_best"]
        rows.append([k, nm(v["best_llm_registered"]), f"{pt(reg['diff'], sign=True)} {ci_pt(reg['ci95'], sign=True)}",
                     f"{pt(s['diff'], sign=True)} {ci_pt(s['ci95'], sign=True)}", nm(v["best_llm_lenient"]),
                     f"{pt(lb['diff'], sign=True)} {ci_pt(lb['ci95'], sign=True)}"])
    L += table(["Test", "Best LLM (registered)", "Gap registered [95% CI]", "Gap, lenient parse", "Best LLM (lenient dev)",
                "Gap, lenient best"], rows)
    L += ["", "Dev BA of the locked configuration (what \"best\" is chosen on), registered → lenient: " + "; ".join(
        f"{nm(x.split('|')[0])} {x.split('|')[1]} {pt(v['registered'])} → {pt(v['lenient'])}" for x, v in V["dev"].items()
        if v["recovered"]) + "."]
    hf = V["holm_family"]
    vd = V["verdicts"]
    L += ["", f"Verdicts: H1 {'holds' if vd['H1_lenient'] else 'fails'} (registered: {'holds' if vd['H1_registered'] else 'fails'}); "
          f"H2 {'holds' if vd['H2_lenient'] else 'fails'} (registered: {'holds' if vd['H2_registered'] else 'fails'}); H5 {vd['H5']}. "
          f"Holm family of 156: {hf['lenient_significant']} significant (registered {hf['registered_significant']})"
          + (f"; gained {', '.join(hf['gained'])}" if hf["gained"] else "") + (f"; lost {', '.join(hf['lost'])}" if hf["lost"] else "")
          + f"; {hf['favour_dm_lenient']} favour a decision model.", ""]
    return "\n".join(L) + "\n"


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    inst = I.read(I.OUT)
    by_case_all = {r["case_id"]: r for r in inst}
    test = [r for r in inst if r["split"] == "test"]
    dev = [r for r in inst if r["split"] == "dev"]
    locked = json.loads((schema.STUDY / "locked-configs.json").read_text())
    results = json.loads((schema.STUDY / "results.json").read_text())
    caps = Counter()
    fin, cost, asked_any = load(["main"], caps=caps)
    test_ids = {c["case_id"] for c in test}
    asked = {a: v & test_ids for a, v in asked_any.items()}
    dms = [a for a in X.DMS if a in asked]
    llms = [a for a in X.LLMS if a in asked]
    wanted = {(a, X.locked_key(locked, a, dp)) for a in dms + llms for dp in I.DPS}
    dev_fin, dev_cost, _ = load(DEV_PHASES, keep=lambda a, ck: (a, ck) in wanted)
    ctx = {"locked": locked, "results": results, "fin": fin, "cost": cost, "asked": asked, "dms": dms, "llms": llms,
           "dev_fin": dev_fin, "dev_cost": dev_cost, "caps": caps, "by_case": {c["case_id"]: c for c in test},
           "by_case_all": by_case_all, "scored": X.scored_strata(test), "dev_scored": X.scored_strata(dev),
           "test_by_dp": {dp: [c for c in test if c["dp"] == dp] for dp in I.DPS},
           "dev_by_dp": {dp: [c for c in dev if c["dp"] == dp] for dp in I.DPS}}
    # the fast bootstrap must equal results21's on a registered comparison, bit for bit
    k0 = "D1|decision-1|claude-opus-4.8"
    _, d0, l0 = k0.split("|")
    rows0 = X.paired_rows([ctx["by_case"][c] for c in sorted(asked[d0] & asked[l0]) if ctx["by_case"][c]["dp"] == "D1"],
                          fin[(d0, X.locked_key(locked, d0, "D1"))], fin[(l0, X.locked_key(locked, l0, "D1"))], ctx["scored"])
    assert fast_paired(rows0) == X.paired(rows0), "fast bootstrap differs from results21.paired"
    assert fast_paired(rows0)["p"] == results["families"]["dm_vs_llm"][k0]["p"]
    r4 = [r[:4] for r in rows0]
    assert ba_ci(r4) == X.interval(X.boot(r4, X.ba))
    res = {"note": NOTE, "meta": {"dms": dms, "llms": llms, "draws": X.DRAWS, "seed": X.SEED,
                                  "instances_sha256": schema.sha256_file(I.OUT),
                                  "cascade_sha256": schema.sha256_file(schema.STUDY / "cascade.json"),
                                  "results_sha256": schema.sha256_file(schema.STUDY / "results.json"),
                                  "locked_sha256": schema.sha256_file(schema.STUDY / "locked-configs.json")}}
    res["A"], rel = analysis_a(ctx)
    res["B"] = analysis_b(ctx)
    res["C"], curves = analysis_c(ctx)
    res["D"] = analysis_d(ctx)
    res["E"] = analysis_e(ctx)
    write_csv(OUT / "reliability_bins.csv", rel)
    write_csv(OUT / "cascade_curves.csv", curves)
    (OUT / "dm.json").write_text(json.dumps(res, indent=1, sort_keys=True, default=list) + "\n")
    (OUT / "DM.md").write_text(report(res))
    print(f"wrote {OUT / 'DM.md'}, dm.json, reliability_bins.csv ({len(rel)} rows), cascade_curves.csv ({len(curves)} rows)")


if __name__ == "__main__":
    main()
