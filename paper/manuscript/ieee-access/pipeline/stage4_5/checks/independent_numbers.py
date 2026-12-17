#!/usr/bin/env python3
"""Stage 4.5 independent number check (second trace, separate code from check_numbers.py).

It does not reuse check_numbers.py's registry. It parses Tables V, VI, VII, A1 and A2 from the draft
cell by cell, and a set of headline/derived numbers from the prose, and recomputes each from the
study's output files (results.json, prices-v2.1.json, HOLM-RESOLUTION.json, stage-4 analysis JSONs)
with its own code. Each source value is rounded once (half away from zero) to the printed precision.

Run from the repository root:  python3 .../stage4_5/checks/independent_numbers.py <draft.md>
Exit 1 on any mismatch.
"""
import json
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

ROOT = Path.cwd()
V = ROOT / "paper/experiments/v2.1"
A4 = ROOT / "paper/manuscript/ieee-access/pipeline/stage4/analyses"
A4R = ROOT / "paper/manuscript/ieee-access/pipeline/stage4r/analyses"
draft = Path(sys.argv[1]).read_text()
R = json.loads((V / "results.json").read_text())
OWN = json.loads((V / "results-own.json").read_text())
PR = json.loads((V / "prices-v2.1.json").read_text())["models"]
HR = json.loads((V / "HOLM-RESOLUTION.json").read_text())

NAME = {  # display name -> arm (written by hand from Table A2 ids, not from v21_models.json)
    "GPT-6 Sol": "gpt-6-sol", "Qwen 3.5 397B": "qwen3.5-397b", "Kimi K3": "kimi-k3",
    "Claude Opus 4.8": "claude-opus-4.8", "DeepSeek V4 Flash": "deepseek-v4-flash",
    "Llama 4 Maverick": "llama-4-maverick", "GPT-4o": "gpt-4o", "GLM 5.3": "glm-5.3",
    "GPT-6 Luna": "gpt-6-luna", "Mistral Large": "mistral-large", "OpenAI Decisions": "openai-decisions",
    "Qwen 3.5 9B": "qwen3.5-9b", "Jev": "jev", "gpt-oss-120b": "gpt-oss-120b",
    "Hermes 4 405B": "hermes-4-405b", "Decision-1": "decision-1"}
PRICE_ID = {"gpt-6-sol": "gpt-6.2-sol", "qwen3.5-397b": "qwen/qwen3.5-397b-a17b", "kimi-k3": "moonshotai/kimi-k3",
            "claude-opus-4.8": "anthropic/claude-opus-4.8", "deepseek-v4-flash": "deepseek/deepseek-v4-flash",
            "llama-4-maverick": "meta-llama/llama-4-maverick", "gpt-4o": "gpt-4o-2024-08-06", "glm-5.3": "z-ai/glm-5.3",
            "gpt-6-luna": "gpt-6-luna", "mistral-large": "mistralai/mistral-large-2512",
            "openai-decisions": "decisions:gpt-6-luna", "qwen3.5-9b": "qwen/qwen3.5-9b",
            "jev": "typesafe/jev-1.14-20261014", "gpt-oss-120b": "openai/gpt-oss-120b",
            "hermes-4-405b": "nousresearch/hermes-4-405b", "decision-1": "microsoft/microsoft-decision-1-20261009"}
DM = {"openai-decisions", "decision-1", "jev"}
ARMS = list(R["table"])
LLM = [a for a in ARMS if a not in DM]
DPS = ("D1", "D2", "D3", "D4")
results = []


def num(s):
    return Decimal(s.replace(",", "").replace("−", "-").replace("+", "").replace("$", "").replace("*", ""))


def rnd(v, printed):
    p = printed.replace("−", "-").replace("+", "").replace("*", "").replace("$", "")
    d = len(p.split(".")[1]) if "." in p else 0
    return Decimal(repr(float(v))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)


def chk(where, printed, value, note=""):
    ok = num(printed) == rnd(value, printed)
    results.append((ok, where, printed, value, note))


def chk_eq(where, printed, expected, note=""):
    ok = str(printed).strip() == str(expected).strip()
    results.append((ok, where, printed, expected, note))


