"""Derive the v2 page's datasets from the repo (results.json, episodes, instances, records)."""
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(sys.argv[1])
OUT = Path(__file__).parent / "data"
sys.path.insert(0, str(REPO / "code"))
from v2 import arms as A, figures as F, instances as I, records as R, schema  # noqa: E402

res = json.loads((REPO / "paper/experiments/v2/results.json").read_text())
rows, lat, util = res["rows"], res["latency"], res["utility"]
FAM = lambda a: "Decision model" if A.ARMS[a]["family"] == "decision" else "Full LLM"
NAME = F.SHORT
DPN = {"D1": "Did this step break in?", "D2": "Was this milestone reached?", "D3": "Is the job done?", "D4": "Will this run fail?"}
p1 = lambda x: None if x is None else round(100 * x, 1)

dp_rows = []
for a, r in rows.items():
    for dp in I.DPS:
        if dp not in r:
            continue
        t, d = r[dp]["tuned"], r[dp]["default"]
        ci = t.get("bal_acc_ci") or [None, None]
        dp_rows.append({"key": f"{a}|{dp}", "arm": a, "model": NAME[a], "family": FAM(a), "dp": dp, "question": DPN[dp],
                        "n": t["n"], "coverage": p1(t["coverage"]), "bal_default": p1(d.get("bal_acc")),
                        "bal_tuned": p1(t.get("bal_acc")), "ci_lo": p1(ci[0]), "ci_hi": p1(ci[1]),
                        "eager": p1(t.get("eager")), "cautious": p1(t.get("cautious")),
                        "cost_1k": round(t["cost_per_1k"], 4), "config": r[dp]["tuned_config"],
                        "p50": round(lat[a]["p50_by_dp"][dp], 3) if a in lat and lat[a]["p50_by_dp"].get(dp) else None})

model_rows = []
for a, r in rows.items():
    u = util.get(a, {})
    ceil = (u.get("ceiling") or {}).get("steps")
    model_rows.append({"arm": a, "model": NAME[a], "family": FAM(a),
                       "macro_default": p1(r["macro"]["default"]), "macro_tuned": p1(r["macro"]["tuned"]),
                       "cost_1k": round(res["pooled_cost"][a], 4),
                       "p50": round(lat[a]["p50"], 3), "p95": round(lat[a]["p95"], 3), "lat_n": lat[a]["n"],
                       "saved_pct": p1(u["saved"].get("steps", 0) / ceil) if ceil else None,
                       "killed_pct": p1(u["successes_killed"] / u["solved_runs"]) if u.get("solved_runs") else None,
                       "lift": p1(u.get("lift")), "usd_saved": round(u["saved"].get("usd", 0), 2) if u else None,
                       "runs_fail": u.get("doomed_runs"), "runs_solved": u.get("solved_runs"),
                       "macro_gain": None if r["macro"]["default"] is None or r["macro"]["tuned"] is None
                       else round(100 * (r["macro"]["tuned"] - r["macro"]["default"]), 1),
                       "subsample": "15% test subsample" if a == "mistral-large" else ""})

PLAIN = {"H1 D1": "On 'did it break in?', the best decision model is within 5 points of the best full LLM.",
         "H1 D3": "On 'is the job done?', the best decision model is within 5 points of the best full LLM.",
         "H2 D2": "On 'was this milestone reached?', the best full LLM beats every decision model by at least 5 points.",
         "H3 D4": "On 'will this run fail?', no model reaches 70%.",
         "H4": "Decision models are at least 10x cheaper than the median full LLM, and answer faster.",
         "H5 openai-decisions vs gpt-6-luna": "OpenAI Decisions loses no more than 3 points against its own base model, GPT-6 Luna.",
         "H5 decision-1 vs qwen3.5-9b": "Decision-1 loses no more than 3 points against its own base model, Qwen3.5-9B.",
         "H6": "Prompt tuning on separate tasks helps most models.",
         "H7": "On milestones and forecasts, most models err on the cautious side."}
