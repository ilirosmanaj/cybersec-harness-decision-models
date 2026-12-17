"""Test-retest scores: balanced accuracy of the main test run and of the ``latency-2`` re-ask on the same cases (exploratory).

POST HOC: written on 2026-12-18 for the IEEE Access revision, after the results, in answer to a reviewer
who asked for the scores of both passes, not only their label agreement (revision21_dm, section D). Not
registered; no verdict uses it. The registered results are in RESULTS.md / results.json; nothing here
changes them. Every number comes from the stored records, the instance file and locked-configs.json; no
model or network calls. Deterministic (no resampling).

The registered bootstrap intervals resample tasks and hold each model's answers fixed, so they leave out
run-to-run noise. ``latency-2`` re-asked 200 test cases per model (50 per decision) under the model's
locked configuration. For each model, on the cases answered in both the main test run and ``latency-2``
under the same case and configuration (exactly the cases of revision21_dm's ``latency-2_vs_main``):

- balanced accuracy (BA) of the main-run labels and of the ``latency-2`` labels per decision, with the
  study's truth labels and positive option (results21.paired_rows / results21.ba). D1-D3 are scored as
  registered (one stratum). D4 is scored as plain BA over the re-asked cases (pooled, results21's
  ``pooled=True``): the registered D4 metric is a mean over (benchmark, checkpoint) strata, which 50
  cases cannot support;
- the macro mean over D1-D4 for each pass, and the difference ``latency-2 - main`` per decision and macro;
- counts: cases per decision, positives (truth) per decision, label flips between the passes;
- across models: median and max |macro difference|, max |per-decision difference|.

The run asserts that its both-answered counts, agreement and flips equal ``D.models.<arm>.latency-2_vs_main``
in dm.json, and that every ``latency-2`` record is a test case under the model's locked configuration.

    cd code && python3 -m v2.revision21_retest_scores

Writes paper/experiments/v2.1/revision/{retest_scores.json, RETEST-SCORES.md}.
"""

import json
import statistics

from v2 import instances as I
from v2 import results21 as X
from v2 import schema
from v2.revision21_dm import OUT, load, nm, pt, table

NOTE = ("Post hoc: written on 2026-12-18 for the IEEE Access revision, after the results. Not registered; "
        "no verdict uses it. Exploratory; about 50 cases per decision and model.")
RETEST = "latency-2"


def per_model(arm, cases_by_dp, main, retest, locked):
    out, macro_main, macro_re = {}, [], []
    for dp in I.DPS:
        ck = X.locked_key(locked, arm, dp)
        fre = retest.get((arm, ck), {})
        cases = [c for c in cases_by_dp[dp] if c["case_id"] in fre]
        # pooled=True: one stratum for every decision (D1-D3 are one stratum anyway; D4 plain BA)
        rows = X.paired_rows(cases, main.get((arm, ck), {}), fre, set(), pooled=True)
        a = X.ba([r[:4] for r in rows])
        b = X.ba([(t, s, y, pb) for t, s, y, _, pb in rows])
        out[dp] = {"config": ck, "reasked": len(cases), "both_answered": len(rows),
                   "positives": sum(1 for r in rows if r[2]), "flips": sum(1 for r in rows if r[3] != r[4]),
                   "ba_main": a, "ba_retest": b, "diff": None if a is None or b is None else b - a}
        macro_main.append(a)
        macro_re.append(b)
    ok = all(x is not None for x in macro_main + macro_re)
    mm = statistics.fmean(macro_main) if ok else None
    mr = statistics.fmean(macro_re) if ok else None
    tot = {k: sum(out[dp][k] for dp in I.DPS) for k in ("reasked", "both_answered", "positives", "flips")}
    return {"by_dp": out, "macro_main": mm, "macro_retest": mr, "macro_diff": None if mm is None else mr - mm,
            "totals": tot, "agreement": 1 - tot["flips"] / tot["both_answered"] if tot["both_answered"] else None}