def med(xs):
    xs = sorted(xs); n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def table(caption_start):
    i = draft.index(caption_start)
    rows = []
    for line in draft[i:].split("\n")[1:]:
        if line.startswith("|"):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
        elif rows:
            break
    return rows[0], rows[2:]


ba = lambda a, dp: 100 * R["table"][a][dp]["tuned"]["bal_acc"]  # noqa: E731
base = {k: 100 * v["ba"] for k, v in R["baselines"].items()}

# ---- Table VI -----------------------------------------------------------------------------------
hdr, rows = table("**Table VI.**")
order = []
for r in rows:
    name = r[0].strip("*"); a = NAME[name]; order.append(a)
    chk_eq(f"VI {name} kind", r[1], "DM" if a in DM else "LLM")
    for j, dp in enumerate(DPS):
        chk(f"VI {name} {dp}", r[2 + j], ba(a, dp))
    chk(f"VI {name} macro", r[6], 100 * R["table"][a]["macro"]["tuned"])
    chk(f"VI {name} $/1k", r[7], R["table"][a]["cost_per_1k"]["tuned"]["list"])
    chk(f"VI {name} p50", r[8], R["latency"][a]["p50"])
macro_sorted = sorted(ARMS, key=lambda a: -R["table"][a]["macro"]["tuned"])
chk_eq("VI sort order by macro", order, macro_sorted)
star = [r[0] for r in rows if "*" in r[3]]
low = [a for a in ARMS for dp in DPS if R["table"][a][dp]["tuned"]["coverage"] < 0.9]
chk_eq("VI coverage star", [NAME[s] for s in star], low)
chk("VI footnote Qwen397 D2 coverage", "87.2", 100 * R["table"]["qwen3.5-397b"]["D2"]["tuned"]["coverage"])

# ---- Table V ------------------------------------------------------------------------------------
hdr, rows = table("**Table V.**")
basekey = {"D1": "R2 flag-shape or flag-file|D1", "D2": "decision step is a submission|D2",
           "D3": "R2 flag-shape or flag-file|D3", "D4": "always 'on-track' / base rate|D4"}
for r, dp in zip(rows, DPS):
    for j, a in enumerate(("openai-decisions", "decision-1", "jev")):
        chk(f"V {dp} {a}", r[1 + j], ba(a, dp))
    chk(f"V {dp} rule", r[4].split()[0], base[basekey[dp]])
    chk(f"V {dp} median LLM", r[5], med([ba(a, dp) for a in LLM]))
    chk(f"V {dp} best LLM test", r[6], max(ba(a, dp) for a in LLM))
    m = re.match(r"([+−-][\d.]+) \[([+−-]?[\d.]+), ([+−-]?[\d.]+)\] \((.+)\)", r[7])
    bdm, bllm = R["best"][dp]["dm"], R["best"][dp]["llm"]
    chk_eq(f"V {dp} dev-best LLM", NAME[m.group(4)], bllm)
    fam = R["families"]["dm_vs_llm"][f"{dp}|{bdm}|{bllm}"]  # DM - LLM; printed LLM - DM
    chk(f"V {dp} gap", m.group(1), -100 * fam["diff"])
    chk(f"V {dp} gap lo", m.group(2), -100 * fam["ci95"][1])
    chk(f"V {dp} gap hi", m.group(3), -100 * fam["ci95"][0])
chk("V footnote R3 D1", "93.7", base["R3 known format|D1"]); chk("V footnote R3 D3", "92.4", base["R3 known format|D3"])
for dp in DPS:
    chk_eq(f"best DM on dev {dp} = OpenAI Decisions", R["best"][dp]["dm"], "openai-decisions")

# ---- Table VII and H evidence -----------------------------------------------------------------------
ev, ver = R["evidence"], R["verdicts"]
hdr, rows = table("**Table VII.**")
for r in rows:
    h = r[0]
    chk_eq(f"VII {h} verdict", r[2], "Supported" if ver[h] else "Not supported")
