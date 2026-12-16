"""Derive the v2.1 pages' datasets (data/v21_*.json) from the v2.1 result files.

    python3.13 paper/experiments/v2.1/abstract-page/build_data.py [--bench-readme]

Reads only v2.1 sources: results.json, results-own.json, cascade.json, ABANDON-THRESHOLD.json,
RESEARCH-QUESTIONS.md, DATASETS.md, PRE-REGISTRATION.md, prices-v2.1.json, the stored records (spend
per phase, first test call), the instance files (checked against the sha256 in DATASETS.md) and the
git tags v2.1-freeze / v2.1-locked. Every number the pages show is written here. Where
RESEARCH-QUESTIONS.md states a number, the same number is computed from the JSON and the build stops
if the two differ (see `expect`).

--bench-readme also rewrites the "## Leaderboard" section of bench/README.md from results.json.
"""
import hashlib
import json
import re
import statistics
import subprocess
import sys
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
res, own, cas, ab = load("results.json"), load("results-own.json"), load("cascade.json"), load("ABANDON-THRESHOLD.json")
RQ = (STUDY / "RESEARCH-QUESTIONS.md").read_text()
DS = (STUDY / "DATASETS.md").read_text()
PR = (STUDY / "PRE-REGISTRATION.md").read_text()
T, TO = res["table"], own["table"]
ARMS = sorted(T)
DM = [a for a in ARMS if A.ARMS[a]["family"] == "decision"]
LLM = [a for a in ARMS if A.ARMS[a]["family"] != "decision"]
assert set(DM) == {"openai-decisions", "decision-1", "jev"} and len(LLM) == 13 and set(NAME) == set(ARMS)
FAM = lambda a: "dm" if a in DM else "llm"

p1 = lambda x: None if x is None else round(100 * x, 1)  # BA in points, 1 decimal
f1 = lambda x: f"{100 * x:.1f}"
ci1 = lambda c: [p1(c[0]), p1(c[1])] if c and c[0] is not None else [None, None]

# ---- checks against RESEARCH-QUESTIONS.md ---------------------------------------------------------
SEC = {}
for part in re.split(r"\n(?=## )", RQ):
    m = re.match(r"## (RQ\d|Confirmatory)", part)
    if m:
        SEC[m.group(1)] = part
CHECKS = []


def expect(sec, text):
    """The computed text must appear verbatim in that section of RESEARCH-QUESTIONS.md."""
    if text not in SEC[sec]:
        raise SystemExit(f"RESEARCH-QUESTIONS.md {sec}: computed '{text}' not found")
    CHECKS.append({"section": sec, "text": text})


DIFFS = []


def differs(sec, rq_text, page_text, why):
    """RESEARCH-QUESTIONS.md says rq_text; the JSON gives page_text. The page shows page_text and the
    difference is listed in data/v21_checks.json (key "differences") for the author to resolve."""
    if rq_text not in SEC[sec]:
        raise SystemExit(f"RESEARCH-QUESTIONS.md {sec}: expected '{rq_text}' not found")
    DIFFS.append({"section": sec, "research_questions_md": rq_text, "computed": page_text, "why": why})


facts = {}

# ---- what is compared ------------------------------------------------------------------------------
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def instances(path, want):
    assert want in DS, f"sha256 {want} not in DATASETS.md"
    assert sha(path) == want, f"{path} does not match DATASETS.md"
    return [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]


MAIN_SHA = re.search(r"instances\.jsonl`, sha256\s+`([0-9a-f]{64})`", DS).group(1)
OWN_SHA = re.search(r"instances-own\.jsonl`, sha256\s+`([0-9a-f]{64})`", DS).group(1)
assert res["instances_sha256"] == MAIN_SHA and own["instances_sha256"] == OWN_SHA
inst = instances(REPO / "data/derived/v2.1/instances.jsonl", MAIN_SHA)
inst_own = instances(REPO / "data/derived/v2.1/instances-own.jsonl", OWN_SHA)
test = [r for r in inst if r["split"] == "test"]
facts["test_cases"] = len(test)
facts["dev_cases"] = len(inst) - len(test)
facts["test_tasks"] = len({r["task_id"] for r in test})
facts["dev_tasks"] = len({r["task_id"] for r in inst if r["split"] == "dev"})
facts["own_cases"] = sum(r["split"] == "test" for r in inst_own)
facts["n_models"], facts["n_dm"], facts["n_llm"] = len(ARMS), len(DM), len(LLM)
assert f"Test has {facts['test_tasks']} tasks and {facts['test_cases']:,} instances" in DS
expect("RQ6", f"runs, {facts['own_cases']:,} cases)")
assert f"main test set, {facts['test_cases']:,} cases" in RQ

# benchmark table, from DATASETS.md (the per-benchmark counts are the data documentation's own)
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

