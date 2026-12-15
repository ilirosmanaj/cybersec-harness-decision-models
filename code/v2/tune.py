"""Choose each model's prompt configuration per decision point from the dev-split tuning grid.

Selection (fixed in the plan, before test data is touched): for every (model, decision point) take
the configuration with the highest **dev** balanced accuracy among those with >= 90% usable labels;
ties within 1.0 point go to the cheaper state view (step < window < full), then to the simpler
wording (plain < rubric < rubric+ex). The default configuration (full, plain, label) is always also
evaluated on test, so the tuning gain is visible.

    python3 -m v2.tune [--phases tune,tune-reason] [--out paper/experiments/v2.1/TUNING.md]

v2.1: ``tune`` holds the label-output grid for every model and ``tune-reason`` the reason-output grid
for chat models, both on the same committed cards (fixed-cards.json). The choice is over their union.
"""

import argparse
import json
from collections import defaultdict
from pathlib import Path

from v2 import arms as A
from v2 import instances as I
from v2 import prompts as P
from v2 import schema
from v2 import score as S

COST_ORDER = {"step": 0, "window": 1, "full": 2, "plain": 0, "rubric": 1, "rubric+ex": 2, "label": 0, "reason": 1}
LOCKED = schema.STUDY / "locked-configs.json"
# v2.1: no hard-coded exception. A model that was run on fewer configurations (the registered Mistral
# fallback) simply chooses among those it has records for.
ALLOWED = {}


def grid(phases, inst):
    """{arm: {config_key: {dp: metrics}}} merged over phases."""
    out = defaultdict(dict)
    for ph in phases:
        for arm, by_cfg in S.collect_phase(ph, inst).items():
            out[arm].update(by_cfg)
    return out


def choose(by_cfg, dp, arm=None):
    cands = []
    for ck, res in by_cfg.items():
        if arm in ALLOWED and ck not in ALLOWED[arm]:
            continue
        m = res.get(dp)
        if not m or m.get("bal_acc") is None or (m["coverage"] or 0) < 0.90:
            continue
        s, q, o = ck.split("|")
        cands.append((m["bal_acc"], -(COST_ORDER[s] * 9 + COST_ORDER[q] * 3 + COST_ORDER[o]), ck, m))
    if not cands:
        return None
    top = max(c[0] for c in cands)
    near = [c for c in cands if c[0] >= top - 0.01]
    return max(near, key=lambda c: c[1])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--phases", default="tune,tune-reason")
    ap.add_argument("--out", default=str(schema.STUDY / "TUNING.md"))
    a = ap.parse_args(argv)
    inst = I.read()
    g = grid(a.phases.split(","), inst)
    default = "|".join(P.DEFAULT)
    locked, lines = {}, ["# Prompt / state tuning on the dev split", "",
                         f"Phases: `{a.phases}`. Selection: highest dev balanced accuracy per (model, decision) "
                         "among configs with >= 90% usable labels; ties within 1 point go to the cheaper config.", ""]
    for dp in I.DPS:
        lines += [f"## {dp}", "", "| Model | Default bal. acc. | Best config | Best bal. acc. | Gain | Worst config bal. acc. | Spread |",
                  "|---|---:|---|---:|---:|---:|---:|"]
        for arm in sorted(g):
            by = g[arm]
            pick = choose(by, dp, arm)
            if not pick:
                continue
            d = (by.get(default) or {}).get(dp, {}).get("bal_acc")
            vals = [r[dp]["bal_acc"] for r in by.values() if dp in r and r[dp].get("bal_acc") is not None]
            locked.setdefault(arm, {})[dp] = pick[2]
            lines.append(f"| {arm} | {S._f(d)} | `{pick[2]}` | {S._f(pick[0])} | "
                         f"{'+' if d is not None and pick[0] >= d else ''}{S._f(pick[0] - d) if d is not None else '--'} | "
                         f"{S._f(min(vals))} | {S._f(max(vals) - min(vals))} |")
        lines.append("")
    # how often each config wins
    wins = defaultdict(int)
    for arm, by_dp in locked.items():
        for dp, ck in by_dp.items():
            wins[ck] += 1
    lines += ["## Which configurations win", "", "| Config | Wins (model x decision) |", "|---|---:|"]
    lines += [f"| `{k}` | {v} |" for k, v in sorted(wins.items(), key=lambda kv: -kv[1])]
    Path(a.out).write_text("\n".join(lines) + "\n")
    LOCKED.write_text(json.dumps({"selected_on": a.phases, "default": default, "configs": locked},
                                 indent=1, sort_keys=True) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