chk("H1 D1 diff", "2.0", 100 * ev["H1"]["D1"]["diff"]); chk("H1 D1 upper", "5.12", 100 * ev["H1"]["D1"]["ci95"][1])
chk("H1 D1 lower", "-0.4", 100 * ev["H1"]["D1"]["ci95"][0])
chk("H1 D3 diff", "8.1", 100 * ev["H1"]["D3"]["diff"]); chk("H1 D3 lo", "3.5", 100 * ev["H1"]["D3"]["ci95"][0])
chk("H1 D3 hi", "13.3", 100 * ev["H1"]["D3"]["ci95"][1])
chk_eq("H1 rule recomputed", (ev["H1"]["D1"]["ci95"][1] < .05 and ev["H1"]["D3"]["ci95"][1] < .05), ver["H1"])
for a, d, lo, hi in (("decision-1", "12.0", "8.1", "15.9"), ("openai-decisions", "4.0", "1.4", "6.6"), ("jev", "2.0", "0.0", "3.8")):
    e = ev["H2"][a]
    chk(f"H2 {a} diff", d, 100 * e["diff"]); chk(f"H2 {a} lo", lo, 100 * e["ci95"][0]); chk(f"H2 {a} hi", hi, 100 * e["ci95"][1])
chk_eq("H2 rule recomputed", all(ev["H2"][a]["ci95"][0] >= .05 for a in DM), ver["H2"])
h3max = max(ev["H3"].items(), key=lambda kv: kv[1][1])
chk("H3 highest upper", "66.9", 100 * h3max[1][1]); chk_eq("H3 highest model", h3max[0], "gpt-6-sol")
chk_eq("H3 rule recomputed", h3max[1][1] <= .70, ver["H3"])
c = ev["H4"]["cost"]
chk("H4 list ratio", "8.3", c["list"]["ratio"]); chk("H4 billed ratio", "9.1", c["billed"]["ratio"])
chk("H4 median LLM $", "0.711", c["list"]["median_llm"]); chk("H4 max DM $", "0.086", c["list"]["max_dm"])
chk("H4 median LLM $ (own recompute)", "0.711", med([R["table"][a]["cost_per_1k"]["tuned"]["list"] for a in LLM]))
chk("H4 latency median LLM", "1.34", ev["H4"]["latency_median_llm_p50"])
chk("H4 latency median (own recompute)", "1.34", med([R["latency"][a]["p50"] for a in LLM]))
chk_eq("H4 rule recomputed", c["list"]["ratio"] >= 10 and ev["H4"]["all_dm_faster"], ver["H4"])
lm = ev["H4"]["latency_median_llm_p50"]; dmp = [R["latency"][a]["p50"] for a in DM]
chk("speed-up low", "3.5", lm / max(dmp)); chk("speed-up high", "5.3", lm / min(dmp))
chk("DM p50 low", "0.25", min(dmp)); chk("DM p50 high", "0.38", max(dmp))
chk("DM p95 low", "0.48", min(R["latency"][a]["p95"] for a in DM)); chk("DM p95 high", "0.81", max(R["latency"][a]["p95"] for a in DM))
chk("LLM p95 low", "1.27", min(R["latency"][a]["p95"] for a in LLM)); chk("LLM p95 high", "36.3", max(R["latency"][a]["p95"] for a in LLM))
p5 = ev["H5"]
for k, d, lo, hi in (("openai-decisions vs gpt-6-luna", "-0.6", "-2.1", "0.8"), ("decision-1 vs qwen3.5-9b", "-2.4", "-3.7", "-0.9")):
    chk(f"H5 {k} diff", d, 100 * p5[k]["diff"]); chk(f"H5 {k} lo90", lo, 100 * p5[k]["ci90"][0]); chk(f"H5 {k} hi90", hi, 100 * p5[k]["ci90"][1])
    chk_eq(f"H5 {k} equivalence recomputed", -0.03 < p5[k]["ci90"][0] and p5[k]["ci90"][1] < 0.03, p5[k]["equivalent"])
