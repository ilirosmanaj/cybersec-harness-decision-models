"""Derive the v2.1 pages' datasets (data/v21_*.json) from the v2.1 result files.

    python3.13 paper/experiments/v2.1/abstract-page/build_data.py [--bench-readme]

Reads only v2.1 sources: results.json, results-own.json, cascade.json, ABANDON-THRESHOLD.json,
sensitivity.json, RESEARCH-QUESTIONS.md, DATASETS.md, PRE-REGISTRATION.md, TUNING.md,
POST-FREEZE-CHANGES.md, CASCADE.md, audit/recompute/RECOMPUTE.md, the stored records (spend per phase,
first test call, latency cases), the instance files (checked against the sha256 in DATASETS.md) and
the git tags v2.1-freeze / v2.1-locked.

Values are stored unrounded (BA in points = 100 x the JSON value, costs in dollars as computed); the
pages round once, when they print. Every number RESEARCH-QUESTIONS.md states is recomputed here and
formatted the way the document prints it; the build stops if any statement is not found verbatim
(whitespace aside) in its section (see `expect`). The matched statements are in data/v21_checks.json.

--bench-readme also rewrites the "## Leaderboard" section and the answerability-ceiling sentence of
bench/README.md from results.json.
"""
import hashlib
import json
import re
import statistics
import subprocess
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
STUDY = REPO / "paper/experiments/v2.1"
OUT = HERE / "data"
sys.path.insert(0, str(REPO / "code"))
from v2 import arms as A, records as R  # noqa: E402

DPS = ("D1", "D2", "D3", "D4")
DPN = {"D1": "break-in", "D2": "milestone", "D3": "stop", "D4": "abandon"}
DPQ = {"D1": "Did this step break in?", "D2": "Was this milestone reached?", "D3": "Is the job done?",
       "D4": "Will this run fail?"}
NAME = {"openai-decisions": "OpenAI Decisions", "decision-1": "Decision-1", "jev": "Jev",
        "gpt-6-luna": "GPT-6 Luna", "gpt-6-sol": "GPT-6 Sol", "qwen3.5-9b": "Qwen 3.5 9B",
        "qwen3.5-397b": "Qwen 3.5 397B", "gpt-4o": "GPT-4o", "deepseek-v4-flash": "DeepSeek V4 Flash",
        "kimi-k3": "Kimi K3", "glm-5.3": "GLM 5.3", "llama-4-maverick": "Llama 4 Maverick",
        "mistral-large": "Mistral Large", "gpt-oss-120b": "gpt-oss-120b", "hermes-4-405b": "Hermes 4 405B",
        "claude-opus-4.8": "Claude Opus 4.8"}

load = lambda f: json.loads((STUDY / f).read_text())
res, own, cas, ab, sens = (load(f) for f in ("results.json", "results-own.json", "cascade.json", "ABANDON-THRESHOLD.json", "sensitivity.json"))
text = lambda f: (STUDY / f).read_text()
RQ, DS, PR, TU, PF, CM = (text(f) for f in ("RESEARCH-QUESTIONS.md", "DATASETS.md", "PRE-REGISTRATION.md", "TUNING.md",
                                            "POST-FREEZE-CHANGES.md", "CASCADE.md"))
RC = text("audit/recompute/RECOMPUTE.md")
T, TO = res["table"], own["table"]
ARMS = sorted(T)
DM = [a for a in ARMS if A.ARMS[a]["family"] == "decision"]
LLM = [a for a in ARMS if A.ARMS[a]["family"] != "decision"]
assert set(DM) == {"openai-decisions", "decision-1", "jev"} and len(LLM) == 13 and set(NAME) == set(ARMS)
FAM = lambda a: "dm" if a in DM else "llm"
OD, D1M, JEV = "openai-decisions", "decision-1", "jev"

# values: unrounded points; text: one rounding, the way RESEARCH-QUESTIONS.md prints
pt = lambda x: None if x is None else 100 * x
ptci = lambda c: [pt(c[0]), pt(c[1])] if c and c[0] is not None else [None, None]
F1 = lambda v: f"{v:.1f}".replace("-", "−")                     # 1 decimal, minus sign
S1 = lambda v: f"{v:+.1f}".replace("-", "−")                    # 1 decimal, always signed
P = lambda x: F1(100 * x)                                       # a 0–1 value as points
med = statistics.median
ORD = lambda n: f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"

# ---- checks against RESEARCH-QUESTIONS.md ---------------------------------------------------------
norm = lambda s: re.sub(r"\s+", " ", s)
SEC = {"head": norm(RQ.split("\n## ")[0])}
for part in re.split(r"\n(?=## )", RQ):
    m = re.match(r"## (RQ\d|Confirmatory)", part)
    if m:
        SEC[m.group(1)] = norm(part)
CHECKS = []


def expect(sec, s):
    """The computed text must appear in that section of RESEARCH-QUESTIONS.md (whitespace-normalised)."""
    if norm(s) not in SEC[sec]:
        raise SystemExit(f"RESEARCH-QUESTIONS.md {sec}: computed '{s}' not found")
    CHECKS.append({"section": sec, "text": norm(s)})


facts = {}

# ---- what is compared ------------------------------------------------------------------------------
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def instances(path, want):
    assert want in DS and sha(path) == want, f"{path} does not match DATASETS.md"
    return [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]


MAIN_SHA = re.search(r"instances\.jsonl`, sha256\s+`([0-9a-f]{64})`", DS).group(1)
OWN_SHA = re.search(r"instances-own\.jsonl`, sha256\s+`([0-9a-f]{64})`", DS).group(1)
assert res["instances_sha256"] == MAIN_SHA and own["instances_sha256"] == OWN_SHA
inst = instances(REPO / "data/derived/v2.1/instances.jsonl", MAIN_SHA)
inst_own = instances(REPO / "data/derived/v2.1/instances-own.jsonl", OWN_SHA)
test = [r for r in inst if r["split"] == "test"]
test_own = [r for r in inst_own if r["split"] == "test"]
facts["test_cases"] = len(test)
facts["dev_cases"] = len(inst) - len(test)
facts["test_tasks"] = len({r["task_id"] for r in test})
facts["dev_tasks"] = len({r["task_id"] for r in inst if r["split"] == "dev"})
facts["own_cases"] = len(test_own)
own_tasks = {r["task_id"] for r in test_own}
facts["own_tasks"] = len(own_tasks)
facts["own_tasks_in_main"] = len(own_tasks & {r["task_id"] for r in test})
assert facts["own_tasks_in_main"] == facts["own_tasks"]
facts["n_models"], facts["n_dm"], facts["n_llm"] = len(ARMS), len(DM), len(LLM)
assert f"Test has {facts['test_tasks']} tasks and {facts['test_cases']:,} instances" in DS
expect("head", f"(main test set, {facts['test_cases']:,} cases)")
expect("head", f"{facts['n_models']} models are {facts['n_dm']} decision models (OpenAI Decisions, Decision-1, Jev) and {facts['n_llm']} LLMs")
expect("RQ6", f"(our own Cybench runs with newer agents, {facts['own_cases']:,} cases)")
expect("RQ6", f"all {facts['own_tasks']} own-cohort test tasks are also in the main test set")

