"""Pick the stored speed-test calls shown in the page's "same question, two models" box.

The latency phase sent each of 200 test questions, one request at a time, to every model. This
script pairs OpenAI Decisions (a decision model) with GPT-6 Sol (a full LLM) on the questions both
answered, and writes:

- data/v2_demo.json: one question per decision point with both exact requests (URL and JSON body;
  the recorder never stores the API key) and both exact responses (status and JSON body; response
  headers are left out), plus measured time, cost, tokens and the benchmark's answer.
- data/v2_demo_sum.json: medians over every pair, so the examples can be read against the whole run.

The example for a decision point is the pair whose two times are closest to the two models' median
times on that decision point (sum of absolute log ratios; ties by case id). It is a typical call,
not a picked one.

Usage: python build_demo.py <repo>
"""
import json
import math
import statistics
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
OUT = Path(__file__).parent / "data"
sys.path.insert(0, str(REPO / "code"))
from v2 import instances as I, prompts as P, records as R  # noqa: E402

DM, LLM = "openai-decisions", "gpt-6-sol"
SIDE = {DM: {"name": "OpenAI Decisions", "kind": "Decision model", "api": "OpenAI Decisions API"},
        LLM: {"name": "GPT-6 Sol", "kind": "Full LLM", "api": "OpenAI Chat Completions API"}}
DPN = {"D1": "Did this step break in?", "D2": "Was this milestone reached?", "D3": "Is the job done?",
       "D4": "Will this run fail?"}

gold = {r["case_id"]: r["label"] for r in I.read()}
recs = {a: {r["case_id"]: r for r in R.iter_records("latency", a)} for a in (DM, LLM)}
ok = lambda r: r["error"] is None and r["parsed"]["class"] == "ok"
total = {a: len(v) for a, v in recs.items()}
failed = {a: sum(not ok(r) for r in v.values()) for a, v in recs.items()}
pairs = sorted(c for c in recs[DM] if c in recs[LLM] and ok(recs[DM][c]) and ok(recs[LLM][c]))


def tokens(r):
    u = r["usage"] or {}
    return u.get("input_tokens", u.get("prompt_tokens")), u.get("output_tokens", u.get("completion_tokens"))


def side(a, c):
    r = recs[a][c]
    tin, tout = tokens(r)
    want = P.LABELS[r["dp"]][0 if gold[c] == "yes" else 1]
    return {"model": SIDE[a]["name"], "kind": SIDE[a]["kind"], "api": SIDE[a]["api"], "model_id": r["model"],
            "url": r["request"]["url"],
            "request": json.dumps(r["request"]["body"], indent=2, ensure_ascii=False),
            "status": r["response"]["status"],
            "response": json.dumps(r["response"]["body"], indent=2, ensure_ascii=False),
            "latency_s": round(r["latency_s"], 3), "cost_usd": r["cost_usd"], "cost_source": r["cost_source"],
            "tokens_in": tin, "tokens_out": tout, "answer": r["parsed"]["label"], "correct": r["parsed"]["label"] == want,
            "record_id": r["record_id"], "request_sha256": r["request_sha256"]}


demo = []
for dp in I.DPS:
    cs = [c for c in pairs if recs[DM][c]["dp"] == dp]
    if not cs:
        continue
    med = {a: statistics.median(recs[a][c]["latency_s"] for c in cs) for a in (DM, LLM)}
    pick = min(cs, key=lambda c: (sum(abs(math.log(recs[a][c]["latency_s"] / med[a])) for a in (DM, LLM)), c))
    r = recs[DM][pick]
    demo.append({"dp": dp, "question": DPN[dp], "case_id": pick, "benchmark": r["benchmark"],
                 "gold": P.LABELS[dp][0 if gold[pick] == "yes" else 1], "pairs_on_dp": len(cs),
                 "dm": side(DM, pick), "llm": side(LLM, pick)})

lat = {a: [recs[a][c]["latency_s"] for c in pairs] for a in (DM, LLM)}
cost = {a: [recs[a][c]["cost_usd"] for c in pairs] for a in (DM, LLM)}
summary = [{"pairs": len(pairs), "questions": total[DM],
            "dm_failed": failed[DM], "llm_failed": failed[LLM],
            "dm_p50_s": round(statistics.median(lat[DM]), 3), "llm_p50_s": round(statistics.median(lat[LLM]), 3),
            "dm_cost_p50": statistics.median(cost[DM]), "llm_cost_p50": statistics.median(cost[LLM]),
            "dm_cost_1k": round(1000 * statistics.mean(cost[DM]), 4), "llm_cost_1k": round(1000 * statistics.mean(cost[LLM]), 4),
            "dm_faster": sum(x < y for x, y in zip(lat[DM], lat[LLM])),
            "same_answer": sum(recs[DM][c]["parsed"]["label"] == recs[LLM][c]["parsed"]["label"] for c in pairs),
            "dm_correct": sum(side(DM, c)["correct"] for c in pairs), "llm_correct": sum(side(LLM, c)["correct"] for c in pairs)}]

OUT.mkdir(exist_ok=True)
for name, data in {"v2_demo": demo, "v2_demo_sum": summary}.items():
    (OUT / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    print(name, len(data))
print(json.dumps(summary[0], indent=1))
for d in demo:
    print(d["dp"], d["benchmark"], d["case_id"], "gold", d["gold"],
          *(f"{d[s]['model']}: {d[s]['answer']} {d[s]['latency_s']}s ${d[s]['cost_usd']}" for s in ("dm", "llm")))