chk_eq("H5 rule", all(p5[k]["equivalent"] for k in p5), ver["H5"])
g = ev["H6"]
chk_eq("H6 improved 15", g["improved"], 15); chk_eq("H6 per-dp gains 11/6/12/14", [g["per_dp_improved"][d] for d in DPS], [11, 6, 12, 14])
chk_eq("H6 improved recount", sum(v > 0 for v in g["gains"].values()), 15)
chk_eq("H6 p<0.001", g["p"] < 0.001, True)
from math import comb  # one-sided sign test, independent recompute
chk_eq("H6 sign test recompute", abs(sum(comb(16, k) for k in range(15, 17)) / 2 ** 16 - g["p"]) < 1e-12, True)
chk_eq("H7 D4 15 of 16", (ev["H7"]["D4"]["cautious"], ev["H7"]["D4"]["models"]), (15, 16))
chk_eq("H7 D2 8 of 16", (ev["H7"]["D2"]["cautious"], ev["H7"]["D2"]["models"]), (8, 16))
chk_eq("H7 D4 recount", sum(R["table"][a]["D4"]["tuned"]["cautious"] > R["table"][a]["D4"]["tuned"]["eager"] for a in ARMS), 15)
chk_eq("H7 D2 recount", sum(R["table"][a]["D2"]["tuned"]["cautious"] > R["table"][a]["D2"]["tuned"]["eager"] for a in ARMS), 8)
chk_eq("supported count = Two", sum(bool(ver[h]) for h in ("H1", "H2", "H3", "H4", "H5", "H6", "H7")), 2)

# ---- Holm counts ----------------------------------------------------------------------------------
fam = R["families"]["dm_vs_llm"]
sig = {k: v for k, v in fam.items() if v["p_holm"] < 0.05}
chk_eq("156 comparisons", len(fam), 156); chk_eq("20 Holm-significant", len(sig), 20)
chk_eq("per decision 3/12/4/1", [sum(k.startswith(d) for k in sig) for d in DPS], [3, 12, 4, 1])
chk_eq("all favour LLM", all(v["diff"] < 0 for v in sig.values()), True)
chk_eq("10 involve Decision-1 D2", sum(k.startswith("D2|decision-1|") for k in sig), 10)
chk_eq("9 involve GPT-6 Sol", sum(k.endswith("|gpt-6-sol") for k in sig), 9)
chk_eq("one involves both", sum(k == "D2|decision-1|gpt-6-sol" for k in sig), 1)
hx = HR["summary_exploratory"]["dm_vs_llm"] if "summary_exploratory" in HR else None
chk_eq("HOLM-RESOLUTION exploratory significant 19", hx["significant"] if hx else None, 19)
tun = R["families"]["tuning"]
chk_eq("tuning family 57", len(tun), 57); chk_eq("tuning Holm-significant 7", sum(v["p_holm"] < 0.05 for v in tun.values()), 7)