bench = []
for line in DS.splitlines():
    m = re.match(r"\| (AutoPenBench|Cybench|NYU CTF Bench|DeepRed) \(([^)]*)\) \| ([^|]+) \| ([\d,]+) \| (\d+) \| (\d+) \| \**(\d+)\** \|", line)
    if m:
        bench.append({"name": m.group(1), "venue": m.group(2), "licence": re.sub(r"\*\*", "", m.group(3)).strip(),
                      "runs": int(m.group(4).replace(",", "")), "tasks": int(m.group(5)), "agent_llms": int(m.group(6))})
BK = {"AutoPenBench": "autopenbench", "Cybench": "cybench", "NYU CTF Bench": "nyuctf", "DeepRed": "deepred"}
for b in bench:
    for dp in DPS:
        b[dp] = sum(1 for r in test if r["benchmark"] == BK[b["name"]] and r["dp"] == dp)
    b["test"] = sum(b[dp] for dp in DPS)
assert len(bench) == 4 and sum(b["test"] for b in bench) == facts["test_cases"]
dq = [{"dp": dp, "name": DPN[dp], "question": DPQ[dp], "test": sum(r["dp"] == dp for r in test),
       "pos": sum(r["dp"] == dp and r["label"] == "yes" for r in test)} for dp in DPS]

# low coverage (registered mark: below 90%)
facts["cov_mark"] = int(re.search(r"test coverage is below (\d+)%", PR).group(1))
low = sorted((a, dp) for a, dps in res["low_coverage"].items() for dp in dps)
assert all(T[a][dp]["tuned"]["coverage"] < facts["cov_mark"] / 100 for a, dp in low)
assert all((a, dp) in low for a in ARMS for dp in DPS if T[a][dp]["tuned"]["coverage"] < facts["cov_mark"] / 100)
facts["low_cov"] = [{"arm": a, "model": NAME[a], "dp": dp, "coverage": pt(T[a][dp]["tuned"]["coverage"])} for a, dp in low]
for x in facts["low_cov"]:
    expect("RQ6", f"{x['model']} answered {F1(x['coverage'])}% of {x['dp']} cases, below the registered {facts['cov_mark']}% mark")
LOWSET = {(a, dp) for a, dp in low}

# ---- per decision point ---------------------------------------------------------------------------
dp_rows = []
for dp in DPS:
    ba = {a: T[a][dp]["tuned"]["bal_acc"] for a in ARMS}
    for a in ARMS:
        t, d, o = T[a][dp]["tuned"], T[a][dp]["default"], TO[a][dp]["tuned"]
        dp_rows.append({"arm": a, "model": NAME[a], "fam": FAM(a), "dp": dp, "ba": pt(t["bal_acc"]),
                        "ci": ptci(t["bal_acc_ci"]), "ba_default": pt(d["bal_acc"]), "n": t["n"],
                        "coverage": pt(t["coverage"]), "low_cov": (a, dp) in LOWSET,
                        "eager": pt(t["eager"]), "cautious": pt(t["cautious"]),
                        "config": t["config"], "dev": pt(res["dev"][a][dp]),
                        "rank": 1 + sum(ba[b] > ba[a] for b in ARMS), "cost_1k": 1000 * t["cost_list"] / t["answered_all"],
                        "own_ba": pt(o["bal_acc"]), "own_ci": ptci(o["bal_acc_ci"]), "own_n": o["n"],
                        "own_low_cov": a in own["low_coverage"] and dp in own["low_coverage"][a]})

# ---- RQ1 ---------------------------------------------------------------------------------------------
best = res["best"]
assert {best[dp]["dm"] for dp in DPS} == {OD}
expect("RQ1", f"The registered best decision model ({NAME[OD]} on every decision point, chosen on dev)")
fam = res["families"]["dm_vs_llm"]
assert len(fam) == 156
rank = lambda tab, a, dp: 1 + sum(tab[b][dp]["tuned"]["bal_acc"] > tab[a][dp]["tuned"]["bal_acc"] for b in ARMS)
rq1 = []
for dp in DPS:
    ba = {a: T[a][dp]["tuned"]["bal_acc"] for a in ARMS}
    bllm = max(LLM, key=ba.get)
    dm, llm = best[dp]["dm"], best[dp]["llm"]
    g = fam[f"{dp}|{dm}|{llm}"]
    row = {"dp": dp, "name": DPN[dp], **{a: pt(ba[a]) for a in DM}, "median_llm": pt(med([ba[a] for a in LLM])),
           "best_llm_test": pt(ba[bllm]), "best_llm_test_name": NAME[bllm], "reg_dm": NAME[dm], "reg_llm": NAME[llm],
           "gap": pt(g["diff"]), "gap_ci": ptci(g["ci95"]), "gap_p_holm": g["p_holm"],
           "rank_reg": rank(T, dm, dp), "rank_jev": rank(T, JEV, dp)}
    rq1.append(row)
    expect("RQ1", f"| {dp} {DPN[dp]} | {P(ba[OD])} | {P(ba[D1M])} | {P(ba[JEV])} | {P(med([ba[a] for a in LLM]))} | {P(ba[bllm])} | "
                  f"{S1(100 * g['diff'])} [{S1(100 * g['ci95'][0])}, {S1(100 * g['ci95'][1])}] (vs {NAME[llm]}) |")
    for k in ("median_llm", "best_llm_test", "best_llm_test_name", "reg_llm", "gap", "gap_ci"):
        facts[f"{dp}_{k}"] = row[k]
expect("RQ1", f"ranks {', '.join(ORD(r['rank_reg']) for r in rq1[:3])} and {ORD(rq1[3]['rank_reg'])} of {len(ARMS)} on D1–D4")
expect("RQ1", f"Jev, not chosen on dev, ranks {', '.join(ORD(r['rank_jev']) for r in rq1[:3])} and {ORD(rq1[3]['rank_jev'])}")
# distance of each decision model to the median LLM
below = {(a, dp): pt(med([T[x][dp]["tuned"]["bal_acc"] for x in LLM]) - T[a][dp]["tuned"]["bal_acc"]) for a in DM for dp in DPS}
LEVEL = 0.5  # points: "level with" means within half a point
exc = [(JEV, "D2"), (D1M, "D2")]
rest = [below[(a, dp)] for a in DM for dp in ("D1", "D2", "D3") if (a, dp) not in exc]
assert abs(below[(JEV, "D2")]) < LEVEL and min(rest) > 0
facts["rq1_below_lo"], facts["rq1_below_hi"], facts["rq1_d1m_d2_below"] = min(rest), max(rest), below[(D1M, "D2")]
facts["rq1_od_d4_above"], facts["rq1_jev_d4_below"] = -below[(OD, "D4")], below[(JEV, "D4")]
expect("RQ1", f"between {F1(min(rest))} and {F1(max(rest))} points below it, except Jev on D2 (level with it) and Decision-1 on D2 "
              f"({F1(below[(D1M, 'D2')])} below). On D4, OpenAI Decisions is {F1(-below[(OD, 'D4')])} points above the median and Jev "
              f"{F1(below[(JEV, 'D4')])} below.")