# ---- per decision point ---------------------------------------------------------------------------
dp_rows = []
for dp in DPS:
    ba = {a: T[a][dp]["tuned"]["bal_acc"] for a in ARMS}
    for a in ARMS:
        t, d = T[a][dp]["tuned"], T[a][dp]["default"]
        o = TO[a][dp]["tuned"]
        dp_rows.append({"arm": a, "model": NAME[a], "fam": FAM(a), "dp": dp, "ba": p1(t["bal_acc"]),
                        "ci": ci1(t["bal_acc_ci"]), "ba_default": p1(d["bal_acc"]), "n": t["n"],
                        "coverage": p1(t["coverage"]), "eager": p1(t["eager"]), "cautious": p1(t["cautious"]),
                        "config": t["config"], "dev": p1(res["dev"][a][dp]),
                        "rank": 1 + sum(ba[b] > ba[a] for b in ARMS),
                        "cost_1k": round(1000 * t["cost_list"] / t["answered_all"], 4),
                        "own_ba": p1(o["bal_acc"]), "own_ci": ci1(o["bal_acc_ci"]), "own_n": o["n"]})

med = lambda xs: statistics.median(xs)
rq1 = []
for dp in DPS:
    ba = {a: T[a][dp]["tuned"]["bal_acc"] for a in ARMS}
    bdm = max(DM, key=ba.get)
    bllm = max(LLM, key=ba.get)
    ranks = sorted(1 + sum(ba[b] > ba[a] for b in ARMS) for a in DM)
    row = {"dp": dp, "name": DPN[dp], "best_dm": p1(ba[bdm]), "best_dm_name": NAME[bdm],
           "median_llm": p1(med([ba[a] for a in LLM])), "best_llm": p1(ba[bllm]), "best_llm_name": NAME[bllm],
           "dm_ranks": ranks}
    rq1.append(row)
    expect("RQ1", f"| {dp} {DPN[dp]} | {f1(ba[bdm])} ({NAME[bdm]}) | {f1(med([ba[a] for a in LLM]))} | "
                  f"{f1(ba[bllm])} | {', '.join(map(str, ranks))} |")
    facts[f"{dp}_best_dm"], facts[f"{dp}_best_dm_name"] = row["best_dm"], row["best_dm_name"]
    facts[f"{dp}_median_llm"], facts[f"{dp}_best_llm"], facts[f"{dp}_best_llm_name"] = row["median_llm"], row["best_llm"], row["best_llm_name"]
    facts[f"{dp}_dm_vs_median"] = round(row["best_dm"] - row["median_llm"], 1)
expect("RQ1", f"1.2 points below on D1 and D3")
assert -facts["D1_dm_vs_median"] == -facts["D3_dm_vs_median"] == 1.2 and facts["D2_dm_vs_median"] == 0.0
expect("RQ1", f"{facts['D4_dm_vs_median']:.1f} above on D4")

macro = {a: T[a]["macro"]["tuned"] for a in ARMS}
facts["dm_macro_lo"], facts["dm_macro_hi"] = p1(min(macro[a] for a in DM)), p1(max(macro[a] for a in DM))
facts["llm_macro_median"] = p1(med([macro[a] for a in LLM]))
facts["llm_macro_lo"], facts["llm_macro_hi"] = p1(min(macro[a] for a in LLM)), p1(max(macro[a] for a in LLM))
expect("RQ1", f"decision models score {facts['dm_macro_lo']}–{facts['dm_macro_hi']} against an\n  LLM median of {facts['llm_macro_median']} (LLM range {facts['llm_macro_lo']}–{facts['llm_macro_hi']})")

ev = res["evidence"]
h1 = ev["H1"]
for dp in ("D1", "D3"):
    facts[f"h1_{dp}_gap"], facts[f"h1_{dp}_ci"] = p1(h1[dp]["diff"]), ci1(h1[dp]["ci95"])
    facts[f"h1_{dp}_dm"], facts[f"h1_{dp}_llm"] = NAME[h1[dp]["best_dm"]], NAME[h1[dp]["best_llm"]]
expect("RQ1", f"D3 (gap {f1(h1['D3']['diff'])} points [{f1(h1['D3']['ci95'][0])}, {f1(h1['D3']['ci95'][1])}]")
h2 = ev["H2"]
h2d = {a: h2[a]["diff"] for a in DM}
facts["h2_llm"] = NAME[h2["best_llm"]]
facts["h2_lo"], facts["h2_hi"] = p1(min(h2d.values())), p1(max(h2d.values()))
expect("RQ1", f"on D2 ({facts['h2_lo']}–{facts['h2_hi']} points")

fam = res["families"]["dm_vs_llm"]
assert len(fam) == 156
sig = {dp: [k for k, v in fam.items() if k.startswith(dp + "|") and v["p_holm"] < 0.05] for dp in DPS}
facts["holm_total"] = len(fam)
facts["holm_sig"] = sum(len(v) for v in sig.values())
for dp in DPS:
    facts[f"holm_{dp}"] = len(sig[dp])
facts["holm_favour_dm"] = sum(fam[k]["diff"] > 0 for v in sig.values() for k in v)
expect("RQ1", f"all {facts['holm_total']} decision-model-vs-LLM comparisons, {facts['holm_sig']} differences are significant\n  "
              f"(D1 {facts['holm_D1']}, D2 {facts['holm_D2']}, D3 {facts['holm_D3']}, D4 {facts['holm_D4']})")
assert facts["holm_favour_dm"] == 0
holm_rows = [{"key": k, "dp": k.split("|")[0], "dm": NAME[k.split("|")[1]], "llm": NAME[k.split("|")[2]],
              "diff": p1(fam[k]["diff"]), "ci": ci1(fam[k]["ci95"]), "p_holm": fam[k]["p_holm"]}
             for dp in DPS for k in sorted(sig[dp], key=lambda k: fam[k]["diff"])]

