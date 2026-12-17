"""Single-cell swap for REV-1 (exploratory, post hoc, written 2026-12-17 in response to review).

The registered H5 test (code/v2/results21.py) compares each decision wrapper with its base model, each
under its own locked configuration on every decision. Here only ONE cell changes: Decision-1 on D2 uses
the registered default configuration instead of its locked one; every other cell (Decision-1 on D1, D3,
D4 and Qwen 3.5 9B on all four) keeps its locked configuration. The same paired, task-clustered
bootstrap (2,000 resamples, seed 21031) and the registered mean-over-decisions effect are used. The same
swap is applied to the registered H2 cell (Kimi K3 minus Decision-1 on D2). No verdict changes.

    cd code && python3 ../paper/manuscript/ieee-access/pipeline/stage4/analyses/single_cell_swap.py
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "code"))
from v2 import instances as I, results21 as X, schema

OUT = Path(__file__).with_suffix(".json")
inst = I.read(I.OUT)
cases = [r for r in inst if r["split"] == "test"]
by_case = {r["case_id"]: r for r in cases}
scored = X.scored_strata(cases)
finals, _cost, asked = X.load_phase(["main"], by_case)
locked = json.loads((schema.STUDY / "locked-configs.json").read_text())
lock = lambda a, d: X.locked_key(locked, a, d)  # noqa: E731

def common(a, b, dp):
    return [by_case[c] for c in sorted(asked[a] & asked[b]) if by_case[c]["dp"] == dp]

def macro(a, b, cfg_a, cfg_b):
    rows = []
    for d in I.DPS:
        rows += [(t, (d, st), y, pa, pb) for t, st, y, pa, pb in
                 X.paired_rows(common(a, b, d), finals[(a, cfg_a(a, d))], finals[(b, cfg_b(b, d))], scored)]
    return X.paired(rows, diff=X._macro_diff)

swap = lambda a, d: X.DEFAULT if (a == "decision-1" and d == "D2") else lock(a, d)  # noqa: E731
res = {"note": "exploratory, post hoc (2026-12-17); only Decision-1's D2 cell uses the default configuration",
       "default_config": X.DEFAULT, "decision1_locked_D2": lock("decision-1", "D2")}
res["registered_h5_decision1"] = macro("decision-1", "qwen3.5-9b", lock, lock)
res["swap_h5_decision1"] = macro("decision-1", "qwen3.5-9b", swap, lock)
res["swap_h5_decision1"]["equivalent_pm3"] = res["swap_h5_decision1"]["ci90"][0] > -0.03 and res["swap_h5_decision1"]["ci90"][1] < 0.03
cs = common("kimi-k3", "decision-1", "D2")
res["registered_h2_kimi_minus_decision1"] = X.paired(X.paired_rows(cs, finals[("kimi-k3", lock("kimi-k3", "D2"))], finals[("decision-1", lock("decision-1", "D2"))], scored))
res["swap_h2_kimi_minus_decision1"] = X.paired(X.paired_rows(cs, finals[("kimi-k3", lock("kimi-k3", "D2"))], finals[("decision-1", X.DEFAULT)], scored))
OUT.write_text(json.dumps(res, indent=1, default=str) + "\n")
for k, v in res.items():
    print(k, v)