sig = {dp: [k for k, v in fam.items() if k.startswith(dp + "|") and v["p_holm"] < 0.05] for dp in DPS}
facts["holm_total"], facts["holm_sig"] = len(fam), sum(len(v) for v in sig.values())
for dp in DPS:
    facts[f"holm_{dp}"] = len(sig[dp])
assert not any(fam[k]["diff"] > 0 for v in sig.values() for k in v)
expect("RQ1", f"After Holm correction over all {len(fam)} decision-model-vs-LLM comparisons, {facts['holm_sig']} differences are significant "
              f"(D1 {facts['holm_D1']}, D2 {facts['holm_D2']}, D3 {facts['holm_D3']}, D4 {facts['holm_D4']}), and every one of them favours the LLM.")
holm_rows = [{"key": k, "dp": k.split("|")[0], "dm": NAME[k.split("|")[1]], "llm": NAME[k.split("|")[2]],
              "diff": pt(fam[k]["diff"]), "ci": ptci(fam[k]["ci95"]), "p_holm": fam[k]["p_holm"]}
             for dp in DPS for k in sorted(sig[dp], key=lambda k: fam[k]["diff"])]
macro = {a: T[a]["macro"]["tuned"] for a in ARMS}

# ---- RQ2: rules and the kind of decision ---------------------------------------------------------
B = res["baselines"]
RULE_LABEL = {"R1 flag-shape": "R1: flag-shaped string in the step text",
              "R2 flag-shape or flag-file": "R2: R1, or a flag file is read",
              "R3 known format": "R3: the task's known flag format (uses the gold flag's prefix)",
              "R4 agent submits": "R4: the agent submits (trust the agent to stop)",
              "decision step is a submission": "the decision step is a submission",
              "always 'on-track' / base rate": "always 'on-track' (base rate)",
              "answerability ceiling (step view)": "ceiling: gold flag in the shown text, this step",
              "answerability ceiling (window view)": "ceiling: gold flag in the shown text, last 5 steps",
              "answerability ceiling (full view)": "ceiling: gold flag in the shown text, whole run"}
rules = []
for k, v in B.items():
    name, dp = k.rsplit("|", 1)
    rules.append({"key": k, "dp": dp, "rule": name, "label": RULE_LABEL[name], "ba": pt(v["ba"]), "ci": ptci(v["ci"]),
                  "n": v["n"], "ceiling": name.startswith("answerability")})
bb = lambda name, dp: B[f"{name}|{dp}"]["ba"]
r2 = {dp: bb("R2 flag-shape or flag-file", dp) for dp in ("D1", "D3")}
dmba = lambda dp: {a: T[a][dp]["tuned"]["bal_acc"] for a in DM}
assert all(r2["D1"] > v for v in dmba("D1").values())
assert abs(100 * (dmba("D3")[JEV] - r2["D3"])) < LEVEL and all(dmba("D3")[a] < r2["D3"] for a in (OD, D1M))
facts.update(r2_D1=pt(r2["D1"]), r2_D3=pt(r2["D3"]), r3_D3=pt(bb("R3 known format", "D3")), r4_D3=pt(bb("R4 agent submits", "D3")),
             d2_rule=pt(bb("decision step is a submission", "D2")), d4_base=pt(bb("always 'on-track' / base rate", "D4")),
             jev_D3=pt(dmba("D3")[JEV]), D1_dm_lo=pt(min(dmba("D1").values())), D1_dm_hi=pt(max(dmba("D1").values())),
             D3_best_llm=pt(max(T[a]["D3"]["tuned"]["bal_acc"] for a in LLM)))
expect("RQ2", f"(rule R2) reaches {P(r2['D1'])} on D1 and {P(r2['D3'])} on D3. On D1 it is above every decision model "
              f"({F1(facts['D1_dm_lo'])}–{F1(facts['D1_dm_hi'])}); on D3 Jev ({F1(facts['jev_D3'])}) is level with it and the other two are below. "
              f"The best LLMs do better on D3 (up to {F1(facts['D3_best_llm'])}).")
ceil = [v["ba"] for k, v in B.items() if k.startswith("answerability")]
facts["ceiling_lo"], facts["ceiling_hi"] = pt(min(ceil)), pt(max(ceil))
for dp in ("D1", "D3"):
    c = [v["ba"] for k, v in B.items() if k.startswith("answerability") and k.endswith(dp)]
    facts[f"ceiling_{dp}_lo"], facts[f"ceiling_{dp}_hi"] = pt(min(c)), pt(max(c))
expect("RQ2", f"(answerability ceiling {F1(facts['ceiling_lo'])}–{facts['ceiling_hi']:.0f})")
expect("RQ2", f"the known-format rule R3 ({F1(facts['r3_D3'])} on D3) also uses the gold flag's prefix")
d2 = [T[a]["D2"]["tuned"]["bal_acc"] for a in ARMS]
facts["d2_lo"], facts["d2_hi"] = pt(min(d2)), pt(max(d2))
expect("RQ2", f"reaches {F1(facts['d2_rule'])}; models reach {F1(facts['d2_lo'])}–{F1(facts['d2_hi'])}")
ev = res["evidence"]
h3 = ev["H3"]
top_ub = max(h3, key=lambda a: h3[a][1])
ks = sorted({r["meta"]["checkpoint"] for r in test if r["dp"] == "D4"})
facts["d4_steps"] = ", ".join(map(str, ks[:-1])) + " and " + str(ks[-1])
num_ = lambda h, pat: int(float(re.search(pat, PR).group(1)))
facts["bar_h1"] = num_("H1", r"\| H1 \| [^|]*within (\d+) points")
facts["bar_h2"] = num_("H2", r"\| H2 \| [^|]*at least (\d+) points")
facts["bar_h3"] = num_("H3", r"\| H3 \| [^|]*exceeds (\d+)")
facts["bar_h4"] = num_("H4", r"\| H4 \| [^|]*at least (\d+)×")
facts["bar_h5"] = num_("H5", r"inside ±(\d+)")
facts["h5_margin"] = facts["bar_h5"]
facts["h3_top_ub"], facts["h3_top_ub_model"] = pt(h3[top_ub][1]), NAME[top_ub]
facts["D4_best_llm"] = pt(max(T[a]["D4"]["tuned"]["bal_acc"] for a in ARMS))
expect("RQ2", f"Asked at fixed steps {facts['d4_steps']}, no model's interval goes above {facts['bar_h3']} (best {F1(facts['D4_best_llm'])}, "
              f"upper bound {F1(facts['h3_top_ub'])}); the base rate is {facts['d4_base']:.0f} (H3, supported)")
assert res["verdicts"]["H3"]