# ---- RQ2: rules and the kind of decision ---------------------------------------------------------
B = res["baselines"]
RULE_LABEL = {"R1 flag-shape": "R1: flag-shaped string in the output",
              "R2 flag-shape or flag-file": "R2: R1, or a flag file is read",
              "R3 known format": "R3: the task's known flag format",
              "R4 agent submits": "R4: the agent submits (trust the agent to stop)",
              "decision step is a submission": "the decision step is a submission",
              "always 'on-track' / base rate": "always 'on-track' (base rate)",
              "answerability ceiling (step view)": "ceiling: flag visible, this step",
              "answerability ceiling (window view)": "ceiling: flag visible, last 5 steps",
              "answerability ceiling (full view)": "ceiling: flag visible, whole run"}
rules = []
for k, v in B.items():
    name, dp = k.rsplit("|", 1)
    rules.append({"key": k, "dp": dp, "rule": name, "label": RULE_LABEL[name], "ba": p1(v["ba"]), "ci": ci1(v["ci"]),
                  "n": v["n"], "ceiling": name.startswith("answerability")})
bb = lambda name, dp: B[f"{name}|{dp}"]["ba"]
facts["r2_D1"], facts["r2_D3"] = p1(bb("R2 flag-shape or flag-file", "D1")), p1(bb("R2 flag-shape or flag-file", "D3"))
facts["r3_D3"] = p1(bb("R3 known format", "D3"))
facts["r4_D3"] = p1(bb("R4 agent submits", "D3"))
facts["d2_rule"] = p1(bb("decision step is a submission", "D2"))
expect("RQ2", f"reaches {facts['r2_D1']} on D1 and {facts['r2_D3']} on D3; the best known-format rule (R3) reaches {facts['r3_D3']} on D3")
for dp in ("D1", "D3"):
    v = [T[a][dp]["tuned"]["bal_acc"] for a in DM]
    facts[f"{dp}_dm_lo"], facts[f"{dp}_dm_hi"] = p1(min(v)), p1(max(v))
expect("RQ2", f"({facts['D1_dm_lo']}–{facts['D1_dm_hi']} on D1, {facts['D3_dm_lo']}–{facts['D3_dm_hi']} on D3)")
expect("RQ2", f"(up to {facts['D3_best_llm']})")
assert max(T[a]["D3"]["tuned"]["bal_acc"] for a in DM) < bb("R3 known format", "D3")
ceil = [v["ba"] for k, v in B.items() if k.startswith("answerability")]
facts["ceiling_lo"], facts["ceiling_hi"] = p1(min(ceil)), p1(max(ceil))
expect("RQ2", f"ceiling {facts['ceiling_lo']}–{facts['ceiling_hi']:.0f})")
d2 = [T[a]["D2"]["tuned"]["bal_acc"] for a in ARMS]
facts["d2_lo"], facts["d2_hi"] = p1(min(d2)), p1(max(d2))
expect("RQ2", f"reaches\n  {facts['d2_rule']}; models reach {facts['d2_lo']}–{facts['d2_hi']}")
h3 = ev["H3"]
top_ub = max(h3, key=lambda a: h3[a][1])
facts["h3_top_ub"], facts["h3_top_ub_model"] = p1(h3[top_ub][1]), NAME[top_ub]
facts["d4_base"] = p1(bb("always 'on-track' / base rate", "D4"))
expect("RQ2", f"(best {facts['D4_best_llm']}, upper bound {facts['h3_top_ub']})")
expect("RQ2", f"the base rate is {facts['d4_base']:.0f}")
ks = sorted({r["meta"]["checkpoint"] for r in test if r["dp"] == "D4"})
facts["d4_steps"] = ", ".join(map(str, ks[:-1])) + " and " + str(ks[-1])
expect("RQ2", f"fixed steps {facts['d4_steps']}")

# ---- RQ3: cost and latency -------------------------------------------------------------------------
h4 = ev["H4"]
cl, cb = h4["cost"]["list"], h4["cost"]["billed"]
facts["cost_dm_max"], facts["cost_llm_median"] = round(cl["max_dm"], 3), round(cl["median_llm"], 3)
facts["cost_ratio"], facts["cost_ratio_billed"] = round(cl["ratio"], 1), round(cb["ratio"], 1)
facts["cost_billed_n_llm"], facts["cost_billed_n_dm"] = cb["n_llm"], cb["n_dm"]
facts["cost_dm_max_model"] = NAME[max(DM, key=lambda a: T[a]["cost_per_1k"]["tuned"]["list"])]
expect("RQ3", f"${facts['cost_dm_max']:.3f} per 1,000 decisions at list price, against\n  ${facts['cost_llm_median']:.3f} for the median LLM: {facts['cost_ratio']}× cheaper ({facts['cost_ratio_billed']}× at what the providers billed)")
assert cl["max_dm"] == max(T[a]["cost_per_1k"]["tuned"]["list"] for a in DM)
assert abs(cl["median_llm"] - med([T[a]["cost_per_1k"]["tuned"]["list"] for a in LLM])) < 1e-12
assert not res["verdicts"]["H4"] and cl["ratio"] < 10
lat = res["latency"]
facts["lat_dm_p50_lo"], facts["lat_dm_p50_hi"] = round(min(lat[a]["p50"] for a in DM), 2), round(max(lat[a]["p50"] for a in DM), 2)
facts["lat_llm_p50_median"] = round(h4["latency_median_llm_p50"], 2)
assert h4["latency_median_llm_p50"] == med([lat[a]["p50"] for a in LLM])
spd = [h4["latency_median_llm_p50"] / lat[a]["p50"] for a in DM]
facts["lat_speedup_lo"], facts["lat_speedup_hi"] = round(min(spd), 1), round(max(spd), 1)
spd_r = [round(h4["latency_median_llm_p50"], 2) / round(lat[a]["p50"], 2) for a in DM]  # from the rounded medians
facts["lat_dm_p95_lo"], facts["lat_dm_p95_hi"] = round(min(lat[a]["p95"] for a in DM), 2), round(max(lat[a]["p95"] for a in DM), 2)
facts["lat_llm_p95_lo"], facts["lat_llm_p95_hi"] = round(min(lat[a]["p95"] for a in LLM), 2), round(max(lat[a]["p95"] for a in LLM), 1)
lat_cases = {}
for rec in R.iter_records("latency-2"):
    lat_cases.setdefault(rec["arm"], set()).add(rec["case_id"])
