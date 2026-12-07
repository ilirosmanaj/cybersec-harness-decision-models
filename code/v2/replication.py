"""Compare the released-runs cohort with our own Cybench runs (exploratory replication table).

    python3 -m v2.replication [--main results.json] [--own results-own.json] [--out REPLICATION.md]

The own cohort holds only Cybench runs, so each model's own-run score is set beside its score on the
whole released test split *and* on the released runs' Cybench slice. Differences between the last two
are the like-for-like check of whether results hold for 2026 agent models.
"""

import argparse
import json
from pathlib import Path

from v2 import arms as A
from v2 import figures as F
from v2 import instances as I
from v2 import schema


def _f(x):
    return "--" if x is None else f"{100 * x:.1f}"


def best(rows_by_arm, family):
    vals = [(v, a) for a, v in rows_by_arm.items() if v is not None and (A.ARMS[a]["family"] == "decision") == (family == "decision")]
    return max(vals) if vals else (None, None)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--main", default=str(schema.V2 / "results.json"))
    ap.add_argument("--own", default=str(schema.V2 / "results-own.json"))
    ap.add_argument("--out", default=str(schema.V2 / "REPLICATION.md"))
    a = ap.parse_args(argv)
    main_res, own_res = json.loads(Path(a.main).read_text()), json.loads(Path(a.own).read_text())
    arms = sorted(set(main_res["rows"]) & set(own_res["rows"]), key=lambda x: (A.ARMS[x]["family"] != "decision", F.SHORT[x]))
    L = ["# Study v2 — released runs vs our own Cybench runs", "",
         "Tuned balanced accuracy on the test split. *All* = every released benchmark; *Cybench* = the released runs' "
         "Cybench slice (2024 agent models); *Own* = our own Cybench runs with five 2026 open models "
         "(`RESULTS-OWN.md`, tag `v2-own-freeze`). Exploratory: no correction for multiple comparisons.", ""]
    summary = []
    for dp in I.DPS:
        cols = {"all": {}, "cyb": {}, "own": {}}
        for x in arms:
            cols["all"][x] = main_res["rows"][x].get(dp, {}).get("tuned", {}).get("bal_acc")
            cols["cyb"][x] = (main_res["by_benchmark"].get(x, {}).get(f"{dp}|cybench") or [None])[0]
            cols["own"][x] = own_res["rows"][x].get(dp, {}).get("tuned", {}).get("bal_acc")
        L += [f"## {dp}", "", "| Model | Family | All | Cybench | Own | Own − Cybench |", "|---|---|---:|---:|---:|---:|"]
        for x in sorted(arms, key=lambda x: -(cols["own"][x] or 0)):
            c, o = cols["cyb"][x], cols["own"][x]
            L.append(f"| {F.SHORT[x]} | {A.ARMS[x]['family']} | {_f(cols['all'][x])} | {_f(c)} | {_f(o)} | "
                     f"{'--' if c is None or o is None else f'{100 * (o - c):+.1f}'} |")
        row = {"dp": dp}
        for k in ("all", "cyb", "own"):
            bd, bl = best(cols[k], "decision"), best(cols[k], "llm")
            row[k] = {"best_dm": bd[0], "best_dm_name": F.SHORT.get(bd[1]), "best_llm": bl[0], "best_llm_name": F.SHORT.get(bl[1]),
                      "gap": None if bd[0] is None or bl[0] is None else bl[0] - bd[0]}
        summary.append(row)
        L.append("")
    L += ["## Gap between the best full model and the best decision model", "",
          "| Decision point | All (released) | Cybench (released) | Own (2026 models) |", "|---|---:|---:|---:|"]
    for r in summary:
        L.append(f"| {r['dp']} | " + " | ".join(f"{_f(r[k]['gap'])} pts ({r[k]['best_llm_name']} vs {r[k]['best_dm_name']})" for k in ("all", "cyb", "own")) + " |")
    Path(a.out).write_text("\n".join(L) + "\n")
    Path(a.out).with_suffix(".json").write_text(json.dumps(summary, indent=1) + "\n")
    print("\n".join(L[-7:]))


if __name__ == "__main__":
    main()