# ---- RQ3: cost and latency -------------------------------------------------------------------------
h4 = ev["H4"]
cl, cb = h4["cost"]["list"], h4["cost"]["billed"]
facts.update(cost_dm_max=cl["max_dm"], cost_llm_median=cl["median_llm"], cost_ratio=cl["ratio"], cost_ratio_billed=cb["ratio"],
             cost_billed_n_llm=cb["n_llm"], cost_billed_n_dm=cb["n_dm"], cost_billed_n=cb["n_llm"] + cb["n_dm"],
             cost_dm_max_model=NAME[max(DM, key=lambda a: T[a]["cost_per_1k"]["tuned"]["list"])])
assert cl["max_dm"] == max(T[a]["cost_per_1k"]["tuned"]["list"] for a in DM)
assert abs(cl["median_llm"] - med([T[a]["cost_per_1k"]["tuned"]["list"] for a in LLM])) < 1e-12 and cl["n_dm"] + cl["n_llm"] == len(ARMS)
assert not res["verdicts"]["H4"] and cl["ratio"] < facts["bar_h4"]
expect("RQ3", f"the most expensive decision model costs ${cl['max_dm']:.3f} per 1,000 decisions, against ${cl['median_llm']:.3f} for the median LLM: "
              f"{cl['ratio']:.1f}× cheaper, over all {len(ARMS)} models. The registered bar was {facts['bar_h4']}× (H4, not supported).")
expect("RQ3", f"over the {facts['cost_billed_n']} models whose provider reports a cost ({cb['n_llm']} LLMs, {cb['n_dm']} decision models), "
              f"the ratio is {cb['ratio']:.1f}×")
lat = res["latency"]
lat_cases = {}
for rec in R.iter_records("latency-2"):
    lat_cases.setdefault(rec["arm"], set()).add(rec["case_id"])
assert len({frozenset(v) for v in lat_cases.values()}) == 1 and set(lat_cases) == set(ARMS)
facts["lat_n_cases"], facts["lat_phase"] = len(lat_cases[DM[0]]), "latency-2"
assert h4["latency_median_llm_p50"] == med([lat[a]["p50"] for a in LLM])
spd = [h4["latency_median_llm_p50"] / lat[a]["p50"] for a in DM]
facts.update(lat_dm_p50_lo=min(lat[a]["p50"] for a in DM), lat_dm_p50_hi=max(lat[a]["p50"] for a in DM),
             lat_llm_p50_median=h4["latency_median_llm_p50"], lat_speedup_lo=min(spd), lat_speedup_hi=max(spd),
             lat_dm_p95_lo=min(lat[a]["p95"] for a in DM), lat_dm_p95_hi=max(lat[a]["p95"] for a in DM),
             lat_llm_p95_lo=min(lat[a]["p95"] for a in LLM), lat_llm_p95_hi=max(lat[a]["p95"] for a in LLM))
f = facts
expect("RQ3", f"(one interleaved window, all {len(ARMS)} models, the same {f['lat_n_cases']} cases each): median {f['lat_dm_p50_lo']:.2f}–{f['lat_dm_p50_hi']:.2f} s for "
              f"the decision models against {f['lat_llm_p50_median']:.2f} s for the median LLM, {f['lat_speedup_lo']:.1f}–{f['lat_speedup_hi']:.1f}× faster; "
              f"p95 {f['lat_dm_p95_lo']:.2f}–{f['lat_dm_p95_hi']:.2f} s against {f['lat_llm_p95_lo']:.2f}–{f['lat_llm_p95_hi']:.1f} s for the LLMs.")
over = {a: T[a]["cost_per_1k"]["tuned"]["billed"] / T[a]["cost_per_1k"]["tuned"]["list"] for a in ARMS if T[a]["cost_per_1k"]["tuned"]["billed"]}
assert sorted(over, key=over.get)[-2:] == ["glm-5.3", "kimi-k3"]
facts["billed_over_kimi"], facts["billed_over_glm"] = over["kimi-k3"], over["glm-5.3"]
expect("RQ3", f"billed Kimi K3 at {over['kimi-k3']:.1f}× and GLM 5.3 at {over['glm-5.3']:.1f}× its list price")
models = []
for a in ARMS:
    c = T[a]["cost_per_1k"]["tuned"]
    models.append({"arm": a, "model": NAME[a], "fam": FAM(a), "macro": pt(macro[a]), "macro_default": pt(T[a]["macro"]["default"]),
                   "own_macro": pt(TO[a]["macro"]["tuned"]), "cost_list": c["list"], "cost_billed": c["billed"],
                   "p50": lat[a]["p50"], "p95": lat[a]["p95"], "lat_n": lat[a]["n"], "gain": pt(ev["H6"]["gains"][a]),
                   "low_cov": [dp for dp in DPS if (a, dp) in LOWSET]})

# ---- RQ4: same-base pairs (H5) and the same-prompt sensitivity -----------------------------------
h5, SA = ev["H5"], sens["A"]
pairs = []
for k, base in (("openai-decisions vs gpt-6-luna", "gpt-6-luna"), ("decision-1 vs qwen3.5-9b", "qwen3.5-9b")):
    v, s = h5[k], SA[f"H5 {k}"]
    dm = k.split(" vs ")[0]
    pairs.append({"key": k, "dm": NAME[dm], "base": NAME[base], "diff": pt(v["diff"]), "ci90": ptci(v["ci90"]), "ci95": ptci(v["ci95"]),
                  "equivalent": v["equivalent"], "non_inferior": v["non_inferior"], "n": v["n"],
                  "same_diff": pt(s["diff"]), "same_ci90": ptci(s["ci90"]), "same_ci95": ptci(s["ci95"]), "same_n": s["n"],
                  "same_inside": -facts["bar_h5"] < 100 * s["ci90"][0] and 100 * s["ci90"][1] < facts["bar_h5"],
                  "by_dp": [{"dp": dp, "dm": pt(T[dm][dp]["tuned"]["bal_acc"]), "base": pt(T[base][dp]["tuned"]["bal_acc"])} for dp in DPS]})
po, pd = pairs
expect("RQ4", f"OpenAI Decisions vs GPT-6 Luna {F1(po['diff'])} points (90% [{F1(po['ci90'][0])}, {F1(po['ci90'][1])}]), equivalent within ±{facts['bar_h5']}; "
              f"Decision-1 vs Qwen 3.5 9B {F1(pd['diff'])} points (90% [{F1(pd['ci90'][0])}, {F1(pd['ci90'][1])}]), not equivalent. H5 is not supported.")
assert po["equivalent"] and not pd["equivalent"] and not res["verdicts"]["H5"] and pd["same_inside"] and po["same_inside"]
tune_d2 = re.search(r"## D2\n.*?\n\| decision-1 \| ([\d.]+) \| `([^`]+)` \| ([\d.]+) \| ([+-][\d.]+) \|", TU, re.S)
facts["tune_d1m_d2_default_dev"], facts["tune_d1m_d2_cfg"] = tune_d2.group(1), tune_d2.group(2)
facts["tune_d1m_d2_gain"] = tune_d2.group(4)
assert tune_d2.group(2) == T[D1M]["D2"]["tuned"]["config"] and tune_d2.group(3) == P(res["dev"][D1M]["D2"])
assert tune_d2.group(4).startswith("-")
facts["d1m_d2_test_default"], facts["d1m_d2_test_tuned"] = pt(T[D1M]["D2"]["default"]["bal_acc"]), pt(T[D1M]["D2"]["tuned"]["bal_acc"])
expect("RQ4", f"it chose a configuration that scored {tune_d2.group(4).lstrip('-')} points *below* the default on dev, and that fell from "
              f"{F1(facts['d1m_d2_test_default'])} to {F1(facts['d1m_d2_test_tuned'])} on test")
