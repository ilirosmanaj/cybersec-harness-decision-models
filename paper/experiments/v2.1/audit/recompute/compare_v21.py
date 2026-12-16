#!/usr/bin/env python3
"""Compare recomputed-v21.json (independent) with the study's paper/experiments/v2.1/results.json.

Run after score_independent_v21.py. Standard library only. Writes compare-v21.json and
compare-tables.md (included in RECOMPUTE.md).
Point estimates: match if |a - b| <= 1e-9 (counts: equal). Intervals: match if each end is within
0.01 (1 BA point); exact equality of interval ends is counted separately.
"""
import json
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
V21 = os.path.abspath(os.path.join(HERE, "..", ".."))
MINE = json.load(open(os.path.join(HERE, "recomputed-v21.json")))
STUDY = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(V21, "results.json")))
DPS = ("D1", "D2", "D3", "D4")
EPS, CI_TOL = 1e-9, 0.01

rows = []  # (section, item, mine, study, kind, ok)
stats = defaultdict(lambda: [0, 0])  # kind -> [compared, matched]
ci_exact = [0, 0]


def same(a, b):
    if a is None or b is None:
        return a is None and b is None
    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)) or isinstance(a, bool) or isinstance(b, bool):
        return a == b
    return abs(a - b) <= EPS


def add(section, item, mine, study, kind="point"):
    if kind == "ci":
        ok = (mine is not None and study is not None and
              all(abs(x - y) <= CI_TOL for x, y in zip(mine, study)))
        ci_exact[0] += 1
        ci_exact[1] += bool(mine and study and all(abs(x - y) <= EPS for x, y in zip(mine, study)))
    else:
        ok = same(mine, study)
    stats[kind][0] += 1
    stats[kind][1] += ok
    rows.append((section, item, mine, study, kind, ok))
    return ok


M = MINE["main"]
ST = STUDY["table"]
# ---------------------------------------------------------------- per model x DP
for a in sorted(M["rows"]):
    for dp in DPS:
        for which in ("tuned", "default"):
            m = M["rows"][a][dp][which]
            s = ST[a][dp][which]
            sec = "cell %s %s %s" % (a, dp, which)
            add(sec, "config", M["rows"][a][dp]["tuned_config"] if which == "tuned" else "full|plain|label", s["config"])
            add(sec, "bal_acc", m["bal_acc"], s["bal_acc"])
            add(sec, "bal_acc_ci95", m["bal_acc_ci95"], s["bal_acc_ci"], "ci")
            add(sec, "n (asked, scored strata)", m["asked_scored"], s["n"])
            add(sec, "answered (scored strata)", m["answered_scored"], s["answered"])
            add(sec, "answered (all)", m["answered"], s["answered_all"])
            add(sec, "coverage", m["coverage_scored"], s["coverage"])
            for k in ("tp", "fp", "tn", "fn"):
                add(sec, k, m[k] if dp != "D4" else None, s[k] if dp != "D4" else None)
            sc = "_scored" if dp == "D4" else ""  # study reports D4 over the scored strata
            add(sec, "non-answers", m["non_answers" + sc], s["invalid"] + s["refusal"] + s["other"])
            add(sec, "FPR (eager)", m["fpr" + sc], s["eager"])
            add(sec, "FNR (cautious)", m["fnr" + sc], s["cautious"])
            add(sec, "BA non-answers wrong", m["bal_acc_nonanswer_wrong"], s["bal_acc_strict"])
            add(sec, "accuracy", m["accuracy" + sc], s["accuracy"])
            add(sec, "list cost total", round(m["list_cost_total"], 9), round(s["cost_list"], 9))
            add(sec, "billed cost total", round(m["billed_cost_total"], 9), round(s["cost_billed"], 9))
    for which in ("tuned", "default"):
        add("model %s" % a, "macro BA %s" % which, M["rows"][a]["macro"][which], ST[a]["macro"][which])
    add("model %s" % a, "list $/1k tuned (pooled D1-D4)", M["rows"][a]["list_per_1k_pooled"], ST[a]["cost_per_1k"]["tuned"]["list"])
    add("model %s" % a, "billed $/1k tuned (pooled D1-D4)", M["rows"][a]["billed_per_1k_pooled"], ST[a]["cost_per_1k"]["tuned"]["billed"])
    add("model %s" % a, "subsampled", a in M["subsampled"], ST[a]["subsampled"])
    # by benchmark (tuned) -- D1-D3 pooled; D4 compared both ways
    sens = STUDY["sensitivity"][a]
    for dp in DPS:
        t = M["rows"][a][dp]["tuned"]
        if dp == "D4":
            strata = defaultdict(list)
            for k, v in t["d4_strata"].items():
                if v is not None:
                    strata[k.split("|")[0]].append(v)
            byb = {b: sum(v) / len(v) for b, v in strata.items()}
        else:
            byb = t["by_benchmark"]
        for b, v in sorted(sens[dp]["by_benchmark"].items()):
            add("model %s" % a, "%s BA %s" % (dp, b), byb.get(b), v)
        add("model %s" % a, "%s BA benchmark mean" % dp, sum(byb.values()) / len(byb), sens[dp]["benchmark_mean"])
        add("model %s" % a, "%s dev BA (locked)" % dp, MINE["dev_locked"][a][dp]["bal_acc"], STUDY["dev"][a][dp])