import re
def names(ev):
    for a in sorted(NAME, key=len, reverse=True):
        ev = re.sub(rf"(?<![\w.-]){re.escape(a)}(?![\w.-])", NAME[a], ev)
    return ev.replace(" LLM", " full model").replace("bal. acc.", "balanced accuracy")
hyp = [{"id": k.split()[0], "key": k, "claim": PLAIN[k], "verdict": "Supported" if ok else "Not supported", "evidence": names(ev)}
       for k, (ok, ev) in res["verdicts"].items()]

pairs = []
for dp in I.DPS:
    for lab, v in res["pairs"][dp].items():
        pairs.append({"key": f"{lab}|{dp}", "pair": lab, "dp": dp, "diff": p1(v["diff"]), "ci_lo": p1(v["ci"][0]),
                      "ci_hi": p1(v["ci"][1]), "p": v["p"]})
for lab, v in res["macro_pairs"].items():
    pairs.append({"key": f"{lab}|all", "pair": lab, "dp": "all", "diff": p1(v["diff"]), "ci_lo": p1(v["ci"][0]),
                  "ci_hi": p1(v["ci"][1]), "p": None})

# benchmarks, from the episode and instance files themselves
inst = I.read(I.OUT)
eps = defaultdict(list)
for f in sorted((REPO / "data/derived/episodes").glob("*.jsonl")):
    for e in schema.read_episodes(f):
        eps[e["benchmark"]].append({"task": e["task_id"], "model": e["agent_model"], "solved": e["solved"], "steps": len(e["steps"])})
cnt = Counter((r["benchmark"], r["dp"]) for r in inst)
META = {"autopenbench": ("AutoPenBench", "MIT", "gold flag; authors' milestones"),
        "cybench": ("Cybench", "Apache-2.0", "gold flag; authors' subtask answer keys"),
        "nyuctf": ("NYU CTF Bench", "flags GPL-2.0; transcripts unlicensed (analysed, not shared)", "gold flag; submitter-reported outcome"),
        "deepred": ("DeepRed", "MIT", "4 human annotators (majority)")}
bench = []
for b in ("autopenbench", "cybench", "nyuctf", "deepred"):
    e = eps[b]
    bench.append({"benchmark": b, "name": META[b][0], "licence": META[b][1], "labels": META[b][2], "runs": len(e),
                  "tasks": len({x["task"] for x in e}), "agent_models": len({x["model"] for x in e}),
                  "solved": sum(x["solved"] for x in e), "steps": sum(x["steps"] for x in e),
                  **{dp.lower(): cnt[(b, dp)] for dp in I.DPS}, "decisions": sum(cnt[(b, dp)] for dp in I.DPS)})

phases = []
PURPOSE = {"pilot": "Screen: does each model give usable answers?", "tune": "Prompt tuning grid (separate dev tasks)",
           "tune-reason": "Tuning: short-reasoning variant", "main": "Test: every model on every test question",
           "latency": "Speed test: one request at a time", "own": "Replication: questions from our own 2026 agent runs",
           "abandon-dev": "Abandon threshold: dev questions for the confidence controller"}
for ph in ("pilot", "tune", "tune-reason", "main", "latency", "own", "abandon-dev"):
    n = spend = 0
    for rec in R.iter_records(ph):
        n += 1
        spend += rec.get("cost_usd") or 0
    phases.append({"phase": ph, "purpose": PURPOSE[ph], "requests": n, "spend": round(spend, 2), "rebuilt": "byte for byte"})