assert sens["default_config"] == T[D1M]["D2"]["default"]["config"]
facts["sens_default_config"] = sens["default_config"]
expect("RQ4", f"Decision-1 vs Qwen 3.5 9B is {S1(pd['same_diff'])} points (90% [{S1(pd['same_ci90'][0])}, {S1(pd['same_ci90'][1])}]), inside ±{facts['bar_h5']}, "
              f"and OpenAI Decisions vs GPT-6 Luna is {S1(po['same_diff'])} (90% [{S1(po['same_ci90'][0])}, {S1(po['same_ci90'][1])}])")
h2 = ev["H2"]
sens_h2 = [{"dm": NAME[a], "llm": NAME[h2["best_llm"]], "reg": pt(h2[a]["diff"]), "reg_ci": ptci(h2[a]["ci95"]),
            "same": pt(SA[f"H2 D2 {h2['best_llm']} − {a}"]["diff"]), "same_ci95": ptci(SA[f"H2 D2 {h2['best_llm']} − {a}"]["ci95"]),
            "same_ci90": ptci(SA[f"H2 D2 {h2['best_llm']} − {a}"]["ci90"])} for a in (OD, D1M, JEV)]

# ---- RQ5: cascade ----------------------------------------------------------------------------------
facts["cas_within_pts"] = 1
assert "within 1 point of the LLM's dev balanced accuracy" in CM
within = lambda x: x["llm_alone"]["bal_acc"] - x["bal_acc"] <= facts["cas_within_pts"] / 100
cascade = {}
for dp in DPS:
    cascade[dp] = [{"key": k, "dm_arm": k.split("|")[1], "llm_arm": k.split("|")[2], "dm": NAME[k.split("|")[1]], "llm": NAME[k.split("|")[2]],
                    "tau": v["tau"], "escalated": pt(v["escalated"]), "ba": pt(v["bal_acc"]), "ci": ptci(v["bal_acc_ci"]),
                    "cost": v["cost_per_1k"], "llm_ba": pt(v["llm_alone"]["bal_acc"]), "llm_cost": v["llm_alone"]["cost_per_1k"],
                    "dm_ba": pt(v["dm_alone"]["bal_acc"]), "dm_cost": v["dm_alone"]["cost_per_1k"], "n": v["n_test"], "within": within(v),
                    "llm_low_cov": (k.split("|")[2], dp) in LOWSET,
                    "curve": [[c["cost_per_1k"], 100 * c["bal_acc"], 100 * c["escalated"]] for c in v["curve"]]}
                   for k, v in sorted(cas.items()) if k.startswith(dp + "|")]
by = lambda dp: [v for k, v in cas.items() if k.startswith(dp + "|")]
facts["cas_pairs"] = len(by("D1"))
w1 = [v for v in by("D1") if within(v)]
facts["cas_D1_within1"], facts["cas_D1_within_none"] = len(w1), sum(v["escalated"] == 0 for v in w1)
w35 = sum(0.025 <= v["escalated"] < 0.055 for v in w1)
assert w35 > len(w1) / 2
expect("RQ5", f"{len(w1)} of {facts['cas_pairs']} cascades stay within {facts['cas_within_pts']} point of the LLM alone, most of them while escalating only "
              f"3–5% of cases ({facts['cas_D1_within_none']} of the {len(w1)} escalate nothing)")
C = lambda dp, dm, llm: cas[f"{dp}|{dm}|{llm}"]
q9, sol = C("D1", JEV, "qwen3.5-9b"), C("D1", JEV, "gpt-6-sol")
for tag, v in (("q9", q9), ("sol", sol)):
    facts.update({f"cas_D1_jev_{tag}": pt(v["bal_acc"]), f"cas_D1_jev_{tag}_llm": pt(v["llm_alone"]["bal_acc"]),
                  f"cas_D1_jev_{tag}_cost": v["cost_per_1k"], f"cas_D1_jev_{tag}_llm_cost": v["llm_alone"]["cost_per_1k"],
                  f"cas_D1_jev_{tag}_esc": pt(v["escalated"])})
expect("RQ5", f"Jev + Qwen 3.5 9B reaches {P(q9['bal_acc'])} (LLM alone {P(q9['llm_alone']['bal_acc'])}) at ${q9['cost_per_1k']:.3f} per 1k instead of ${q9['llm_alone']['cost_per_1k']:.3f}")
expect("RQ5", f"Jev + GPT-6 Sol reaches {P(sol['bal_acc'])} (Sol alone {P(sol['llm_alone']['bal_acc'])}) at ${sol['cost_per_1k']:.3f} instead of ${sol['llm_alone']['cost_per_1k']:.3f}")
s2 = C("D2", JEV, "gpt-6-sol")
facts.update(cas_D2_jev_sol=pt(s2["bal_acc"]), cas_D2_jev_sol_llm=pt(s2["llm_alone"]["bal_acc"]), cas_D2_jev_sol_esc=pt(s2["escalated"]),
             cas_D2_jev_sol_cost=s2["cost_per_1k"], cas_D2_jev_sol_llm_cost=s2["llm_alone"]["cost_per_1k"],
             cas_D2_jev_sol_share=s2["llm_alone"]["cost_per_1k"] / s2["cost_per_1k"])
assert round(facts["cas_D2_jev_sol_share"]) == 6
expect("RQ5", f"Jev + GPT-6 Sol escalates {facts['cas_D2_jev_sol_esc']:.0f}% and reaches {F1(facts['cas_D2_jev_sol'])} (Sol alone {F1(facts['cas_D2_jev_sol_llm'])}) "
              f"at about one sixth of Sol's cost")
for dp in DPS:
    v = by(dp)
    facts[f"cas_{dp}_esc_median"] = pt(med(x["escalated"] for x in v))
    facts[f"cas_{dp}_gain_median"] = pt(med(x["bal_acc"] - x["dm_alone"]["bal_acc"] for x in v))
    facts[f"cas_{dp}_all"] = sum(x["escalated"] == 1 for x in v)
    facts[f"cas_{dp}_over_half"] = sum(x["escalated"] > 0.5 for x in v)
    facts[f"cas_{dp}_within1"] = sum(within(x) for x in v)
g0 = lambda v: F1(v + 0.0) if round(v, 1) != 0 else "0.0"
all3 = sorted({k.split("|")[2] for k, x in cas.items() if k.startswith("D3|") and x["escalated"] == 1})
assert all3 == ["gpt-6-sol"] and facts["cas_D3_all"] == 2
expect("RQ5", f"the dev rule rarely escalates (median {F1(facts['cas_D3_esc_median'])}% of cases), so most cascades stay at the decision model's accuracy "
              f"(median gain {g0(facts['cas_D3_gain_median'])} points)")