# ---------------------------------------------------------------- latency
for a, s in sorted(STUDY["latency"].items()):
    m = MINE["latency"][a]
    add("latency %s" % a, "p50", m["p50"], s["p50"])
    add("latency %s" % a, "n answered after warm-up", m["answered_after_warmup"], s["n"])
# ---------------------------------------------------------------- best
for dp in DPS:
    for k in ("dm", "llm"):
        add("best", "%s %s" % (dp, k), M["best"][dp][k], STUDY["best"][dp][k])
# ---------------------------------------------------------------- families
for key, s in sorted(STUDY["families"]["dm_vs_llm"].items()):
    dp, dm, llm = key.split("|")
    m = M["llm_minus_dm"]["%s|%s vs %s" % (dp, llm, dm)]
    sec = "family1 %s" % key
    add(sec, "diff (dm-llm)", -m["diff"], s["diff"])
    add(sec, "n", m["n"], s["n"])
    add(sec, "tasks", m["tasks"], s["tasks"])
    add(sec, "ci95", [-m["ci95"][1], -m["ci95"][0]], s["ci95"], "ci")
    add(sec, "p", m["p"], s["p"], "p")
    add(sec, "p_holm", m["p_holm"], s["p_holm"], "p")
for key, s in sorted(STUDY["families"]["tuning"].items()):
    dp, a = key.split("|")
    m = M["tuning_paired"]["%s|%s tuned vs default" % (dp, a)]
    sec = "family3 %s" % key
    add(sec, "diff (tuned-default)", m["diff"], s["diff"])
    add(sec, "n", m["n"], s["n"])
    add(sec, "ci95", m["ci95"], s["ci95"], "ci")
    add(sec, "p", m["p"], s["p"], "p")
    add(sec, "p_holm", m["p_holm"], s["p_holm"], "p")
mine_tuning = {k.replace(" tuned vs default", "") for k in M["tuning_paired"]}
add("family3", "number of tuned!=default cells", len(mine_tuning), len(STUDY["families"]["tuning"]))
# ---------------------------------------------------------------- hypotheses
H, E, V = M["hypotheses"], STUDY["evidence"], STUDY["verdicts"]
for dp in ("D1", "D3"):
    m, s = H["H1"]["per_dp"][dp], E["H1"][dp]
    add("H1", "%s pair" % dp, m["pair"], "%s|%s vs %s" % (dp, s["best_llm"], s["best_dm"]))
    add("H1", "%s diff" % dp, m["diff"], s["diff"])
    add("H1", "%s n" % dp, m["n"], s["n"])
    add("H1", "%s ci95" % dp, m["ci95"], s["ci95"], "ci")
for dm in ("decision-1", "jev", "openai-decisions"):
    m, s = H["H2"]["per_dm"][dm], E["H2"][dm]
    add("H2", "%s diff" % dm, m["diff"], s["diff"])
    add("H2", "%s ci95" % dm, m["ci95"], s["ci95"], "ci")