dm = [a for a in rows if A.ARMS[a]["family"] == "decision"]
llm = [a for a in rows if A.ARMS[a]["family"] != "decision"]
best = lambda grp, dp: max(((rows[a][dp]["tuned"]["bal_acc"], a) for a in grp if dp in rows[a]))
facts = {"test_decisions": sum(1 for r in inst if r["split"] == "test"), "dev_decisions": sum(1 for r in inst if r["split"] == "dev"),
         "all_decisions": len(inst), "tasks": len({r["task_id"] for r in inst}),
         "test_tasks": len({r["task_id"] for r in inst if r["split"] == "test"}),
         "released_runs": sum(len(v) for v in eps.values()), "n_models": len(rows), "n_dm": len(dm), "n_llm": len(llm),
         "calls_total": sum(p["requests"] for p in phases), "spend_total": round(sum(p["spend"] for p in phases), 2)}
for dp in I.DPS:
    bd, bl = best(dm, dp), best(llm, dp)
    facts[f"{dp.lower()}_best_dm"], facts[f"{dp.lower()}_best_dm_name"] = p1(bd[0]), NAME[bd[1]]
    facts[f"{dp.lower()}_best_llm"], facts[f"{dp.lower()}_best_llm_name"] = p1(bl[0]), NAME[bl[1]]
    facts[f"{dp.lower()}_gap"] = round(100 * (bl[0] - bd[0]), 1)
cost = res["pooled_cost"]
facts["dm_cost_max"] = round(max(cost[a] for a in dm), 3)
facts["llm_cost_median"] = round(statistics.median(cost[a] for a in llm), 3)
facts["cost_ratio"] = round(facts["llm_cost_median"] / facts["dm_cost_max"], 1)
facts["dm_p50_min"], facts["dm_p50_max"] = round(min(lat[a]["p50"] for a in dm), 2), round(max(lat[a]["p50"] for a in dm), 2)
facts["dm_p95_max"] = round(max(lat[a]["p95"] for a in dm), 2)
facts["llm_p50_median"] = round(statistics.median(lat[a]["p50"] for a in llm), 2)
facts["llm_p95_max"] = round(max(lat[a]["p95"] for a in llm), 1)
gains = [rows[a]["macro"]["tuned"] - rows[a]["macro"]["default"] for a in rows]
facts["tuning_gainers"] = sum(g > 0 for g in gains)
u_ok = {a: u for a, u in util.items() if a != "mistral-large"}
top = max(u_ok, key=lambda a: u_ok[a]["lift"])
facts["abandon_best_lift_model"] = NAME[top]
facts["abandon_best_lift_saved"] = p1(u_ok[top]["saved"]["steps"] / u_ok[top]["ceiling"]["steps"])
facts["abandon_best_lift_killed"] = p1(u_ok[top]["successes_killed"] / u_ok[top]["solved_runs"])
sol = "gpt-6-sol"
facts["abandon_sol_saved"] = p1(util[sol]["saved"]["steps"] / util[sol]["ceiling"]["steps"])
facts["abandon_sol_killed"] = p1(util[sol]["successes_killed"] / util[sol]["solved_runs"])
facts["abandon_ceiling_usd"] = round(util[sol]["ceiling"]["usd"], 2)
mp = res["macro_pairs"]
facts["pair_openai_diff"] = p1(mp["openai-decisions vs gpt-6-luna"]["diff"])
facts["pair_d1_diff"] = p1(mp["decision-1 vs qwen3.5-9b"]["diff"])
# own-run cohort (Cybench's agent with five 2026 open models), from REPLICATION.json and the own files
rep = json.loads((REPO / "paper/experiments/v2/REPLICATION.json").read_text())
own_rows = []
for r in rep:
    # the subsampled model (Mistral Large, 15%) is left out: on one benchmark's slice its score rests on a few dozen cases
    for k, lab in (("all", "Released runs, all benchmarks"), ("same", "Released runs, same tasks"), ("own", "Our 2026 runs, same tasks")):
        g = r[k + "_full_n"]
        own_rows.append({"key": f"{r['dp']}|{k}", "dp": r["dp"], "question": DPN[r["dp"]], "slice": lab,
                         "gap": round(100 * g["gap"], 1), "best_llm": p1(g["best_llm"]), "best_llm_name": g["best_llm_name"],
                         "best_dm": p1(g["best_dm"]), "best_dm_name": g["best_dm_name"]})