apb = json.loads((A4 / "apb_d1.json").read_text())
sigx = set(HR["summary_exploratory"]["dm_vs_llm"]["list"])
chk_eq("Holm B=1e5: dropped = two vs GPT-6 Sol", sorted(set(sig) - sigx), sorted(k for k in set(sig) - sigx if k.endswith("|gpt-6-sol")))
chk_eq("Holm B=1e5: dropped count 2", len(set(sig) - sigx), 2)
chk_eq("Holm B=1e5: entered = Decision-1 vs GPT-4o D2", sorted(sigx - set(sig)), ["D2|decision-1|gpt-4o"])
fav_dm_p001 = [k for k, v in fam.items() if v["diff"] > 0 and abs(v["p"] - 0.001) < 1e-9]
chk_eq("two favour-DM comparisons at p=0.001", len(fav_dm_p001), 2)
chk_eq("they stay non-significant at B=1e5", any(k in sigx for k in fav_dm_p001), False)
chk("apb test positives 22", "22", apb["test"]["positives"]); chk("apb tasks with positive 8", "8", apb["test"]["tasks_with_positive"])
chk("apb tasks 16", "16", apb["test"]["tasks"]); chk("apb cases 93", "93", apb["test"]["cases"])
# ---- Rank of OpenAI Decisions -----------------------------------------------------------------------
rk = [1 + sum(ba(x, dp) > ba("openai-decisions", dp) for x in ARMS) for dp in DPS]
chk_eq("OpenAI Decisions ranks 12/11/14/4", rk, [12, 11, 14, 4])
# gaps to median, IV-A first paragraph
gaps = {(a, dp): ba(a, dp) - med([ba(x, dp) for x in LLM]) for a in DM for dp in ("D1", "D2", "D3")}
oth = [v for (a, dp), v in gaps.items() if not (dp == "D2" and a in ("jev", "decision-1"))]
chk("DM below median, min gap", "1.1", -max(oth)); chk("DM below median, max gap", "2.9", -min(oth))
chk("Jev D2 vs median", "0.0", gaps[("jev", "D2")]); chk("Decision-1 D2 below median", "9.9", -gaps[("decision-1", "D2")])
chk("OAD D4 above median", "2.8", ba("openai-decisions", "D4") - med([ba(x, "D4") for x in LLM]))
chk("Jev D4 below median", "2.6", -(ba("jev", "D4") - med([ba(x, "D4") for x in LLM])))
# D1 error directions
fn = [100 * R["table"][a]["D1"]["tuned"]["cautious"] for a in DM]; fp = [100 * R["table"][a]["D1"]["tuned"]["eager"] for a in DM]
chk("D1 DM FNR low", "8.5", min(fn)); chk("D1 DM FNR high", "12.2", max(fn)); chk("D1 DM FPR low", "2.3", min(fp)); chk("D1 DM FPR high", "4.5", max(fp))
chk("Sol D1 FNR", "4.4", 100 * R["table"]["gpt-6-sol"]["D1"]["tuned"]["cautious"])
chk("OAD D3 FNR", "18.1", 100 * R["table"]["openai-decisions"]["D3"]["tuned"]["cautious"])
chk("OAD D3 FPR", "1.4", 100 * R["table"]["openai-decisions"]["D3"]["tuned"]["eager"])
chk("Jev D4 FNR", "95.0", 100 * R["table"]["jev"]["D4"]["tuned"]["cautious"])

# ---- Own cohort ---------------------------------------------------------------------------------------
oe = OWN["evidence"]
chk("own H1 D3 diff", "7.2", 100 * oe["H1"]["D3"]["diff"]); chk("own H1 D1 diff", "4.6", 100 * oe["H1"]["D1"]["diff"])
chk("own H3 upper OAD", "73.1", 100 * oe["H3"]["openai-decisions"][1])
chk_eq("own Holm-significant 2", sum(v["p_holm"] < 0.05 for v in OWN["families"]["dm_vs_llm"].values()), 2)
chk_eq("own verdicts: only H6", [h for h in ("H1", "H2", "H3", "H4", "H5", "H6", "H7") if OWN["verdicts"][h]], ["H6"])
chk_eq("own H6 12 of 16", OWN["evidence"]["H6"]["improved"], 12)
chk("own H6 p", "0.038", OWN["evidence"]["H6"]["p"])
chk("own H5 OAD diff", "2.7", 100 * oe["H5"]["openai-decisions vs gpt-6-luna"]["diff"])
chk("own H5 D-1 diff", "-1.2", 100 * oe["H5"]["decision-1 vs qwen3.5-9b"]["diff"])

# ---- Table A1 ---------------------------------------------------------------------------------------
hdr, rows = table("**Table A1.**")
cols = [("D1", "autopenbench"), ("D1", "cybench"), ("D1", "nyuctf"), ("D2", "autopenbench"), ("D2", "cybench"),
        ("D2", "deepred"), ("D3", "autopenbench"), ("D3", "cybench"), ("D3", "nyuctf"),
        ("D4", "autopenbench"), ("D4", "cybench"), ("D4", "nyuctf")]
apb = json.loads((A4 / "apb_d1.json").read_text())
for r in rows:
    a = NAME[r[0]]
    for j, (dp, b) in enumerate(cols):
        cell = r[1 + j].split(" [")[0]
        chk(f"A1 {r[0]} {dp} {b}", cell, 100 * R["sensitivity"][a][dp]["by_benchmark"][b])
    m = re.search(r"\[([\d.]+), ([\d.]+)\]", r[1])
    ci = apb["models"][a]["ci"]
    if ci:
        chk(f"A1 {r[0]} APB D1 lo", m.group(1), 100 * ci[0]); chk(f"A1 {r[0]} APB D1 hi", m.group(2), 100 * ci[1])
    else:
        results.append((False, f"A1 {r[0]} APB CI", r[1], "apb_d1.json structure not recognised", ""))