add("H2", "best LLM", H["H2"]["best_llm"], E["H2"]["best_llm"])
for a, s in sorted(E["H3"].items()):
    add("H3", "%s D4 ci95" % a, M["rows"][a]["D4"]["tuned"]["bal_acc_ci95"], s, "ci")
c = E["H4"]["cost"]["list"]
add("H4", "median LLM list $/1k", H["H4"]["median_llm_list_per_1k"], c["median_llm"])
add("H4", "max DM list $/1k", H["H4"]["max_dm_list_per_1k"], c["max_dm"])
add("H4", "ratio", H["H4"]["ratio"], c["ratio"])
add("H4", "median LLM p50 (s)", H["H4"]["median_llm_p50"], E["H4"]["latency_median_llm_p50"])
add("H4", "every DM faster", all(v < H["H4"]["median_llm_p50"] for v in H["H4"]["dm_p50"].values()), E["H4"]["all_dm_faster"])
eb = E["H4"]["cost"]["billed"] or {}
add("H4", "billed median LLM $/1k", H["H4"]["billed_median_llm"], eb.get("median_llm"))
add("H4", "billed max DM $/1k", H["H4"]["billed_max_dm"], eb.get("max_dm"))
add("H4", "billed ratio", H["H4"]["billed_ratio"], eb.get("ratio"))
add("H4", "billed n LLM / n DM", [sum(1 for a in H["H4"]["billed_models"] if a not in ("decision-1", "jev", "openai-decisions")),
                                  sum(1 for a in H["H4"]["billed_models"] if a in ("decision-1", "jev", "openai-decisions"))],
    [eb.get("n_llm"), eb.get("n_dm")])
for k, s in E["H5"].items():
    m = H["H5"]["pairs"][k]
    add("H5", "%s diff" % k, m["diff"], s["diff"])
    add("H5", "%s ci90" % k, m["ci90"], s["ci90"], "ci")
    add("H5", "%s ci95" % k, m["ci95"], s["ci95"], "ci")
    add("H5", "%s equivalent" % k, m["equivalent"], s["equivalent"])
    add("H5", "%s non-inferior" % k, m["non_inferior"], s["non_inferior"])
    add("H5", "%s p" % k, m["p"], s["p"], "p")
    add("H5", "%s p_holm" % k, m["p_holm"], s["p_holm"], "p")
for a, g in sorted(E["H6"]["gains"].items()):
    add("H6", "%s gain" % a, H["H6"]["gains"][a], g)
add("H6", "improved", H["H6"]["positive"], E["H6"]["improved"])
add("H6", "nonzero", H["H6"]["n_nonzero"], E["H6"]["nonzero"])
add("H6", "sign-test p", H["H6"]["p_one_sided"], E["H6"]["p"])
for dp in DPS:
    add("H6", "%s improved" % dp, H["H6"]["per_dp_improved"][dp], E["H6"]["per_dp_improved"][dp])
for dp in ("D2", "D4"):
    add("H7", "%s cautious models" % dp, H["H7"]["per_dp"][dp]["cautious_models"], E["H7"][dp]["cautious"])
    add("H7", "%s holds" % dp, H["H7"]["per_dp"][dp]["holds"], E["H7"][dp]["holds"])
for h in ("H1", "H2", "H3", "H4", "H5", "H6", "H7"):
    add("verdict", h, H[h]["holds"], V[h], "verdict")
for k, v in V["H5_per_pair"].items():
    add("verdict", "H5 " + k, H["H5"]["pairs"][k]["equivalent"], v, "verdict")
add("D4 strata", "scored", M["d4_strata_scored"], ["%s|k=%s" % tuple(x) for x in STUDY["scored_d4_strata"]])
add("D4 strata", "unscored", sorted(set(M["d4_strata_all"]) - set(M["d4_strata_scored"])),
    ["%s|k=%s" % tuple(x) for x in STUDY["unscored_d4_strata"]])
low = {a: [dp for dp in DPS if M["rows"][a][dp]["tuned"]["coverage_scored"] < 0.9] for a in M["rows"]}
for a in sorted(low):
    add("low coverage (<90%)", a, low[a], STUDY["low_coverage"][a])