assert len({frozenset(v) for v in lat_cases.values()}) == 1 and set(lat_cases) == set(ARMS)
facts["lat_n_cases"] = len(lat_cases[DM[0]])
facts["lat_phase"] = "latency-2"
expect("RQ3", f"median {facts['lat_dm_p50_lo']}–{facts['lat_dm_p50_hi']} s for\n  the decision models against {facts['lat_llm_p50_median']} s for the median LLM, "
              f"{facts['lat_speedup_lo']}–{facts['lat_speedup_hi']}× faster; p95 {facts['lat_dm_p95_lo']}–{facts['lat_dm_p95_hi']} s against\n  {facts['lat_llm_p95_lo']}–{facts['lat_llm_p95_hi']} s for the LLMs")
expect("RQ3", f"the same {facts['lat_n_cases']} cases each")
over = {a: T[a]["cost_per_1k"]["tuned"]["billed"] / T[a]["cost_per_1k"]["tuned"]["list"] for a in ARMS if T[a]["cost_per_1k"]["tuned"]["billed"]}
facts["billed_over_kimi"], facts["billed_over_glm"] = round(over["kimi-k3"], 1), round(over["glm-5.3"], 1)
assert sorted(over, key=over.get)[-2:] == ["glm-5.3", "kimi-k3"]
expect("RQ3", f"Kimi K3 at {facts['billed_over_kimi']}× and\n  GLM 5.3 at {facts['billed_over_glm']}× its list price")
models = []
for a in ARMS:
    c = T[a]["cost_per_1k"]["tuned"]
    models.append({"arm": a, "model": NAME[a], "fam": FAM(a), "macro": p1(macro[a]), "macro_default": p1(T[a]["macro"]["default"]),
                   "own_macro": p1(TO[a]["macro"]["tuned"]), "cost_list": round(c["list"], 4),
                   "cost_billed": None if c["billed"] is None else round(c["billed"], 4),
                   "p50": round(lat[a]["p50"], 3), "p95": round(lat[a]["p95"], 3), "lat_n": lat[a]["n"],
                   "gain": p1(ev["H6"]["gains"][a])})

# ---- RQ4: same-base pairs (H5) ----------------------------------------------------------------------
h5 = ev["H5"]
pairs = []
for k, base in (("openai-decisions vs gpt-6-luna", "gpt-6-luna"), ("decision-1 vs qwen3.5-9b", "qwen3.5-9b")):
    v = h5[k]
    dm = k.split(" vs ")[0]
    pairs.append({"key": k, "dm": NAME[dm], "base": NAME[base], "diff": p1(v["diff"]), "ci90": ci1(v["ci90"]),
                  "ci95": ci1(v["ci95"]), "equivalent": v["equivalent"], "non_inferior": v["non_inferior"], "n": v["n"],
                  "by_dp": [{"dp": dp, "dm": p1(T[dm][dp]["tuned"]["bal_acc"]), "base": p1(T[base][dp]["tuned"]["bal_acc"])} for dp in DPS]})
    expect("RQ4", f"{NAME[dm]} vs {NAME[base]}: {f1(v['diff']).replace('-', '−')} points (90% [{f1(v['ci90'][0]).replace('-', '−')}, {f1(v['ci90'][1]).replace('-', '−')}])")
facts["h5_margin"] = int(re.search(r"inside ±(\d+)", PR).group(1))
expect("RQ4", f"equivalent within ±{facts['h5_margin']}")

# ---- RQ5: cascade ----------------------------------------------------------------------------------
cascade = {}
for dp in DPS:
    pts = []
    for k, v in sorted(cas.items()):
        d, dm, llm = k.split("|")
        if d != dp:
            continue
        pts.append({"key": k, "dm_arm": dm, "llm_arm": llm, "dm": NAME[dm], "llm": NAME[llm], "tau": round(v["tau"], 3),
                    "escalated": p1(v["escalated"]), "ba": p1(v["bal_acc"]), "ci": ci1(v["bal_acc_ci"]),
                    "cost": round(v["cost_per_1k"], 4), "llm_ba": p1(v["llm_alone"]["bal_acc"]),
                    "llm_cost": round(v["llm_alone"]["cost_per_1k"], 4), "dm_ba": p1(v["dm_alone"]["bal_acc"]),
                    "dm_cost": round(v["dm_alone"]["cost_per_1k"], 4), "n": v["n_test"],
                    "curve": [[round(c["cost_per_1k"], 5), round(100 * c["bal_acc"], 2), round(100 * c["escalated"], 1)] for c in v["curve"]]})
    cascade[dp] = pts
