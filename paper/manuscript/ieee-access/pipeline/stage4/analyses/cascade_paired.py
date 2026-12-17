"""Paired cascade differences for all 156 confidence cascades (REV-19).

EXPLORATORY, POST HOC: written 2026-12-17 in response to review (Stage 3, REV-19). Not registered; no
verdict uses it. Registered cascade results are in paper/experiments/v2.1/CASCADE.md / cascade.json.

For every cascade (decision model -> LLM, decision point), on exactly the cases the registered cascade
analysis scores (cases the LLM answered under its locked configuration), at the registered dev
threshold tau stored in cascade.json, this script computes paired task-clustered bootstrap differences
(2,000 resamples, seed 21031, results21.paired / results21._diff, D4 strata as registered) of
  cascade minus decision model alone, and cascade minus LLM alone (95% and 90% intervals).

Success criteria, FIXED IN THIS SCRIPT BEFORE IT WAS FIRST RUN:
  gap exists : LLM alone minus decision model alone, 95% lower bound > 0
  gap closed : (gap exists) and cascade minus DM alone 95% lower bound > 0
               and cascade minus LLM alone 90% lower bound > -MARGIN
  MARGIN = 1 point (the registered 1-point cascade target); also reported at 3 points (the H5 margin).

Before computing anything new, every cascade's bal_acc and escalated share are reproduced from the
stored records and asserted equal to cascade.json.

    cd code && python3 ../paper/manuscript/ieee-access/pipeline/stage4/analyses/cascade_paired.py
"""

import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "code"))
from v2 import arms as A  # noqa: E402
from v2 import cascade as C  # noqa: E402
from v2 import instances as I  # noqa: E402
from v2 import prompts as P  # noqa: E402
from v2 import results21 as X  # noqa: E402
from v2 import schema  # noqa: E402

OUT = Path(__file__).resolve().parent
MARGINS = (0.01, 0.03)
NAMED = ["D1|jev|qwen3.5-9b", "D1|jev|gpt-6-sol", "D2|jev|gpt-6-sol", "D2|decision-1|gpt-6-sol"]


