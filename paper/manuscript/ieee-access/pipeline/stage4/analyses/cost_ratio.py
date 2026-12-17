"""Error-cost-ratio sweep for D1 and D3 (REV-39).

EXPLORATORY, POST HOC: written 2026-12-17 in response to review (Stage 3, REV-39). Not registered; no
verdict uses it.

Cost model: a false negative costs r units and a false positive 1 unit; model price is ignored. The
expected error cost per case at prevalence pi is  r * FNR * pi + FPR * (1 - pi),  with FNR and FPR
measured on the test cases each option answered (rule: every case; model: answered cases under its
locked configuration; cascade: the registered cascade cases at the registered dev threshold).
Reported at the test prevalence of each decision and, as a sensitivity, at a per-step prevalence of
1% (a harness asking at every step sees far fewer positives than the sampled test set).

    cd code && python3 ../paper/manuscript/ieee-access/pipeline/stage4/analyses/cost_ratio.py
"""

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "code"))
from v2 import arms as A  # noqa: E402
from v2 import cascade as C  # noqa: E402
from v2 import instances as I  # noqa: E402
from v2 import prompts as P  # noqa: E402
from v2 import results21 as X  # noqa: E402
from v2 import rules as RL  # noqa: E402
from v2 import schema  # noqa: E402

OUT = Path(__file__).resolve().parent
MODELS = ["openai-decisions", "decision-1", "jev", "deepseek-v4-flash", "gpt-6-sol", "qwen3.5-9b"]
CASCADES = [("jev", "qwen3.5-9b"), ("jev", "gpt-6-sol")]
GRID = [round(10 ** (k / 20), 4) for k in range(-20, 41)]  # 0.1 .. 100, 20 steps per decade
KIND = {"R2": "rule", "openai-decisions": "decision model", "decision-1": "decision model", "jev": "decision model",
        "deepseek-v4-flash": "LLM", "gpt-6-sol": "LLM", "qwen3.5-9b": "LLM",
        "jev→qwen3.5-9b": "cascade", "jev→gpt-6-sol": "cascade"}


def rates(pairs):
    pos = [p for t, p in pairs if t]
    neg = [p for t, p in pairs if not t]
    return {"n": len(pairs), "fnr": 1 - sum(pos) / len(pos), "fpr": sum(neg) / len(neg), "pi": len(pos) / len(pairs)}