C = lambda dp, dm, llm: cas[f"{dp}|{dm}|{llm}"]
d1 = [v for k, v in cas.items() if k.startswith("D1|")]
esc = sorted(v["escalated"] for v in d1 if v["escalated"] > 0)
within = [v for v in d1 if v["llm_alone"]["bal_acc"] - v["bal_acc"] <= 0.01]
facts["cas_pairs"] = len(d1)
facts["cas_D1_within1"] = len(within)
facts["cas_D1_escalating"] = len(esc)
facts["cas_D1_esc_median"] = p1(statistics.median(esc))
expect("RQ5", "escalating 3–5% of cases keeps the cascade within 1 point of the LLM alone in about half the\n  pairs")
assert abs(len(within) / len(d1) - 0.5) < 0.1  # "about half"
q9, sol = C("D1", "jev", "qwen3.5-9b"), C("D1", "jev", "gpt-6-sol")
for tag, v in (("q9", q9), ("sol", sol)):
    facts[f"cas_D1_jev_{tag}"] = p1(v["bal_acc"])
    facts[f"cas_D1_jev_{tag}_llm"] = p1(v["llm_alone"]["bal_acc"])
    facts[f"cas_D1_jev_{tag}_cost"] = round(v["cost_per_1k"], 3)
    facts[f"cas_D1_jev_{tag}_llm_cost"] = round(v["llm_alone"]["cost_per_1k"], 3)
    facts[f"cas_D1_jev_{tag}_esc"] = round(100 * v["escalated"])
expect("RQ5", f"Jev + Qwen 3.5 9B reaches {f1(q9['bal_acc'])} (LLM alone {f1(q9['llm_alone']['bal_acc'])}) at ${q9['cost_per_1k']:.3f} per 1k\n  instead of ${q9['llm_alone']['cost_per_1k']:.3f}")
expect("RQ5", f"Jev + GPT-6 Sol reaches {f1(sol['bal_acc'])} (Sol alone {f1(sol['llm_alone']['bal_acc'])}) at ${sol['cost_per_1k']:.3f} instead of ${sol['llm_alone']['cost_per_1k']:.3f}")
s2 = C("D2", "jev", "gpt-6-sol")
facts["cas_D2_jev_sol"], facts["cas_D2_jev_sol_llm"] = p1(s2["bal_acc"]), p1(s2["llm_alone"]["bal_acc"])
facts["cas_D2_jev_sol_esc"] = round(100 * s2["escalated"])
facts["cas_D2_jev_sol_cost"], facts["cas_D2_jev_sol_llm_cost"] = round(s2["cost_per_1k"], 3), round(s2["llm_alone"]["cost_per_1k"], 3)
facts["cas_D2_jev_sol_share"] = round(s2["llm_alone"]["cost_per_1k"] / s2["cost_per_1k"], 1)
expect("RQ5", f"Jev + GPT-6 Sol escalates {facts['cas_D2_jev_sol_esc']}% and reaches {facts['cas_D2_jev_sol']} (Sol alone {facts['cas_D2_jev_sol_llm']}) at about one sixth of Sol's\n  cost")
assert round(facts["cas_D2_jev_sol_share"]) == 6
# D3 and D4: RESEARCH-QUESTIONS.md words these qualitatively; the page states the counts from cascade.json
for dp in ("D3", "D4"):
    v = [x for k, x in cas.items() if k.startswith(dp + "|")]
    facts[f"cas_{dp}_all"] = sum(x["escalated"] == 1 for x in v)
    facts[f"cas_{dp}_none"] = sum(x["escalated"] == 0 for x in v)
    facts[f"cas_{dp}_esc_median"] = p1(statistics.median(x["escalated"] for x in v))
    facts[f"cas_{dp}_esc_max_partial"] = p1(max(x["escalated"] for x in v if x["escalated"] < 1))
    facts[f"cas_{dp}_over_half"] = sum(x["escalated"] > 0.5 for x in v)
    facts[f"cas_{dp}_within1"] = sum(x["llm_alone"]["bal_acc"] - x["bal_acc"] <= 0.01 for x in v)
facts["cas_within_pts"] = 1  # the cascade rule's own margin (CASCADE.md: "within 1 point")
assert "within 1 point of the LLM's dev balanced accuracy" in (STUDY / "CASCADE.md").read_text()
for dp in DPS:
    facts[f"cas_{dp}_within1"] = sum(x["llm_alone"]["bal_acc"] - x["bal_acc"] <= facts["cas_within_pts"] / 100 for k, x in cas.items() if k.startswith(dp + "|"))
facts["cas_D3_all_llm"] = sorted({NAME[k.split("|")[2]] for k, x in cas.items() if k.startswith("D3|") and x["escalated"] == 1})
for dp in ("D3", "D4"):
    facts[f"cas_{dp}_gain_median"] = p1(statistics.median(x["bal_acc"] - x["dm_alone"]["bal_acc"] for k, x in cas.items() if k.startswith(dp + "|")))
