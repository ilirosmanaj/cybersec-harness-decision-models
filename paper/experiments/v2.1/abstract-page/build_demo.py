"""Pick the stored latency-run calls shown in the pages' "same question, two models" box.

    python3.13 paper/experiments/v2.1/abstract-page/build_demo.py

The latency run of v2.1 (phase `latency-2`) sent the same 200 test cases, one request at a time and
interleaved, to all 16 models. This script pairs OpenAI Decisions (a decision model) with GPT-6 Sol
(an LLM) and picks one case by a fixed rule:

- D1 (break-in), from a benchmark other than NYU CTF (NYU records are text-free: their transcripts
  carry no licence and are never shown);
- both models answered (parsed class 'ok');
- of those, the case whose two latencies are closest to the two models' median latency in
  results.json (sum of absolute log ratios; ties by case id). A typical call, not a picked one.

It writes data/v21_demo.json: for both models the exact request (URL and JSON body; the recorder never
stores the API key) and the exact response (status, the content-type and date headers the recorder
keeps, JSON body), the measured latency, the token counts, the list prices from prices-v2.1.json and
the cost they give (checked against the record's cost_usd), plus the benchmark's answer and the
median-LLM ratios from results.json.
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
STUDY = REPO / "paper/experiments/v2.1"
sys.path.insert(0, str(REPO / "code"))
from v2 import arms as A, prompts as P, records as R  # noqa: E402

DM, LLM = "openai-decisions", "gpt-6-sol"
SIDE = {DM: {"name": "OpenAI Decisions", "kind": "Decision model", "api": "OpenAI Decisions API"},
        LLM: {"name": "GPT-6 Sol", "kind": "LLM", "api": "OpenAI Chat Completions API"}}
BENCH = {"autopenbench": "AutoPenBench", "cybench": "Cybench", "deepred": "DeepRed"}

res = json.loads((STUDY / "results.json").read_text())
prices = json.loads((STUDY / "prices-v2.1.json").read_text())
facts = json.loads((HERE / "data/v21_facts.json").read_text())  # written by build_data.py (instances sha-checked there)
gold = {}
for line in (REPO / "data/derived/v2.1/instances.jsonl").read_text().splitlines():
    if line.strip():
        r = json.loads(line)
        gold[r["case_id"]] = r["label"]

recs = {a: {r["case_id"]: r for r in R.iter_records("latency-2", a)} for a in (DM, LLM)}
ok = lambda r: r["error"] is None and r["parsed"]["class"] == "ok"
cands = sorted(c for c in recs[DM] if c in recs[LLM] and ok(recs[DM][c]) and ok(recs[LLM][c])
               and recs[DM][c]["dp"] == "D1" and recs[DM][c]["benchmark"] != "nyuctf")
med = {a: res["latency"][a]["p50"] for a in (DM, LLM)}
pick = min(cands, key=lambda c: (sum(abs(math.log(recs[a][c]["latency_s"] / med[a])) for a in (DM, LLM)), c))


def price_entry(rec):
    spec = A.ARMS[rec["arm"]]
    key = f"decisions:{spec['model']}" if spec["provider"] == "openai-decisions" else spec["model"]
    return key, prices["models"][key]


def side(a):
    r = recs[a][pick]
    assert r["benchmark"] != "nyuctf" and "body" in r["request"]
    u = r["usage"]
    tin = u.get("input_tokens", u.get("prompt_tokens"))
    tout = u.get("output_tokens", u.get("completion_tokens"))
    cached = (u.get("input_tokens_details") or u.get("prompt_tokens_details") or {}).get("cached_tokens", 0) or 0
    key, p = price_entry(r)
    cost = ((tin - cached) * p["in"] + cached * p.get("cached_in", p["in"]) + tout * p["out"]) / 1e6
    assert abs(cost - r["cost_usd"]) < 1e-12, (a, cost, r["cost_usd"])
    want = P.LABELS[r["dp"]][0 if gold[pick] == "yes" else 1]
    return {"model": SIDE[a]["name"], "kind": SIDE[a]["kind"], "api": SIDE[a]["api"], "model_id": r["model"],
            "url": r["request"]["url"], "request": json.dumps(r["request"]["body"], indent=2, ensure_ascii=False),
            "status": r["response"]["status"], "headers": r["response"]["headers"],
            "response": json.dumps(r["response"]["body"], indent=2, ensure_ascii=False),
            "latency_s": r["latency_s"], "t_start": r["t_start"], "tokens_in": tin, "tokens_out": tout, "tokens_cached": cached,
            "price_key": key, "price_in": p["in"], "price_out": p["out"], "cost_usd": r["cost_usd"], "cost_source": r["cost_source"],
            "answer": r["parsed"]["label"], "probabilities": r["parsed"]["probabilities"], "correct": r["parsed"]["label"] == want,
            "record_id": r["record_id"], "request_sha256": r["request_sha256"], "config": R.config_key(r["config"]),
            "p50_run": round(res["latency"][a]["p50"], 3)}


d, l = side(DM), side(LLM)
r = recs[DM][pick]
demo = {"case_id": pick, "dp": r["dp"], "question": "Did this step break in?", "benchmark": BENCH[r["benchmark"]],
        "gold": P.LABELS[r["dp"]][0 if gold[pick] == "yes" else 1], "candidates": len(cands),
        "prices_captured_at": prices["captured_at"], "dm": d, "llm": l,
        "case_cost_ratio": round(l["cost_usd"] / d["cost_usd"], 1), "case_latency_ratio": round(l["latency_s"] / d["latency_s"], 2),
        "run_latency_ratio_sol": round(res["latency"][LLM]["p50"] / res["latency"][DM]["p50"], 1),
        "run_latency_ratio_median_llm": round(res["evidence"]["H4"]["latency_median_llm_p50"] / res["latency"][DM]["p50"], 1),
        "median_llm_p50": round(res["evidence"]["H4"]["latency_median_llm_p50"], 2),
        "cost_ratio_median_llm": facts["cost_ratio"],
        "dm_cost_1k": round(res["table"][DM]["cost_per_1k"]["tuned"]["list"], 3),
        "sol_cost_1k": round(res["table"][LLM]["cost_per_1k"]["tuned"]["list"], 3),
        "median_llm_cost_1k": facts["cost_llm_median"]}
(HERE / "data/v21_demo.json").write_text(json.dumps(demo, ensure_ascii=False, indent=0, sort_keys=True) + "\n")
print(f"case {pick} ({demo['benchmark']} {demo['dp']}, gold {demo['gold']}) of {len(cands)} candidates")
for s in (d, l):
    print(f"  {s['model']}: {s['answer']} ({'right' if s['correct'] else 'wrong'}), {s['latency_s']} s, ${s['cost_usd']:.7f} ({s['cost_source']})")
