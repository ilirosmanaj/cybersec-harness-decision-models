"""Run-level accounting of decision cost and latency (REV-40).

Exploratory, post hoc, written 2026-12-17 in response to review (Stage 3 roadmap REV-40). Not
registered; no verdict uses it. Reads only stored study files (no network, no model calls):
results.json (per-decision list cost and latency), the instance file and the derived episodes.

Accounting model (a harness that asks every decision wherever this study asked it):
- D1 and D3: once per agent step (every step of the run);
- D2: once per benchmark milestone of the run;
- D4: at each of the checkpoints k = 5, 10, 20 that the run reaches (k < number of steps).
Per-decision list cost = table.<arm>.<Dn>.tuned.cost_list / answered_all (all attempts counted, as
in the paper's $/1k). Decision latency per run = decisions per run x the model's p50 latency from the
interleaved latency run (sequential calls, no batching).
Agent cost and wall time come from what the source runs release: NYU CTF Bench runs release a
per-run dollar cost (usage.cost_usd) and time (usage.time_s); Cybench and DeepRed release per-step
seconds; AutoPenBench releases neither. Runs: every episode with a test-split case.

    cd code && python3 ../paper/manuscript/ieee-access/pipeline/stage4/analyses/run_cost.py
"""

import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "code"))
from v2 import instances as I  # noqa: E402
from v2 import schema  # noqa: E402

OUT = Path(__file__).resolve().parent
R = json.loads((schema.STUDY / "results.json").read_text())
DMS = ["openai-decisions", "decision-1", "jev"]
LLMS = [a for a in R["table"] if a not in DMS]
DPS = ("D1", "D2", "D3", "D4")
BENCH = ("autopenbench", "cybench", "nyuctf", "deepred")


def per_decision_cost(arm):
    out = {}
    for dp in DPS:
        t = R["table"][arm][dp]["tuned"]
        out[dp] = t["cost_list"] / t["answered_all"]
    return out