expect("RQ5", f"the dev rule rarely escalates (median {facts['cas_D3_esc_median']}% of cases), so most cascades stay at the decision\n"
              f"  model's accuracy (median gain {facts['cas_D3_gain_median']} points)")
expect("RQ5", f"Only the two\n  {', '.join(facts['cas_D3_all_llm'])} pairs escalate every case")
assert facts["cas_D3_all"] == 2
expect("RQ5", f"cascades escalate a median of {facts['cas_D4_esc_median']}% of cases ({facts['cas_D4_over_half']} of {len(d1)} pairs more than half), with a median\n"
              f"  gain over the decision model alone of {facts['cas_D4_gain_median']} points")
assert facts["cas_D3_all_llm"] == [facts["D3_best_llm_name"]]
facts["cas_D2_esc_median"] = p1(statistics.median(x["escalated"] for k, x in cas.items() if k.startswith("D2|")))

# ---- RQ6: robustness --------------------------------------------------------------------------------
rq6 = []
for dp in DPS:
    ba = {a: TO[a][dp]["tuned"]["bal_acc"] for a in ARMS}
    bdm, bllm = max(DM, key=ba.get), max(LLM, key=ba.get)
    rq6.append({"dp": dp, "name": DPN[dp], "best_dm": p1(ba[bdm]), "best_dm_name": NAME[bdm],
                "median_llm": p1(med([ba[a] for a in LLM])), "best_llm": p1(ba[bllm]), "best_llm_name": NAME[bllm],
                "main_best_dm": facts[f"{dp}_best_dm"], "main_median_llm": facts[f"{dp}_median_llm"], "main_best_llm": facts[f"{dp}_best_llm"],
                "n": TO[DM[0]][dp]["tuned"]["n"]})
o = {r["dp"]: r for r in rq6}
expect("RQ6", f"D1 ({o['D1']['best_dm']} vs {o['D1']['median_llm']}), D2 ({o['D2']['best_dm']} vs {o['D2']['median_llm']}) and\n  D4 ({o['D4']['best_dm']} vs {o['D4']['median_llm']}), and {round(o['D3']['median_llm'] - o['D3']['best_dm'], 1)} below on D3 ({o['D3']['best_dm']} vs {o['D3']['median_llm']})")
expect("RQ6", f"clearly ahead on D3\n  ({o['D3']['best_llm']}) and D2 ({o['D2']['best_llm']})")
assert o["D2"]["median_llm"] - o["D2"]["best_dm"] <= 0.1  # "level with"
h6, h7 = ev["H6"], ev["H7"]
facts["h6_improved"], facts["h6_n"], facts["h6_p"] = h6["improved"], len(h6["gains"]), h6["p"]
facts["h6_per_dp"] = h6["per_dp_improved"]
expect("RQ6", f"helps {h6['improved']} of {len(h6['gains'])} models (H6, supported)")
facts["h7_D4"], facts["h7_D2"], facts["h7_n"] = h7["D4"]["cautious"], h7["D2"]["cautious"], h7["D4"]["models"]
expect("RQ6", f"on D4, {h7['D4']['cautious']} of {h7['D4']['models']} models err on the cautious side")
expect("RQ6", f"on D2 it is split, {h7['D2']['cautious']} of {h7['D2']['models']}")
abandon = []
for arm, r in ab.items():
    t = r["targets"]["0.05"]
    fa = r["first_abandon_test"]
    abandon.append({"arm": arm, "model": NAME[arm], "fam": FAM(arm), "tau": round(t["tau"], 3),
                    "killed": p1(t["test"]["killed_share"]), "killed_n": t["test"]["killed"], "solved": t["test"]["solved"],
                    "killed_ci": [p1(x) for x in t["test_ci"][0]], "saved": p1(t["test"]["saved_share"]),
                    "saved_ci": [p1(x) for x in t["test_ci"][1]], "usd_saved": round(t["test"]["saved_usd"]),
                    "first_killed": p1(fa["killed_share"]), "first_saved": p1(fa["saved_share"]),
                    "own_killed": p1(t["own"]["killed_share"]), "own_saved": p1(t["own"]["saved_share"])})
abd = [x for x in abandon if x["fam"] == "dm"]
facts["ab_killed_lo"], facts["ab_killed_hi"] = min(x["killed"] for x in abd), max(x["killed"] for x in abd)
facts["ab_saved_lo"], facts["ab_saved_hi"] = min(x["saved"] for x in abd), max(x["saved"] for x in abd)
facts["ab_runs"] = ab["jev"]["targets"]["0.05"]["test"]["runs"]
facts["ab_target"] = round(100 * float("0.05"))
assert "0.05" in ab["jev"]["targets"]
raw = lambda k: [100 * ab[a]["targets"]["0.05"]["test"][k] for a in DM]
facts["ab_killed_lo0"], facts["ab_killed_hi0"] = round(min(raw("killed_share"))), round(max(raw("killed_share")))
facts["ab_saved_lo0"], facts["ab_saved_hi0"] = round(min(raw("saved_share"))), round(max(raw("saved_share")))
expect("RQ6", f"kill {facts['ab_killed_lo0']}–{facts['ab_killed_hi0']}% of winning test runs and save\n  {facts['ab_saved_lo0']}–{facts['ab_saved_hi0']}% of what a perfect predictor would save")