def main():
    locked = json.loads((schema.STUDY / "locked-configs.json").read_text())
    cas = json.loads((schema.STUDY / "cascade.json").read_text())
    inst = I.read(I.OUT)
    test = [r for r in inst if r["split"] == "test"]
    by_case = {r["case_id"]: r for r in test}
    finals, _c, asked = X.load_phase(["main"], by_case)
    episodes = {}
    for f in sorted(Path(I.EPISODES).glob("*.jsonl")):
        for e in schema.read_episodes(f):
            episodes[e["episode_id"]] = e
    dms = [n for n, s in A.ARMS.items() if s["family"] == "decision"]
    llms = [n for n, s in A.ARMS.items() if s["family"] == "llm"]
    wanted = {(arm, dp): (locked["configs"].get(arm) or {}).get(dp) or "|".join(P.DEFAULT)
              for arm in dms + llms for dp in I.DPS}
    ctest = C.load(["main"], wanted)
    out = {"note": "exploratory, post hoc, written 2026-12-17 in response to review (REV-39)",
           "cost_model": "r*FNR*pi + FPR*(1-pi); r = cost(FN)/cost(FP); price ignored", "grid": GRID, "dp": {}}
    L = ["# Error-cost-ratio sweep, D1 and D3 (exploratory, post hoc)", "",
         "Written 2026-12-17 in response to review (REV-39). Not registered. A false negative costs r, a false positive 1; "
         "model price is ignored. Expected error cost per case = r·FNR·π + FPR·(1−π). Sweeps `*_no_standalone_llm` restrict "
         "the options to those that make no LLM call on every case (rule, decision models, cascades). Where two options have "
         "identical rates (D3 Jev→GPT-6 Sol escalates every case and equals GPT-6 Sol), the first listed is shown.", ""]
    for dp in ("D1", "D3"):
        cases = [c for c in test if c["dp"] == dp]
        opts = {"R2": rates([(c["label"] == "yes", bool(RL.predict("R2", c, episodes[c["episode_id"]], "raw"))) for c in cases])}
        for m in MODELS:
            fin = finals[(m, X.locked_key(locked, m, dp))]
            opts[m] = rates([(c["label"] == "yes", fin[c["case_id"]]["parsed"]["label"] == P.LABELS[dp][0])
                             for c in cases if c["case_id"] in asked[m] and fin.get(c["case_id"])
                             and fin[c["case_id"]]["parsed"]["class"] == "ok"])
        for dm, llm in CASCADES:
            tau = cas[f"{dp}|{dm}|{llm}"]["tau"]
            rows = C.rows_for(dm, llm, dp, cases, ctest)
            opts[f"{dm}→{llm}"] = rates([(r[2], r[5] if r[4] < tau else r[3]) for r in rows])
        pi_test = sum(c["label"] == "yes" for c in cases) / len(cases)
        res = {"options": opts, "pi_test": pi_test, "by_pi": {}}
        for label, pi, pool in (("test", pi_test, "all"), ("per_step_1pct", 0.01, "all"),
                                ("test_no_standalone_llm", pi_test, "cheap"), ("per_step_1pct_no_standalone_llm", 0.01, "cheap")):
            best = []
            use = {k: v for k, v in opts.items() if pool == "all" or KIND[k] != "LLM"}
            for r in GRID:
                costs = {k: r * v["fnr"] * pi + v["fpr"] * (1 - pi) for k, v in use.items()}
                k = min(costs, key=costs.get)
                best.append({"r": r, "best": k, "kind": KIND[k], "cost": costs[k], "costs": costs})
            ranges = []
            for b in best:
                if ranges and ranges[-1]["best"] == b["best"]:
                    ranges[-1]["r_hi"] = b["r"]
                else:
                    ranges.append({"best": b["best"], "kind": KIND[b["best"]], "r_lo": b["r"], "r_hi": b["r"]})
            # analytic crossover between consecutive winners: r* = (FPR_b-FPR_a)(1-pi) / ((FNR_a-FNR_b) pi)
            for a_, b_ in zip(ranges, ranges[1:]):
                A_, B_ = opts[a_["best"]], opts[b_["best"]]
                a_["crossover_to_next"] = (B_["fpr"] - A_["fpr"]) * (1 - pi) / ((A_["fnr"] - B_["fnr"]) * pi) \
                    if A_["fnr"] != B_["fnr"] else None
            res["by_pi"][label] = {"pi": pi, "per_r": best, "ranges": ranges}
        out["dp"][dp] = res
        L += [f"## {dp} (test prevalence {100 * pi_test:.1f}%)", "", "| Option | Kind | n | FNR | FPR |", "|---|---|---:|---:|---:|"]
        for k, v in opts.items():
            L.append(f"| {k} | {KIND[k]} | {v['n']} | {100 * v['fnr']:.1f}% | {100 * v['fpr']:.1f}% |")
        for label in ("test", "per_step_1pct", "test_no_standalone_llm", "per_step_1pct_no_standalone_llm"):
            b = res["by_pi"][label]
            L += ["", f"Cheapest option by r at π = {100 * b['pi']:.1f}% ({label}):", "",
                  "| r from | r to (grid) | Cheapest | Kind | Crossover to next (exact r) |", "|---:|---:|---|---|---:|"]
            for g in b["ranges"]:
                x = g.get("crossover_to_next")
                L.append(f"| {g['r_lo']:g} | {g['r_hi']:g} | {g['best']} | {g['kind']} | {'' if x is None else f'{x:.2f}'} |")
        L.append("")
    (OUT / "cost_ratio.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    (OUT / "cost_ratio.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