# ---------------------------------------------------------------- output
summary = {k: {"compared": v[0], "matched": v[1]} for k, v in stats.items()}
summary["ci_exact_equal"] = {"compared": ci_exact[0], "exact": ci_exact[1]}
mism = [r for r in rows if not r[5]]
json.dump({"summary": summary, "mismatches": mism, "rows": rows}, open(os.path.join(HERE, "compare-v21.json"), "w"), indent=1)


def fmt(x):
    if isinstance(x, float):
        return "%.4f" % x
    if isinstance(x, list) and x and isinstance(x[0], float):
        return "[%s]" % ", ".join("%.4f" % v for v in x)
    return json.dumps(x)


# compact markdown: headline per-model table + full mismatch list
L = ["### Per model x decision point (main test, tuned / default)", "",
     "BA = balanced accuracy (%). cov = coverage (%). NA = non-answers on the tuned cell. Each value "
     "is shown once because mine and the study's agree; the last column lists any field that differs.", "",
     "| model | DP | tuned config | BA tuned | BA default | 95% CI tuned | cov tuned | NA tuned | NA default | mismatching fields |",
     "|---|---|---|---:|---:|---|---:|---:|---:|---|"]
bad = defaultdict(list)
for r in mism:
    bad[r[0]].append(r[1])
for a in sorted(M["rows"]):
    for dp in DPS:
        t, d = M["rows"][a][dp]["tuned"], M["rows"][a][dp]["default"]
        b = bad.get("cell %s %s tuned" % (a, dp), []) + ["default:" + x for x in bad.get("cell %s %s default" % (a, dp), [])]
        L.append("| %s | %s | %s | %.2f | %.2f | [%.1f, %.1f] | %.1f | %d | %d | %s |" % (
            a, dp, "`%s`" % M["rows"][a][dp]["tuned_config"].replace("|", "\\|"), 100 * t["bal_acc"], 100 * d["bal_acc"],
            100 * t["bal_acc_ci95"][0], 100 * t["bal_acc_ci95"][1], 100 * t["coverage_scored"],
            t["non_answers_scored"], d["non_answers_scored"], ", ".join(b) or "none"))
L += ["", "### Per model: cost, latency, macro", "",
      "| model | list $/1k tuned (mine / study) | billed $/1k tuned (mine / study) | p50 latency s (mine / study) | macro tuned | macro default | H6 gain |",
      "|---|---|---|---|---:|---:|---:|"]
for a in sorted(M["rows"]):
    r = M["rows"][a]
    bl = r["billed_per_1k_pooled"]
    L.append("| %s | %.4f / %.4f | %s / %s | %.4f / %.4f | %.2f | %.2f | %+.2f |" % (
        a, r["list_per_1k_pooled"], ST[a]["cost_per_1k"]["tuned"]["list"],
        "%.4f" % bl if bl is not None else "n/a", fmt(ST[a]["cost_per_1k"]["tuned"]["billed"]),
        MINE["latency"][a]["p50"], STUDY["latency"][a]["p50"],
        100 * r["macro"]["tuned"], 100 * r["macro"]["default"], 100 * H["H6"]["gains"][a]))
L += ["", "### Hypotheses and selection", "", "| section | item | mine | study | match |", "|---|---|---|---|---|"]
for r in rows:
    if r[0] in ("H1", "H2", "H3", "H4", "H5", "H6", "H7", "verdict", "best", "D4 strata", "family3") or r[0].startswith("latency"):
        if r[0].startswith("latency") and r[1] != "p50":
            continue
        L.append("| %s | %s | %s | %s | %s |" % (r[0], r[1].replace("|", "\\|"), fmt(r[2]).replace("|", "\\|"), fmt(r[3]).replace("|", "\\|"), "yes" if r[5] else "**NO**"))
L += ["", "### Every mismatch", "", "| section | item | mine | study |", "|---|---|---|---|"]
for r in mism:
    L.append("| %s | %s | %s | %s |" % (r[0], r[1], fmt(r[2]), fmt(r[3])))
open(os.path.join(HERE, "compare-tables.md"), "w").write("\n".join(L) + "\n")
print(json.dumps(summary, indent=1))
print("mismatches:", len(mism))
for r in mism:
    print("  ", r[0], "|", r[1], "|", fmt(r[2]), "|", fmt(r[3]))