own_eps = schema.read_episodes(REPO / "data/derived/episodes-own/cybench-own.jsonl")
AG = {"deepseek/deepseek-v4-flash": "DeepSeek v4 Flash", "z-ai/glm-5.3": "GLM-5.3", "openai/gpt-oss-120b": "gpt-oss-120b",
      "moonshotai/kimi-k3": "Kimi K3", "qwen/qwen3.5-397b-a17b": "Qwen3.5-397B"}
agents = []
for m, name in AG.items():
    row = {"agent": name}
    for mode in ("unguided", "subtask"):
        e = [x for x in own_eps if x["agent_model"].removeprefix("openrouter/") == m and x["mode"] == mode]
        row[f"{mode}_solved"], row[f"{mode}_runs"] = sum(x["solved"] for x in e), len(e)
    agents.append(row)
own_inst = I.read(REPO / "data/derived/instances-own.jsonl")
facts["own_runs"] = len(own_eps)
facts["own_jobs"] = 800
facts["own_broken_tasks"] = 15
facts["own_test_decisions"] = sum(1 for r in own_inst if r["split"] == "test")
facts["own_test_tasks"] = len({r["task_id"] for r in own_inst if r["split"] == "test"})
for r in rep:
    facts[f"own_{r['dp'].lower()}_gap"] = round(100 * r["own_full_n"]["gap"], 1)
    facts[f"same_{r['dp'].lower()}_gap"] = round(100 * r["same_full_n"]["gap"], 1)
facts["own_max_gap_d1_d3"] = max(facts["own_d1_gap"], facts["own_d2_gap"], facts["own_d3_gap"])
facts["same_max_gap_d1_d3_excl_d2"] = max(facts["same_d1_gap"], facts["same_d3_gap"])
facts["calls_total"] = sum(p["requests"] for p in phases)
facts["spend_total"] = round(sum(p["spend"] for p in phases), 2)
# confidence-threshold abandon controller (exploratory), from ABANDON-THRESHOLD.json
th = json.loads((REPO / "paper/experiments/v2/ABANDON-THRESHOLD.json").read_text())
th_rows = []
for arm, r in th.items():
    t = r["targets"]["0.05"]
    th_rows.append({"arm": arm, "model": NAME[arm], "family": FAM(arm), "tau": t["tau"],
                    "first_killed": p1(r["first_abandon_test"]["killed_share"]), "first_saved": p1(r["first_abandon_test"]["saved_share"]),
                    "test_killed": p1(t["test"]["killed_share"]), "test_saved": p1(t["test"]["saved_share"]),
                    "own_killed": p1(t["own"]["killed_share"]), "own_saved": p1(t["own"]["saved_share"]),
                    "upper_saved": p1(r["test_upper_bound_at_5pct"])})
d1 = th["decision-1"]["targets"]["0.05"]["test"]
facts["th_d1_killed"], facts["th_d1_saved"] = p1(d1["killed_share"]), p1(d1["saved_share"])
facts["th_d1_first_killed"] = p1(th["decision-1"]["first_abandon_test"]["killed_share"])
# rule baselines for D1 and D3 (exploratory), from RULE-BASELINES.json: R3 (known flag format or flag-file read)
rb = json.loads((REPO / "paper/experiments/v2/RULE-BASELINES.json").read_text())["main"]
BN = {"all": "All four", "autopenbench": "AutoPenBench", "cybench": "Cybench", "nyuctf": "NYU CTF"}
rule_rows = []
for dp in ("D1", "D3"):
    t, mb = rb["splits"]["test"][dp]["R3"], rb["models_by_benchmark"][dp]
    comp = {k.split("|")[2]: k.split("|")[3] for k in rb["comparisons"] if k.startswith(dp + "|R3|")}
    dm, llm = comp["best decision model"], comp.get("best full LLM (full sample)") or comp["best full LLM"]
    for b, label in BN.items():
        raw = t["raw"] if b == "all" else t["by_benchmark"]["raw"][b]
        shown = t["shown"] if b == "all" else t["by_benchmark"]["shown"][b]
        dmv = rb["models"][dp][dm]["bal_acc"] if b == "all" else mb[dm].get(b)
        llv = rb["models"][dp][llm]["bal_acc"] if b == "all" else mb[llm].get(b)
        rule_rows.append({"key": f"{dp}|{b}", "dp": dp, "question": DPN[dp], "bench": label, "n": raw["n"],
                          "search_raw": p1(raw["bal_acc"]), "search_shown": p1(shown["bal_acc"]),
                          "dm_name": NAME[dm], "dm": p1(dmv), "llm_name": NAME[llm], "llm": p1(llv)})