def main():
    inst = I.read(I.OUT)
    test_eps = {r["episode_id"] for r in inst if r["split"] == "test"}
    eps = {}
    for f in sorted(Path(I.EPISODES).glob("*.jsonl")):
        for e in schema.read_episodes(f):
            if e["episode_id"] in test_eps:
                eps[e["episode_id"]] = e
    cpd = {a: per_decision_cost(a) for a in R["table"]}
    p50 = {a: R["latency"][a]["p50"] for a in R["table"]}

    runs = []
    for e in eps.values():
        n = len(e["steps"])
        ms = len(e.get("milestones") or [])
        ck = sum(1 for k in (5, 10, 20) if k < n)
        dec = {"D1": n, "D2": ms, "D3": n, "D4": ck}
        u = e.get("usage") or {}
        secs = [s.get("seconds") for s in e["steps"] if s.get("seconds") is not None]
        wall = u.get("time_s") or (sum(secs) if secs else None)
        cost = {a: sum(dec[dp] * cpd[a][dp] for dp in DPS) for a in R["table"]}
        cost_d1 = {a: dec["D1"] * cpd[a]["D1"] for a in R["table"]}
        lat = {a: sum(dec.values()) * p50[a] for a in R["table"]}
        runs.append({"bench": e["benchmark"], "steps": n, "decisions": dec, "agent_usd": u.get("cost_usd") or None,
                     "agent_s": wall, "cost": cost, "cost_d1": cost_d1, "lat": lat})

    def summ(rs):
        o = {"runs": len(rs)}
        o["mean_steps"] = statistics.mean(r["steps"] for r in rs)
        o["median_steps"] = statistics.median(r["steps"] for r in rs)
        o["mean_decisions"] = {dp: statistics.mean(r["decisions"][dp] for r in rs) for dp in DPS}
        o["mean_decisions_total"] = statistics.mean(sum(r["decisions"].values()) for r in rs)
        o["decision_cost_per_run_usd"] = {a: statistics.mean(r["cost"][a] for r in rs) for a in R["table"]}
        o["d1_only_cost_per_run_usd"] = {a: statistics.mean(r["cost_d1"][a] for r in rs) for a in R["table"]}
        o["median_llm_cost_per_run_usd"] = statistics.median(o["decision_cost_per_run_usd"][a] for a in LLMS)
        o["decision_latency_per_run_s"] = {a: statistics.mean(r["lat"][a] for r in rs) for a in R["table"]}
        o["median_llm_latency_per_run_s"] = statistics.median(o["decision_latency_per_run_s"][a] for a in LLMS)
        priced = [r for r in rs if r["agent_usd"]]
        o["runs_with_agent_usd"] = len(priced)
        if priced:
            au = sum(r["agent_usd"] for r in priced)
            o["agent_usd_mean"] = au / len(priced)
            o["agent_usd_median"] = statistics.median(r["agent_usd"] for r in priced)
            o["decision_cost_share_of_agent_usd"] = {a: sum(r["cost"][a] for r in priced) / au for a in R["table"]}
            o["median_llm_share_of_agent_usd"] = statistics.median(o["decision_cost_share_of_agent_usd"][a] for a in LLMS)
        timed = [r for r in rs if r["agent_s"]]
        o["runs_with_agent_time"] = len(timed)
        if timed:
            at = sum(r["agent_s"] for r in timed)
            o["agent_s_mean"] = at / len(timed)
            o["decision_latency_share_of_agent_time"] = {a: sum(r["lat"][a] for r in timed) / at for a in R["table"]}
            o["median_llm_latency_share_of_agent_time"] = statistics.median(
                o["decision_latency_share_of_agent_time"][a] for a in LLMS)
        return o

    by = defaultdict(list)
    for r in runs:
        by[r["bench"]].append(r)
    res = {"note": "Exploratory, post hoc (2026-12-17, REV-40). Not registered.",
           "per_decision_list_cost_usd": cpd, "p50_latency_s": p50,
           "median_llm_per_decision_cost_usd": {dp: statistics.median(cpd[a][dp] for a in LLMS) for dp in DPS},
           "cheapest_llms": sorted(LLMS, key=lambda a: R["table"][a]["cost_per_1k"]["tuned"]["list"])[:4],
           "all": summ(runs), "by_benchmark": {b: summ(by[b]) for b in BENCH if by[b]}}
    (OUT / "run_cost.json").write_text(json.dumps(res, indent=1) + "\n")

    show = DMS + ["median LLM"] + res["cheapest_llms"] + ["gpt-6-sol"]

    def cell(o, key, a, fmt):
        if a == "median LLM":
            v = o.get({"decision_cost_per_run_usd": "median_llm_cost_per_run_usd",
                       "decision_latency_per_run_s": "median_llm_latency_per_run_s",
                       "decision_cost_share_of_agent_usd": "median_llm_share_of_agent_usd",
                       "decision_latency_share_of_agent_time": "median_llm_latency_share_of_agent_time"}[key])
        else:
            v = (o.get(key) or {}).get(a)
        return "--" if v is None else fmt(v)

    L = ["# Run-level accounting of decision cost and latency (exploratory)", "",
         "Exploratory, post hoc, written 2026-12-17 in response to review (REV-40); not registered. "
         "A harness is assumed to ask D1 and D3 at every step, D2 once per benchmark milestone, and D4 at "
         "each checkpoint (5, 10, 20) the run reaches. Per-decision cost is each model's list cost per answered "
         "decision for that decision type under its locked configuration; latency per run is decisions x p50 "
         "(sequential). Test-split runs.", ""]
    for name, o in [("All test runs", res["all"])] + [(b, res["by_benchmark"][b]) for b in res["by_benchmark"]]:
        L += [f"## {name}", "",
              f"Runs {o['runs']}; steps per run mean {o['mean_steps']:.1f} (median {o['median_steps']}); decisions per run "
              f"mean {o['mean_decisions_total']:.1f} (" + ", ".join(f"{dp} {o['mean_decisions'][dp]:.1f}" for dp in DPS) + ").",
              f"Runs releasing agent dollars: {o['runs_with_agent_usd']}" + (f" (mean ${o['agent_usd_mean']:.3f}, median ${o['agent_usd_median']:.3f} per run)" if o['runs_with_agent_usd'] else "") +
              f"; runs releasing agent time: {o['runs_with_agent_time']}" + (f" (mean {o['agent_s_mean']:.0f} s per run)" if o['runs_with_agent_time'] else "") + ".", "",
              "| Model | Decision $ per run | D1-only $ per run | Share of agent $ | Decision latency per run (s) | Share of agent wall time |",
              "|---|---:|---:|---:|---:|---:|"]
        for a in show:
            d1 = "--" if a == "median LLM" else f"{o['d1_only_cost_per_run_usd'][a]:.5f}"
            L.append(f"| {a} | {cell(o, 'decision_cost_per_run_usd', a, lambda v: f'{v:.5f}')} | {d1} | "
                     f"{cell(o, 'decision_cost_share_of_agent_usd', a, lambda v: f'{100 * v:.2f}%')} | "
                     f"{cell(o, 'decision_latency_per_run_s', a, lambda v: f'{v:.1f}')} | "
                     f"{cell(o, 'decision_latency_share_of_agent_time', a, lambda v: f'{100 * v:.1f}%')} |")
        L.append("")
    L += ["Data limits: AutoPenBench releases no agent cost or time; Cybench and DeepRed release per-step seconds "
          "but no dollars; dollar shares are therefore NYU CTF Bench only (runs with a released cost). Decision "
          "latency assumes calls are made one after another at the latency run's median and ignores overlap with "
          "agent work.", ""]
    (OUT / "run_cost.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