def report(res):
    s = res["summary"]
    L = ["# Test-retest scores: main test run vs the `latency-2` re-ask (study v2.1, exploratory)", "",
         f"**{res['note']}** Script: `code/v2/revision21_retest_scores.py`; numbers in `retest_scores.json`. "
         "No model calls; stored records only.", "",
         "The registered bootstrap intervals resample tasks and hold each model's answers fixed, so they do not "
         "include run-to-run noise. `latency-2` re-asked 200 test cases per model (50 per decision) under the model's "
         "locked configuration. Below, both passes are scored on the same cases: those answered in both the main run "
         "and `latency-2` under the same case and configuration (the cases of `DM.md` section D, whose counts and "
         "agreement this run reproduces). BA uses the study's truth labels. D1-D3 are scored as registered. "
         "**D4 is plain balanced accuracy over the re-asked cases**, not the registered D4 metric (a mean over "
         "(benchmark, checkpoint) strata, which 50 cases cannot support). Macro = mean over D1-D4. "
         "Δ = `latency-2` − main, in BA points.", "",
         "**About 50 cases per decision (about 200 per model), so each per-decision BA, and each difference, is itself "
         "noisy; read the table as the size of run-to-run changes, not as estimates of any model's accuracy.**", "",
         "## Per model", ""]
    rows = []
    for arm in res["order"]:
        m = res["models"][arm]
        cells = [nm(arm), f"{m['totals']['both_answered']}/{m['totals']['reasked']}", m["totals"]["flips"],
                 pt(m["macro_main"]), pt(m["macro_retest"]), pt(m["macro_diff"], sign=True)]
        for dp in I.DPS:
            d = m["by_dp"][dp]
            cells.append(f"{pt(d['ba_main'])} → {pt(d['ba_retest'])} ({pt(d['diff'], sign=True)})")
        rows.append(cells)
    L += table(["Model", "Both answered / re-asked", "Flips", "Macro main", "Macro re-ask", "Macro Δ"]
               + [f"{dp} main → re-ask (Δ)" for dp in I.DPS], rows)
    L += ["", "## Counts per decision (both answered / positives / label flips)", ""]
    rows = [[nm(arm)] + [f"{res['models'][arm]['by_dp'][dp]['both_answered']} / {res['models'][arm]['by_dp'][dp]['positives']} / "
                         f"{res['models'][arm]['by_dp'][dp]['flips']}" for dp in I.DPS] for arm in res["order"]]
    L += table(["Model"] + list(I.DPS), rows)
    L += ["", "## Across the models", "",
          f"- |macro Δ|: median {pt(s['median_abs_macro_diff'], 2)} points, max {pt(s['max_abs_macro_diff'], 2)} "
          f"({nm(s['max_abs_macro_diff_model'])}).",
          f"- |per-decision Δ|: max {pt(s['max_abs_dp_diff'], 2)} points ({nm(s['max_abs_dp_diff_at'][0])}, "
          f"{s['max_abs_dp_diff_at'][1]}); median {pt(s['median_abs_dp_diff'], 2)} over all {s['n_dp_cells']} model × decision cells.",
          f"- Models whose labels did not change at all: {', '.join(nm(a) for a in s['no_flip_models']) or 'none'}.", "",
          "## Plain reading", "",
          f"Re-asking the same cases moves a model's macro BA by a median of {pt(s['median_abs_macro_diff'], 1)} points "
          f"(at most {pt(s['max_abs_macro_diff'], 1)}). This is run-to-run noise that the registered intervals, which hold "
          "answers fixed, do not contain. Single decisions move more (up to "
          f"{pt(s['max_abs_dp_diff'], 1)} points), but at about 50 cases a few flipped labels move BA by several points, "
          "so these per-decision differences are themselves imprecise. Exploratory and post hoc; no verdict changes.", ""]
    return "\n".join(L)


def main():
    inst = I.read(I.OUT)
    test = [r for r in inst if r["split"] == "test"]
    by_case = {c["case_id"]: c for c in test}
    locked = json.loads((schema.STUDY / "locked-configs.json").read_text())
    dm = json.loads((OUT / "dm.json").read_text())["D"]["models"]
    retest = load([RETEST])[0]
    arms = sorted({a for a, _ in retest})
    # every re-ask is a test case under the model's locked configuration
    for (arm, ck), recs in retest.items():
        for cid, r in recs.items():
            assert cid in by_case and ck == X.locked_key(locked, arm, r["dp"]), (arm, ck, cid)
    wanted = {(a, X.locked_key(locked, a, dp)) for a in arms for dp in I.DPS}
    main_fin = load(["main"], keep=lambda a, ck: (a, ck) in wanted)[0]
    cases_by_dp = {dp: [c for c in test if c["dp"] == dp] for dp in I.DPS}
    order = [a for a in X.DMS + X.LLMS if a in arms]
    assert len(order) == len(arms) == 16, arms
    models = {}
    for arm in order:
        m = per_model(arm, cases_by_dp, main_fin, retest, locked)
        ref = dm[arm]["latency-2_vs_main"]
        assert m["totals"]["reasked"] == ref["matched_cases"], arm
        assert m["totals"]["both_answered"] == ref["both_answered"], arm
        assert m["totals"]["flips"] == ref["disagreements"], arm
        assert abs(m["agreement"] - ref["agreement"]) < 1e-12, arm
        models[arm] = m
    macro = {a: abs(models[a]["macro_diff"]) for a in order}
    cells = {(a, dp): abs(models[a]["by_dp"][dp]["diff"]) for a in order for dp in I.DPS}
    top = max(cells, key=lambda k: (cells[k], k))
    summary = {"median_abs_macro_diff": statistics.median(macro.values()), "max_abs_macro_diff": max(macro.values()),
               "max_abs_macro_diff_model": max(order, key=lambda a: (macro[a], a)),
               "max_abs_dp_diff": cells[top], "max_abs_dp_diff_at": list(top),
               "median_abs_dp_diff": statistics.median(cells.values()), "n_dp_cells": len(cells),
               "no_flip_models": [a for a in order if models[a]["totals"]["flips"] == 0]}
    res = {"note": NOTE, "retest_phase": RETEST, "order": order, "models": models, "summary": summary,
           "d4_metric": "plain (pooled) balanced accuracy over the re-asked cases, not the registered stratum mean",
           "checks": "both-answered counts, agreement and flips equal dm.json D.models.<arm>.latency-2_vs_main",
           "meta": {"instances_sha256": schema.sha256_file(I.OUT),
                    "locked_sha256": schema.sha256_file(schema.STUDY / "locked-configs.json"),
                    "dm_sha256": schema.sha256_file(OUT / "dm.json")}}
    (OUT / "retest_scores.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    (OUT / "RETEST-SCORES.md").write_text(report(res))
    print(f"wrote {OUT / 'RETEST-SCORES.md'}, retest_scores.json")


if __name__ == "__main__":
    main()