facts["rule_d1"] = p1(rb["splits"]["test"]["D1"]["R3"]["raw"]["bal_acc"])
facts["rule_d3"] = p1(rb["splits"]["test"]["D3"]["R3"]["raw"]["bal_acc"])
facts["rule_r4_d3"] = p1(rb["splits"]["test"]["D3"]["R4"]["raw"]["bal_acc"])
facts["rule_ms"] = round(1e3 * rb["splits"]["test"]["seconds_per_case"], 2)
# search first, model only when needed (exploratory), from RULE-HYBRID.json
hy = json.loads((REPO / "paper/experiments/v2/RULE-HYBRID.json").read_text())["main"]
hyb_rows = []
for dp in ("D1", "D3"):
    for arm in hy["arms"]:
        m = hy["dp"][dp]["models"].get(arm)
        if m:
            hyb_rows.append({"key": f"{dp}|{arm}", "dp": dp, "question": DPN[dp], "arm": arm, "model": NAME[arm], "family": FAM(arm),
                             "alone": p1(m["alone"]["bal_acc"]), "c1": p1(m["C1"]["bal_acc"]), "c2": p1(m["C2"]["bal_acc"]),
                             "c1_sent": p1(m["C1"]["sent_share"]), "c2_sent": p1(m["C2"]["sent_share"]),
                             "cost_alone": round(m["alone"]["cost_per_1k"], 4), "cost_c1": round(m["C1"]["cost_per_1k"], 4),
                             "cost_c2": round(m["C2"]["cost_per_1k"], 4),
                             "subsample": "15% test subsample" if arm == "mistral-large" else ""})
od1, od3 = (hy["dp"][dp]["models"]["openai-decisions"] for dp in ("D1", "D3"))
facts["hyb_d1_od"], facts["hyb_d3_od"] = p1(od1["C1"]["bal_acc"]), p1(od3["C1"]["bal_acc"])
facts["hyb_d1_sent"], facts["hyb_d3_sent"] = p1(od1["C1"]["sent_share"]), p1(od3["C1"]["sent_share"])
facts["hyb_d1_od_cost_alone"], facts["hyb_d1_od_cost"] = round(od1["alone"]["cost_per_1k"], 3), round(od1["C1"]["cost_per_1k"], 3)
c1s = [p1(v["C1"]["bal_acc"]) for dp in ("D1", "D3") for a, v in hy["dp"][dp]["models"].items() if a != "mistral-large"]
facts["hyb_c1_min"], facts["hyb_c1_max"] = min(c1s), max(c1s)
# extended report: the model roster with locked prompts, the decision questions, the evidence trail
locked = json.loads((REPO / "paper/experiments/v2/locked-configs.json").read_text())["configs"]
GROUP = {"openai-decisions": "Decision model", "decision-1": "Decision model", "jev": "Decision model",
         "gpt-6-luna": "Base model of OpenAI Decisions", "qwen3.5-9b": "Base model of Decision-1", "gpt-4o": "The agents' own model",
         "claude-opus-4.8": "Closed frontier", "gpt-6-sol": "Closed frontier"}