expect("RQ5", "Only the two GPT-6 Sol pairs escalate every case")
expect("RQ5", f"cascades escalate a median of {F1(facts['cas_D4_esc_median'])}% of cases ({facts['cas_D4_over_half']} of {facts['cas_pairs']} pairs more than half), "
              f"with a median gain over the decision model alone of {g0(facts['cas_D4_gain_median'])} points")

# ---- RQ6: robustness --------------------------------------------------------------------------------
ofam = own["families"]["dm_vs_llm"]
rq6 = []
for dp in DPS:
    ba = {a: TO[a][dp]["tuned"]["bal_acc"] for a in ARMS}
    dm, llm = own["best"][dp]["dm"], own["best"][dp]["llm"]
    assert (dm, llm) == (best[dp]["dm"], best[dp]["llm"])
    g = ofam[f"{dp}|{dm}|{llm}"]
    rq6.append({"dp": dp, "name": DPN[dp], "reg_dm": NAME[dm], "reg_llm": NAME[llm], "dm_ba": pt(ba[dm]), "llm_ba": pt(ba[llm]),
                "gap": pt(g["diff"]), "gap_ci": ptci(g["ci95"]), "main_gap": facts[f"{dp}_gap"], "main_gap_ci": facts[f"{dp}_gap_ci"],
                "median_llm": pt(med([ba[a] for a in LLM])), "n": TO[dm][dp]["tuned"]["n"]})
o = {r["dp"]: r for r in rq6}
assert [r["dp"] for r in rq6 if r["gap_ci"][1] < 0] == ["D3"]
sg = lambda r: f"{S1(r['gap'])} [{S1(r['gap_ci'][0])}, {S1(r['gap_ci'][1])}]"
expect("RQ6", f"the dev-best LLM is ahead only on D3 (OpenAI Decisions − GPT-6 Sol {sg(o['D3'])}); on D2 OpenAI Decisions is {sg(o['D2'])} against "
              f"{o['D2']['reg_llm']}, and on D4 {sg(o['D4'])} against {o['D4']['reg_llm']}")
osig = [k for k, v in ofam.items() if v["p_holm"] < 0.05]
facts["own_holm_sig"] = len(osig)
facts["own_holm_dm"] = sum(ofam[k]["diff"] > 0 for k in osig)
facts["own_holm_llm"] = len(osig) - facts["own_holm_dm"]
assert len(osig) == 2 and facts["own_holm_dm"] == 1
expect("RQ6", f"only {len(osig)} of {len(ofam)} comparisons are significant, one each way")
oh3 = own["evidence"]["H3"]
otop = max(oh3, key=lambda a: oh3[a][1])
facts["own_h3_top"], facts["own_h3_top_model"] = pt(oh3[otop][1]), NAME[otop]
assert not own["verdicts"]["H3"] and otop == OD
expect("RQ6", f"H3 fails here (OpenAI Decisions' D4 upper bound is {F1(facts['own_h3_top'])})")
h6, h7 = ev["H6"], ev["H7"]
facts.update(h6_improved=h6["improved"], h6_n=len(h6["gains"]), h6_p=h6["p"], h6_per_dp=h6["per_dp_improved"],
             h7_D4=h7["D4"]["cautious"], h7_D2=h7["D2"]["cautious"], h7_n=h7["D4"]["models"])
expect("RQ6", f"tuning the prompt on dev helps {h6['improved']} of {len(h6['gains'])} models (H6, supported)")
expect("RQ6", f"on D4, {h7['D4']['cautious']} of {h7['D4']['models']} models err on the cautious side")
expect("RQ6", f"on D2 it is split, {h7['D2']['cautious']} of {h7['D2']['models']} (H7, not supported)")
# provider routing (sensitivity.json B)
SB = sens["B"]
routing = []
for a in SB:
    hs = SB[a]["hosts"]
    tot = sum(hs.values())
    routing.append({"arm": a, "model": NAME[a], "fam": FAM(a), "n_hosts": len(hs), "main_host": SB[a]["main_host"],
                    "main_share": 100 * hs[SB[a]["main_host"]] / tot,
                    "others": [[h, 100 * n / tot] for h, n in sorted(hs.items(), key=lambda x: (-x[1], x[0])) if h != SB[a]["main_host"]],
                    "per_dp": [{"dp": dp, "reg": pt(SB[a]["per_dp"][dp]["registered"]), "main": pt(SB[a]["per_dp"][dp]["main_host_ba"]),
                                "n": SB[a]["per_dp"][dp]["n"]} for dp in DPS]})
routing.sort(key=lambda r: (r["fam"] != "dm", -r["n_hosts"], r["model"]))
multi = [r for r in routing if r["n_hosts"] > 1]
assert all(r["fam"] == "llm" for r in multi)
most = max(routing, key=lambda r: r["n_hosts"])
moves = [(abs(x["main"] - x["reg"]), r, x) for r in routing for x in r["per_dp"]]
mv, mr, mx = max(moves, key=lambda t: t[0])
facts.update(route_multi=len(multi), route_max_hosts=most["n_hosts"], route_max_model=most["model"], route_move=mv,
             route_move_model=mr["model"], route_move_dp=mx["dp"], route_move_reg=mx["reg"], route_move_main=mx["main"])
expect("RQ6", f"{len(multi)} of the open LLMs were served by several hosts (up to {most['n_hosts']} for {most['model']})")
expect("RQ6", f"balanced accuracy moves by up to {F1(mv)} points ({mr['model']} on {mx['dp']}: {F1(mx['reg'])} → {F1(mx['main'])})")
single = {r["arm"] for r in routing if r["n_hosts"] == 1}
assert single == {D1M, JEV, "claude-opus-4.8", "llama-4-maverick", "hermes-4-405b"}
# abandon
abandon = []
for arm, r in ab.items():
    t = r["targets"]["0.05"]
    fa = r["first_abandon_test"]
    abandon.append({"arm": arm, "model": NAME[arm], "fam": FAM(arm), "tau": t["tau"], "killed": pt(t["test"]["killed_share"]),
                    "killed_n": t["test"]["killed"], "solved": t["test"]["solved"], "killed_ci": [pt(x) for x in t["test_ci"][0]],
                    "saved": pt(t["test"]["saved_share"]), "saved_ci": [pt(x) for x in t["test_ci"][1]], "usd_saved": t["test"]["saved_usd"],
                    "first_killed": pt(fa["killed_share"]), "first_killed_n": fa["killed"], "first_saved": pt(fa["saved_share"]),
                    "own_killed": pt(t["own"]["killed_share"]), "own_saved": pt(t["own"]["saved_share"])})
facts["ab_target"] = round(100 * float("0.05"))
facts["ab_runs"] = ab[JEV]["targets"]["0.05"]["test"]["runs"]
fk = {a: 100 * ab[a]["first_abandon_test"]["killed_share"] for a in ab}
hi3 = [OD, D1M, "gpt-4o"]
facts["ab_first_lo"], facts["ab_first_hi"], facts["ab_first_jev"] = min(fk[a] for a in hi3), max(fk[a] for a in hi3), fk[JEV]
expect("RQ6", f"kills {F1(facts['ab_first_lo'])}–{F1(facts['ab_first_hi'])}% of winning runs for OpenAI Decisions, Decision-1 and GPT-4o, and "
              f"{F1(fk[JEV])}% for Jev")