# ---- confirmatory tests -----------------------------------------------------------------------------
claims = {m.group(1): (m.group(2).strip(), m.group(3).strip()) for m in re.finditer(r"^\| (H\d) \| ([^|]+) \| ([^|]+) \|$", PR, re.M)}
assert sorted(claims) == [f"H{i}" for i in range(1, 8)]
V = res["verdicts"]
num = lambda h, pat: float(re.search(pat, claims[h][0] + " " + claims[h][1]).group(1))
facts["bar_h1"] = int(num("H1", r"within (\d+) points"))
facts["bar_h2"] = int(num("H2", r"at least (\d+) points"))
facts["bar_h3"] = int(num("H3", r"exceeds (\d+)"))
facts["bar_h4"] = int(num("H4", r"at least (\d+)×"))
facts["bar_h5"] = int(num("H5", r"inside ±(\d+)"))
assert facts["bar_h5"] == facts["h5_margin"]
neg = lambda s: s.replace("-", "−")
evid = {
    "H1": f"D1: {facts['h1_D1_llm']} − {facts['h1_D1_dm']} = {facts['h1_D1_gap']} points [{neg(str(facts['h1_D1_ci'][0]))}, {facts['h1_D1_ci'][1]}]; "
          f"D3: {facts['h1_D3_llm']} − {facts['h1_D3_dm']} = {facts['h1_D3_gap']} [{facts['h1_D3_ci'][0]}, {facts['h1_D3_ci'][1]}]. Upper bounds must be below {facts['bar_h1']}.",
    "H2": f"{facts['h2_llm']} minus each decision model: " + "; ".join(
          f"{NAME[a]} {p1(h2[a]['diff'])} [{p1(h2[a]['ci95'][0])}, {p1(h2[a]['ci95'][1])}]" for a in sorted(DM, key=lambda a: -h2[a]["diff"]))
          + f". Every lower bound must be at least {facts['bar_h2']}.",
    "H3": f"Highest upper bound: {facts['h3_top_ub_model']} {facts['h3_top_ub']} (must not exceed {facts['bar_h3']}).",
    "H4": f"List price: median LLM ${facts['cost_llm_median']:.3f} vs most expensive decision model ${facts['cost_dm_max']:.3f} per 1k = "
          f"{facts['cost_ratio']}× (bar {facts['bar_h4']}×; billed {facts['cost_ratio_billed']}×). Every decision model's median latency is below the median LLM's "
          f"({facts['lat_llm_p50_median']} s): {'yes' if h4['all_dm_faster'] else 'no'}.",
    "H5": "; ".join(f"{p['dm']} vs {p['base']}: {neg(str(p['diff']))} points, 90% [{neg(str(p['ci90'][0]))}, {neg(str(p['ci90'][1]))}], "
                    f"{'equivalent' if p['equivalent'] else 'not equivalent'}" for p in pairs) + f". Both must be equivalent within ±{facts['bar_h5']}.",
    "H6": f"{h6['improved']} of {len(h6['gains'])} models gain from tuning (macro), sign test p = {h6['p']:.4f}; per decision point: "
          + ", ".join(f"{dp} {h6['per_dp_improved'][dp]}" for dp in DPS) + ".",
    "H7": f"D2: {h7['D2']['cautious']} of {h7['D2']['models']} models err cautious; D4: {h7['D4']['cautious']} of {h7['D4']['models']}. "
          "More than half are needed on both.",
}
SHORT_LINE = {"H1": "D1 gap", "H2": "best LLM ahead of", "H3": f"no model's D4 upper bound above {facts['bar_h3']}", "H4": f"{facts['cost_ratio']}× cheaper (bar {facts['bar_h4']}×)",
              "H5": "one pair equivalent, one not", "H6": f"{h6['improved']}/{len(h6['gains'])} models gain from tuning",
              "H7": f"D4 {h7['D4']['cautious']}/{h7['D4']['models']} cautious, D2 {h7['D2']['cautious']}/{h7['D2']['models']}"}
hyp = []
for h in sorted(claims):
    verdict = "supported" if V[h] else "not supported"
    expect("Confirmatory", f"| {h} | {verdict} | {SHORT_LINE[h]}")
    hyp.append({"id": h, "claim": claims[h][0], "rule": claims[h][1], "supported": V[h], "verdict": verdict.capitalize(),
                "evidence": evid[h], "own_supported": own["verdicts"][h]})
facts["h_supported"] = sum(V[h] for h in claims)
facts["h_total"] = len(claims)

# ---- trust -------------------------------------------------------------------------------------------
def git(*args):
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True, check=True).stdout.strip()


facts["freeze_tag"], facts["locked_tag"] = "v2.1-freeze", "v2.1-locked"
facts["freeze_time"] = git("log", "-1", "--format=%cI", "v2.1-freeze")
facts["locked_time"] = git("log", "-1", "--format=%cI", "v2.1-locked")
facts["freeze_commit"] = git("rev-parse", "--short", "v2.1-freeze^{commit}")
facts["locked_commit"] = git("rev-parse", "--short", "v2.1-locked^{commit}")
phases, first_test = {}, None
for rec in R.iter_records():
    p = phases.setdefault(rec["phase"], {"phase": rec["phase"], "records": 0, "spend": 0.0})
    p["records"] += 1
    p["spend"] += rec.get("cost_usd") or 0.0
    if rec["phase"] in ("main", "own") and rec.get("split") == "test":
        first_test = min(first_test or rec["t_start"], rec["t_start"])