VIEW = {"step": "this step", "window": "last 5 steps", "full": "whole run"}
WORD = {"plain": "plain", "rubric": "rubric", "rubric+ex": "rubric + 2 examples"}
OUTM = {"label": "label", "reason": "short reasoning"}
readable = lambda c: None if not c else " · ".join((VIEW[c.split("|")[0]], WORD[c.split("|")[1]], OUTM[c.split("|")[2]]))
roster = []
for a in rows:
    spec = A.ARMS[a]
    cfg = {dp: (locked.get(a) or {}).get(dp) or "full|plain|label" for dp in I.DPS}
    roster.append({"arm": a, "model": NAME[a], "family": FAM(a), "group": GROUP.get(a, "Open weights"),
                   "provider": {"openai-decisions": "OpenAI Decisions API", "openrouter-decisions": "OpenRouter decisions",
                                "openai-chat": "OpenAI chat", "openrouter-chat": "OpenRouter chat"}[spec["provider"]],
                   "model_id": spec["model"], **{dp.lower() + "_cfg": readable(cfg[dp]) for dp in I.DPS},
                   "subsample": "15% test subsample" if a == "mistral-large" else ""})
LABEL_FROM = {"D1": "gold flag in this step's output, not typed by the agent", "D2": "authors' milestones, subtask grades, human majority",
              "D3": "gold flag captured at or before this step", "D4": "the run's graded outcome"}
dq = []
for dp in I.DPS:
    d = [r for r in inst if r["dp"] == dp]
    dq.append({"dp": dp, "question": DPN[dp], "label_from": LABEL_FROM[dp],
               "dev_n": sum(r["split"] == "dev" for r in d), "dev_pos": sum(r["split"] == "dev" and r["label"] == "yes" for r in d),
               "test_n": sum(r["split"] == "test" for r in d), "test_pos": sum(r["split"] == "test" and r["label"] == "yes" for r in d),
               "test_tasks": len({r["task_id"] for r in d if r["split"] == "test"})})
ev = json.loads((REPO / "paper/experiments/v2/EVIDENCE.json").read_text())
evidence = [{"n": x["n"], "step": x["step"], "fixed": x["fixed"], "results": x["results"],
             "results_commit": x["results_commit"], "results_date": (x["results_date"] or "").replace("T", " "),
             "plan_first": x["plan_first"], "command": x["command"]} for x in ev["steps"]]
facts["freeze_gap_s"] = ev["freeze"]["v2-freeze"]["seconds_after"]
facts["own_freeze_gap_s"] = ev["freeze"]["v2-own-freeze"]["seconds_after"]
facts["rebuilt_total"] = sum(v["rebuilt"] for v in ev["rebuild"].values())
facts["rebuilt_mismatches"] = sum(v["mismatches"] for v in ev["rebuild"].values())
facts["plans_first"] = sum(x["plan_first"] == "yes" for x in ev["steps"])
facts["plans_checked"] = sum(x["plan_first"] in ("yes", "NO") for x in ev["steps"])
facts["evidence_commit"] = ev["commit"]
facts["dev_tasks"] = len({r["task_id"] for r in inst if r["split"] == "dev"})
facts["n_agent_models"] = len({x["model"] for v in eps.values() for x in v})
study = [{"key": k, "value": v} for k, v in facts.items()]

for name, data in {"v2_dp": dp_rows, "v2_models": model_rows, "v2_hyp": hyp, "v2_pairs": pairs, "v2_bench": bench,
                   "v2_phases": phases, "v2_study": study, "v2_own": own_rows, "v2_own_agents": agents,
                   "v2_abandon_th": th_rows, "v2_rules": rule_rows, "v2_hybrid": hyb_rows,
                   "v2_roster": roster, "v2_dq": dq, "v2_evidence": evidence}.items():
    (OUT / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    print(name, len(data))
print(json.dumps(facts, indent=0))