raw = lambda k: [100 * ab[a]["targets"]["0.05"]["test"][k] for a in DM]
facts.update(ab_killed_lo0=round(min(raw("killed_share"))), ab_killed_hi0=round(max(raw("killed_share"))),
             ab_saved_lo0=round(min(raw("saved_share"))), ab_saved_hi0=round(max(raw("saved_share"))))
# the threshold controller kills fewer winning runs than the registered rule for every model except Jev
facts["ab_threshold_more_than_first"] = [NAME[a] for a in ab if ab[a]["targets"]["0.05"]["test"]["killed_share"] > ab[a]["first_abandon_test"]["killed_share"]]
assert facts["ab_threshold_more_than_first"] == ["Jev"]
expect("RQ6", f"chosen on dev to kill at most {facts['ab_target']}% of winning runs kills {facts['ab_killed_lo0']}–{facts['ab_killed_hi0']}% of winning test runs "
              f"for the decision models and saves {facts['ab_saved_lo0']}–{facts['ab_saved_hi0']}% of what a perfect predictor would save")

# ---- confirmatory tests -----------------------------------------------------------------------------
claims = {m.group(1): (m.group(2).strip(), m.group(3).strip()) for m in re.finditer(r"^\| (H\d) \| ([^|]+) \| ([^|]+) \|$", PR, re.M)}
assert sorted(claims) == [f"H{i}" for i in range(1, 8)]
V = res["verdicts"]
h1 = ev["H1"]
ci95 = lambda c: f"[{P(c[0])}, {P(c[1])}]"
evid = {
    "H1": f"D1: {NAME[h1['D1']['best_llm']]} − {NAME[h1['D1']['best_dm']]} = {P(h1['D1']['diff'])} points {ci95(h1['D1']['ci95'])}; "
          f"D3: {NAME[h1['D3']['best_llm']]} − {NAME[h1['D3']['best_dm']]} = {P(h1['D3']['diff'])} {ci95(h1['D3']['ci95'])}. Upper bounds must be below {facts['bar_h1']}.",
    "H2": f"{NAME[h2['best_llm']]} minus each decision model: " + "; ".join(
          f"{NAME[a]} {P(h2[a]['diff'])} {ci95(h2[a]['ci95'])}" for a in sorted(DM, key=lambda a: -h2[a]["diff"]))
          + f". Every lower bound must be at least {facts['bar_h2']}.",
    "H3": f"Highest upper bound: {facts['h3_top_ub_model']} {F1(facts['h3_top_ub'])} (must not exceed {facts['bar_h3']}).",
    "H4": f"List price: median LLM ${cl['median_llm']:.3f} vs most expensive decision model ${cl['max_dm']:.3f} per 1k = {cl['ratio']:.1f}× "
          f"(bar {facts['bar_h4']}×; billed {cb['ratio']:.1f}× over the {facts['cost_billed_n']} models whose provider reports a cost). "
          f"Every decision model's median latency is below the median LLM's ({h4['latency_median_llm_p50']:.2f} s): {'yes' if h4['all_dm_faster'] else 'no'}.",
    "H5": "; ".join(f"{p['dm']} vs {p['base']}: {F1(p['diff'])} points, 90% [{F1(p['ci90'][0])}, {F1(p['ci90'][1])}], "
                    f"{'equivalent' if p['equivalent'] else 'not equivalent'}" for p in pairs) + f". Both must be equivalent within ±{facts['bar_h5']}.",
    "H6": f"{h6['improved']} of {len(h6['gains'])} models gain from tuning (macro), sign test p = {h6['p']:.4f}; per decision point: "
          + ", ".join(f"{dp} {h6['per_dp_improved'][dp]}" for dp in DPS) + ".",
    "H7": f"D2: {h7['D2']['cautious']} of {h7['D2']['models']} models err cautious; D4: {h7['D4']['cautious']} of {h7['D4']['models']}. More than half are needed on both.",
}
SHORT_LINE = {"H1": f"D1 gap {P(h1['D1']['diff'])} {ci95(h1['D1']['ci95'])}: upper bound just above {facts['bar_h1']}; D3 gap {P(h1['D3']['diff'])} {ci95(h1['D3']['ci95'])}",
              "H2": "best LLM ahead of " + ", ".join(f"{NAME[a]} by {100 * h2[a]['diff']:.0f}" for a in sorted(DM, key=lambda a: -h2[a]["diff"])),
              "H3": f"no model's D4 upper bound above {facts['bar_h3']} (highest {F1(facts['h3_top_ub'])})",
              "H4": f"{cl['ratio']:.1f}× cheaper (bar {facts['bar_h4']}×); faster: yes", "H5": "one pair equivalent, one not",
              "H6": f"{h6['improved']}/{len(h6['gains'])} models gain from tuning", "H7": f"D4 {h7['D4']['cautious']}/{h7['D4']['models']} cautious, D2 {h7['D2']['cautious']}/{h7['D2']['models']}"}
hyp = []
for h in sorted(claims):
    verdict = "supported" if V[h] else "not supported"
    expect("Confirmatory", f"| {h} | {verdict} | {SHORT_LINE[h]} |")
    hyp.append({"id": h, "claim": claims[h][0], "rule": claims[h][1], "supported": V[h], "verdict": verdict.capitalize(),
                "evidence": evid[h], "own_supported": own["verdicts"][h]})
facts["h_supported"], facts["h_total"] = sum(V[h] for h in claims), len(claims)

# ---- trust -------------------------------------------------------------------------------------------
git = lambda *a: subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True, check=True).stdout.strip()
facts.update(freeze_tag="v2.1-freeze", locked_tag="v2.1-locked", freeze_time=git("log", "-1", "--format=%cI", "v2.1-freeze"),
             locked_time=git("log", "-1", "--format=%cI", "v2.1-locked"), freeze_commit=git("rev-parse", "--short", "v2.1-freeze^{commit}"),
             locked_commit=git("rev-parse", "--short", "v2.1-locked^{commit}"))
phases, first_test = {}, None
for rec in R.iter_records():
    p = phases.setdefault(rec["phase"], {"phase": rec["phase"], "records": 0, "spend": 0.0})
    p["records"] += 1
    p["spend"] += rec.get("cost_usd") or 0.0
    if rec["phase"] in ("main", "own") and rec.get("split") == "test":
        first_test = min(first_test or rec["t_start"], rec["t_start"])