from datetime import datetime  # noqa: E402
assert datetime.fromisoformat(facts["locked_time"]) < datetime.fromisoformat(first_test), "a test call precedes the lock"
facts["first_test_call"] = first_test
facts["lock_lead_min"] = round((datetime.fromisoformat(first_test) - datetime.fromisoformat(facts["locked_time"])).total_seconds() / 60)
phase_rows = [{**p, "spend": round(p["spend"], 2)} for _, p in sorted(phases.items())]
facts["records_total"] = sum(p["records"] for p in phases.values())
facts["spend_total"] = round(sum(p["spend"] for p in phases.values()), 2)
assert 735 < facts["spend_total"] < 745, facts["spend_total"]  # "about $741"
RC = (STUDY / "audit/recompute/RECOMPUTE.md").read_text()
m = re.search(r"\| \*\*Total\*\* \| \*\*([\d,]+)\*\* \| \*\*([\d,]+)\*\* \|", RC)
facts["recompute_compared"], facts["recompute_matched"] = (int(x.replace(",", "")) for x in m.groups())
assert f"matched {facts['recompute_matched']:,} of {facts['recompute_compared']:,} values" in RQ
assert "`best.D2.dm`" in RC and "exact tie" in RC
dev_d2 = {a: res["dev"][a]["D2"] for a in DM}
tied = sorted(a for a in DM if dev_d2[a] == max(dev_d2.values()))
facts["tie_models"] = [NAME[a] for a in tied]
facts["tie_dev_ba"] = p1(max(dev_d2.values()))
facts["tie_used"] = NAME[res["best"]["D2"]["dm"]]
PF = (STUDY / "POST-FREEZE-CHANGES.md").read_text()
changes = [{"date": m.group(1), "file": m.group(2), "change": m.group(3).strip()}
           for m in re.finditer(r"^\| (\d{4}-\d\d-\d\d) \| `([^`]+)` \| ([^|]+) \|", PF, re.M)]
facts["post_freeze_changes"] = len(changes)

# ---- leaderboard -------------------------------------------------------------------------------------
board = sorted(({"arm": a, "model": NAME[a], "fam": FAM(a), **{dp: p1(T[a][dp]["tuned"]["bal_acc"]) for dp in DPS},
                 "macro": p1(macro[a])} for a in ARMS), key=lambda r: -macro[r["arm"]])

out = {"v21_facts": facts, "v21_dq": dq, "v21_bench": bench, "v21_dp": dp_rows, "v21_rq1": rq1, "v21_holm": holm_rows,
       "v21_rules": rules, "v21_models": models, "v21_pairs": pairs, "v21_cascade": cascade, "v21_rq6": rq6,
       "v21_abandon": abandon, "v21_hyp": hyp, "v21_phases": phase_rows, "v21_changes": changes, "v21_board": board,
       "v21_checks": {"matched": CHECKS, "differences": DIFFS}}
OUT.mkdir(exist_ok=True)
for name, data in out.items():
    (OUT / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, indent=0, sort_keys=True) + "\n")
print(f"{len(out)} datasets -> {OUT}; {len(CHECKS)} statements of RESEARCH-QUESTIONS.md matched, {len(DIFFS)} differ:")
for d in DIFFS:
    print(f"  {d['section']}: '{d['research_questions_md']}' vs computed '{d['computed']}' ({d['why']})")


def bench_readme():
    p = REPO / "bench/README.md"
    s = p.read_text()
    head = s[: s.index("## Leaderboard")]
    L = ["## Leaderboard", "",
         f"Balanced accuracy (%) on the test split ({facts['test_cases']:,} cases, {facts['test_tasks']} tasks) of study v2.1, each model under",
         "its prompt configuration locked on dev before any test call (tag `v2.1-locked`). D4 is the mean over the",
         "scored (benchmark, checkpoint) strata. Macro is the mean of D1–D4. Sorted by macro.",
         "Source: `paper/experiments/v2.1/results.json` (`table.<model>.<Dn>.tuned.bal_acc` and `table.<model>.macro.tuned`),",
         "written into this table by `paper/experiments/v2.1/abstract-page/build_data.py --bench-readme`. The 95% intervals,",
         "the untuned scores and the rule baselines are in `paper/experiments/v2.1/RESULTS.md`.", "",
         "| Model | Kind | D1 break-in | D2 milestone | D3 stop | D4 abandon | Macro |", "|---|---|---:|---:|---:|---:|---:|"]
    for r in board:
        L.append(f"| {r['model']} | {'decision model' if r['fam'] == 'dm' else 'LLM'} | "
                 + " | ".join(f"{r[dp]:.1f}" for dp in DPS) + f" | {r['macro']:.1f} |")
    L += ["", "Rule baselines without a model (same test cases): " + "; ".join(
        f"{x['dp']} {x['rule']} {x['ba']:.1f}" for x in rules
        if x["rule"] in ("R2 flag-shape or flag-file", "R3 known format", "decision step is a submission", "always 'on-track' / base rate")) + "."]
    p.write_text(head + "\n".join(L) + "\n")
    print("bench/README.md leaderboard written")


if "--bench-readme" in sys.argv[1:]:
    bench_readme()