def main():
    cas = json.loads((schema.STUDY / "cascade.json").read_text())
    locked = json.loads((schema.STUDY / "locked-configs.json").read_text())
    inst = I.read(I.OUT)
    dms = [n for n, s in A.ARMS.items() if s["family"] == "decision"]
    llms = [n for n, s in A.ARMS.items() if s["family"] == "llm"]
    wanted = {(arm, dp): (locked["configs"].get(arm) or {}).get(dp) or "|".join(P.DEFAULT)
              for arm in dms + llms for dp in I.DPS}
    test = C.load(["main"], wanted)
    out = {"note": "exploratory, post hoc, written 2026-12-17 in response to review (REV-19)",
           "margins_points": [100 * m for m in MARGINS], "cascades": {}, "per_dp": {}}
    for dp in I.DPS:
        cases = [r for r in inst if r["dp"] == dp and r["split"] == "test"]
        for dm in dms:
            for llm in llms:
                key = f"{dp}|{dm}|{llm}"
                if key not in cas:
                    continue
                tau = cas[key]["tau"]
                rows = C.rows_for(dm, llm, dp, cases, test)
                r = C.at(rows, tau)
                assert abs(r["bal_acc"] - cas[key]["bal_acc"]) < 1e-12, key
                assert abs(r["escalated"] - cas[key]["escalated"]) < 1e-12, key
                assert len(rows) == cas[key]["n_test"], key
                # (task, stratum, truth, cascade pred, other pred); stratum as results21 (D4 strata)
                casc = [(t, st, y, lp if conf < tau else dpred) for t, st, y, dpred, conf, lp, _, _ in rows]
                vs_dm = [(t, st, y, cp, r_[3]) for (t, st, y, cp), r_ in zip(casc, rows)]
                vs_llm = [(t, st, y, cp, r_[5]) for (t, st, y, cp), r_ in zip(casc, rows)]
                llm_dm = [(r_[0], r_[1], r_[2], r_[5], r_[3]) for r_ in rows]
                a, b, g = X.paired(vs_dm), X.paired(vs_llm), X.paired(llm_dm)
                rec = {"tau": tau, "n": len(rows), "escalated": r["escalated"], "bal_acc": r["bal_acc"],
                       "cascade_minus_dm": a, "cascade_minus_llm": b, "llm_minus_dm": g,
                       "gap_exists": bool(g and g["ci95"][0] is not None and g["ci95"][0] > 0)}
                for m in MARGINS:
                    rec[f"closed_{round(100 * m)}"] = bool(
                        rec["gap_exists"] and a["ci95"][0] > 0 and b["ci90"][0] > -m)
                    rec[f"noninferior_{round(100 * m)}"] = bool(b["ci90"][0] > -m)
                out["cascades"][key] = rec
        rs = [v for k, v in out["cascades"].items() if k.startswith(dp + "|")]
        out["per_dp"][dp] = {
            "cascades": len(rs),
            "gap_exists": sum(v["gap_exists"] for v in rs),
            **{f"closed_{round(100 * m)}": sum(v[f"closed_{round(100 * m)}"] for v in rs) for m in MARGINS},
            **{f"noninferior_{round(100 * m)}": sum(v[f"noninferior_{round(100 * m)}"] for v in rs) for m in MARGINS},
            "cascade_gt_dm": sum(v["cascade_minus_dm"]["ci95"][0] > 0 for v in rs),
            "median_escalated": statistics.median(v["escalated"] for v in rs),
            "median_gain_vs_dm": statistics.median(v["cascade_minus_dm"]["diff"] for v in rs),
            "median_diff_vs_llm": statistics.median(v["cascade_minus_llm"]["diff"] for v in rs),
            "within1_point_estimate": sum(v["bal_acc"] >= cas[k]["llm_alone"]["bal_acc"] - 0.01
                                          for k, v in out["cascades"].items() if k.startswith(dp + "|")),
        }
    (OUT / "cascade_paired.json").write_text(json.dumps(out, indent=1, sort_keys=True, default=list) + "\n")
    pc = lambda x: f"{100 * x:+.1f}"  # noqa: E731
    ci = lambda v, k: f"[{100 * v[k][0]:+.1f}, {100 * v[k][1]:+.1f}]"  # noqa: E731
    L = ["# Paired cascade differences (exploratory, post hoc)", "",
         "Written 2026-12-17 in response to review (REV-19). Not registered; no verdict uses it. Paired task-clustered "
         "bootstrap (2,000 resamples, seed 21031, `results21.paired`), on the cases and at the dev thresholds of the "
         "registered cascade analysis (reproduced exactly from the records and asserted against `cascade.json`).", "",
         "Criteria fixed in the script before it was first run: a gap exists when LLM alone minus decision model alone has "
         "a 95% lower bound above 0; the cascade closes it when, in addition, cascade minus decision model alone has a 95% "
         "lower bound above 0 and cascade minus LLM alone has a 90% lower bound above −1 point (non-inferiority at the "
         "registered 1-point target); the 3-point margin (the H5 margin) is reported as well.", "",
         "| Decision | Cascades | Gap exists | Closed (1 pt) | Closed (3 pt) | Cascade > DM alone (95%) | Non-inferior to LLM (1 pt) | "
         "Non-inferior (3 pt) | Within 1 pt (point estimate, registered) | Median escalated | Median gain vs DM | Median diff vs LLM |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for dp, s in out["per_dp"].items():
        L.append(f"| {dp} | {s['cascades']} | {s['gap_exists']} | {s['closed_1']} | {s['closed_3']} | {s['cascade_gt_dm']} | "
                 f"{s['noninferior_1']} | {s['noninferior_3']} | {s['within1_point_estimate']} | {100 * s['median_escalated']:.1f}% | "
                 f"{pc(s['median_gain_vs_dm'])} | {pc(s['median_diff_vs_llm'])} |")
    L += ["", "## Pairings named in the paper", "",
          "| Cascade | Escalated | Cascade − DM alone [95%] | Cascade − LLM alone [95%] (90%) | LLM − DM alone [95%] | Closed 1 pt / 3 pt |",
          "|---|---:|---|---|---|---|"]
    for k in NAMED:
        v = out["cascades"][k]
        L.append(f"| {k} | {100 * v['escalated']:.1f}% | {pc(v['cascade_minus_dm']['diff'])} {ci(v['cascade_minus_dm'], 'ci95')} | "
                 f"{pc(v['cascade_minus_llm']['diff'])} {ci(v['cascade_minus_llm'], 'ci95')} ({ci(v['cascade_minus_llm'], 'ci90')}) | "
                 f"{pc(v['llm_minus_dm']['diff'])} {ci(v['llm_minus_dm'], 'ci95')} | {v['closed_1']} / {v['closed_3']} |")
    L += ["", "## All cascades", "", "| Cascade | Esc. | Casc − DM [95%] | Casc − LLM [90%] | LLM − DM [95%] | Gap | Closed 1/3 |",
          "|---|---:|---|---|---|---|---|"]
    for k, v in out["cascades"].items():
        L.append(f"| {k} | {100 * v['escalated']:.1f}% | {pc(v['cascade_minus_dm']['diff'])} {ci(v['cascade_minus_dm'], 'ci95')} | "
                 f"{pc(v['cascade_minus_llm']['diff'])} {ci(v['cascade_minus_llm'], 'ci90')} | {pc(v['llm_minus_dm']['diff'])} "
                 f"{ci(v['llm_minus_dm'], 'ci95')} | {v['gap_exists']} | {v['closed_1']}/{v['closed_3']} |")
    (OUT / "cascade_paired.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:14]))


if __name__ == "__main__":
    main()