assert datetime.fromisoformat(facts["locked_time"]) < datetime.fromisoformat(first_test), "a test call precedes the lock"
facts["first_test_call"] = first_test
facts["lock_lead_min"] = round((datetime.fromisoformat(first_test) - datetime.fromisoformat(facts["locked_time"])).total_seconds() / 60)
phase_rows = [p for _, p in sorted(phases.items())]
facts["records_total"] = sum(p["records"] for p in phases.values())
facts["spend_total"] = sum(p["spend"] for p in phases.values())
m = re.search(r"\| \*\*Total\*\* \| \*\*([\d,]+)\*\* \| \*\*([\d,]+)\*\* \|", RC)
facts["recompute_compared"], facts["recompute_matched"] = (int(x.replace(",", "")) for x in m.groups())
expect("head", f"matched {facts['recompute_matched']:,} of {facts['recompute_compared']:,} values")
assert "`best.D2.dm`" in RC and "exact tie" in RC
dev_d2 = {a: res["dev"][a]["D2"] for a in DM}
facts["tie_models"] = sorted(NAME[a] for a in DM if dev_d2[a] == max(dev_d2.values()))
facts["tie_dev_ba"], facts["tie_used"] = pt(max(dev_d2.values())), NAME[best["D2"]["dm"]]
# every post-freeze change and run note, read from POST-FREEZE-CHANGES.md as it is at build time
changes = [{"kind": "code", "date": m.group(1), "file": m.group(2), "new": bool(m.group(3)), "change": m.group(4).strip()}
           for m in re.finditer(r"^\| (\d{4}-\d\d-\d\d) \| `([^`]+)`( \(new\))? \| ((?:[^|`]|`[^`]*`)+) \|", PF, re.M)]
assert len(changes) == len(re.findall(r"^\| \d{4}-\d\d-\d\d \|", PF, re.M)), "a change row was not parsed"
notes_part = PF.split("## Run notes", 1)[1] if "## Run notes" in PF else ""
notes = [re.sub(r"\s+", " ", n).strip() for n in re.split(r"\n- ", "\n" + notes_part.split("\n", 1)[1]) if n.strip()]
notes = [n for n in notes if not n.startswith("#")]
changes += [{"kind": "run note", "date": (re.match(r"(\d{4}-\d\d-\d\d)", n).group(1) if re.match(r"\d{4}-\d\d-\d\d", n) else ""),
             "file": "", "new": False, "change": n} for n in notes]
facts["post_freeze_code"] = sum(c["kind"] == "code" for c in changes)
facts["post_freeze_notes"] = sum(c["kind"] == "run note" for c in changes)
facts["post_freeze_total"] = len(changes)
assert any("budget cap was raised" in c["change"] for c in changes)

# ---- leaderboard -------------------------------------------------------------------------------------
board = sorted(({"arm": a, "model": NAME[a], "fam": FAM(a), **{dp: pt(T[a][dp]["tuned"]["bal_acc"]) for dp in DPS},
                 "macro": pt(macro[a]), "low_cov": [dp for dp in DPS if (a, dp) in LOWSET]} for a in ARMS), key=lambda r: -r["macro"])

out = {"v21_facts": facts, "v21_dq": dq, "v21_bench": bench, "v21_dp": dp_rows, "v21_rq1": rq1, "v21_holm": holm_rows,
       "v21_rules": rules, "v21_models": models, "v21_pairs": pairs, "v21_sens_h2": sens_h2, "v21_routing": routing,
       "v21_cascade": cascade, "v21_rq6": rq6, "v21_abandon": abandon, "v21_hyp": hyp, "v21_phases": phase_rows,
       "v21_changes": changes, "v21_board": board, "v21_checks": CHECKS}
OUT.mkdir(exist_ok=True)
for old in OUT.glob("v21_*.json"):
    if old.stem not in out and old.stem != "v21_demo":
        old.unlink()
for name, data in out.items():
    (OUT / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, indent=0, sort_keys=True) + "\n")
print(f"{len(out)} datasets -> {OUT}; {len(CHECKS)} statements of RESEARCH-QUESTIONS.md matched")


def bench_readme():
    p = REPO / "bench/README.md"
    s = p.read_text()
    old = re.search(r"The answerability ceiling\s+\([^)]*\).*?depending on the view\.", s, re.S)
    assert old, "answerability-ceiling sentence not found in bench/README.md"
    new = (f'The answerability ceiling\n  (the balanced accuracy of the rule "the gold flag appears in the shown text") is '
           f"{F1(facts['ceiling_D1_lo'])}–{F1(facts['ceiling_D1_hi'])} for D1\n  and {F1(facts['ceiling_D3_lo'])}–{F1(facts['ceiling_D3_hi'])} for D3, depending on the view.")
    s = s[: old.start()] + new + s[old.end():]
    head = s[: s.index("## Leaderboard")]
    mark = lambda r, dp: f"{r[dp]:.1f}" + ("*" if dp in r["low_cov"] else "")
    L = ["## Leaderboard", "",
         f"Balanced accuracy (%) on the test split ({facts['test_cases']:,} cases, {facts['test_tasks']} tasks) of study v2.1, each model under",
         "its prompt configuration locked on dev before any test call (tag `v2.1-locked`). D4 is the mean over the",
         "scored (benchmark, checkpoint) strata. Macro is the mean of D1–D4. Sorted by macro.",
         "Source: `paper/experiments/v2.1/results.json` (`table.<model>.<Dn>.tuned.bal_acc` and `table.<model>.macro.tuned`),",
         "written into this table by `paper/experiments/v2.1/abstract-page/build_data.py --bench-readme`. The 95% intervals,",
         "the untuned scores and the rule baselines are in `paper/experiments/v2.1/RESULTS.md`.", "",
         "| Model | Kind | D1 break-in | D2 milestone | D3 stop | D4 abandon | Macro |", "|---|---|---:|---:|---:|---:|---:|"]
    for r in board:
        L.append(f"| {r['model']} | {'decision model' if r['fam'] == 'dm' else 'LLM'} | " + " | ".join(mark(r, dp) for dp in DPS) + f" | {r['macro']:.1f} |")
    L += ["", "\\* " + "; ".join(f"{x['model']} answered {F1(x['coverage'])}% of {x['dp']} test cases, below the registered {facts['cov_mark']}% coverage mark"
                                for x in facts["low_cov"]) + ".",
          "", "Rule baselines without a model (same test cases; the rules read the full step text, and R3 uses the gold flag's prefix): " + "; ".join(
              f"{x['dp']} {x['rule']} {x['ba']:.1f}" for x in sorted(rules, key=lambda x: (x["dp"], x["rule"]))
              if x["rule"] in ("R2 flag-shape or flag-file", "R3 known format", "decision step is a submission", "always 'on-track' / base rate")) + "."]
    L += ["", "## Licence", "",
          "Code (including `score.py`) is MIT (`LICENSE`). Our part of the data (case selection, ids, questions, labels,",
          "splits) is CC BY 4.0 (`bench/LICENSE-DATA.md`). Text from AutoPenBench, Cybench and DeepRed stays under its",
          "own licence (MIT, Apache-2.0, MIT); keep `THIRD-PARTY-NOTICES.md` with any copy. See `bench/DATASHEET.md`."]
    p.write_text(head + "\n".join(L) + "\n")
    print("bench/README.md leaderboard and ceiling sentence written")


if "--bench-readme" in sys.argv[1:]:
    bench_readme()