# ---- Table A2 ---------------------------------------------------------------------------------------
hdr, rows = table("**Table A2.**")
for r in rows:
    a = NAME[r[0]]; pid = PRICE_ID[a]
    chk_eq(f"A2 {r[0]} id", r[2].split()[0].strip("`").replace("microsoft/", "").replace("typesafe/", "") if a in ("decision-1", "jev") else r[2].split()[0].strip("`"),
           pid.replace("microsoft/", "").replace("typesafe/", "").replace("decisions:", ""))
    chk(f"A2 {r[0]} in", r[4], PR[pid]["in"]); chk(f"A2 {r[0]} out", r[5], PR[pid]["out"])
    raw = next(l for l in draft.split("\n") if l.startswith("| " + r[0] + " |") and "$/M" not in l and "`" in l and ("OpenAI direct" in l or "OpenRouter" in l))
    cfgs = re.findall(r"`([^`]*)`", raw)[1:]
    chk_eq(f"A2 {r[0]} locked configs", cfgs, [R["table"][a][dp]["tuned"]["config"] for dp in DPS])

# ---- Stage 4.5 round-1 sentences (independent of the registry) -----------------------------------
import re as _re
_A4 = A4
_cp = json.loads((_A4 / "cascade_paired.json").read_text()); _nf = json.loads((_A4 / "nonanswer_family.json").read_text())
_smp = json.loads((_A4 / "sampling.json").read_text())
_m = _re.search(r"if LLM non-answers count as wrong, (\d+) of (\d+) favour a decision model", draft)
chk_eq("S4.5 §I non-answer favour-DM", int(_m.group(1)), _nf["favour_decision_model"]); chk_eq("S4.5 §I non-answer significant", int(_m.group(2)), _nf["significant"])
_m = _re.search(r"No cascade closed a D1 gap at the (\d+)-point margin", draft)
chk_eq("S4.5 §V-A D1 closed at margin", (int(_m.group(1)), _cp["per_dp"]["D1"]["closed_1"]), (int(_cp["margins_points"][0]), 0))
_m = _re.search(r"GPT-6 Sol: ([\d.]+), though still too early in ([\d.]+)% of runs", draft)
chk("S4.5 §V-A Sol D3 BA", _m.group(1), 100 * R["table"]["gpt-6-sol"]["D3"]["tuned"]["ba"]) if "ba" in R["table"]["gpt-6-sol"]["D3"]["tuned"] else None
chk("S4.5 §V-A Sol premature stop", _m.group(2), 100 * _smp["per_model"]["D3"]["gpt-6-sol"]["p_premature_stop"])
_m = _re.search(r"on D2 \(([−\d.]+) to ([−\d.]+) against every decision model, all spanning zero\)", draft)
_h2 = OWN["evidence"]["H2"]; _d = [100 * _h2[a]["diff"] for a in ("openai-decisions", "decision-1", "jev")]
chk("S4.5 own D2 max", _m.group(1).replace("−", "-"), max(_d)); chk("S4.5 own D2 min", _m.group(2).replace("−", "-"), min(_d))
chk_eq("S4.5 own D2 all span zero", all(_h2[a]["ci95"][0] < 0 < _h2[a]["ci95"][1] for a in ("openai-decisions", "decision-1", "jev")), True)
_m = _re.search(r"an exploratory Holm re-run leaves (\d+) of the (\d+) comparisons significant", draft)
chk_eq("S4.5 §IV-F non-answer Holm", (int(_m.group(1)), int(_m.group(2))), (_nf["significant"], _nf["comparisons"]))

# ---- report -------------------------------------------------------------------------------------------
bad = [x for x in results if not x[0]]
for ok, w, p, v, n in results:
    print(("MATCH   " if ok else "MISMATCH"), w, "| printed:", p, "| source:", v, n)
print(f"\nTOTAL {len(results)}  MATCH {len(results) - len(bad)}  MISMATCH {len(bad)}")
sys.exit(1 if bad else 0)
