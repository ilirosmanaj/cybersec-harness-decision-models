"""Confidence cascade (v2.1, secondary analysis fixed in PRE-REGISTRATION.md before data).

A decision model answers every case. A case goes on to a full LLM when the decision model's
probability for its own answer is below a threshold tau. tau is chosen on **dev**: the smallest tau
whose dev balanced accuracy is within 1 point of the LLM's own dev balanced accuracy. Test then
reports, at that tau, the balanced accuracy, the cost per 1,000 decisions (the decision call for
every case plus the LLM call for escalated cases, every attempt counted) and the share escalated,
together with the whole test curve over tau.

Cases the LLM answered under its locked configuration are used. A case the decision model did not
answer (or answered without a probability) is always escalated. Cost is at list price
(``prices-v2.1.json``), every attempt counted; D4 balanced accuracy is the mean over its
(benchmark, checkpoint) strata, as everywhere in v2.1.

    python3 -m v2.cascade [--dev-phases tune,tune-reason] [--test-phase main]
"""

import argparse
import json
from collections import defaultdict
from pathlib import Path

from v2 import arms as A
from v2 import instances as I
from v2 import prices as PR
from v2 import prompts as P
from v2 import records as R
from v2 import schema
from v2 import score as S

MARGIN = 0.01


def load(phases, wanted):
    """-> {(arm, case_id): (final record, total cost of every attempt)} for each arm's wanted config.
    wanted: {(arm, dp): config_key}."""
    prices = json.loads((schema.STUDY / "prices-v2.1.json").read_text())["models"]
    fin, cost = {}, defaultdict(float)
    for ph in phases:
        for rec in R.iter_records(ph):
            if wanted.get((rec["arm"], rec["dp"])) != R.config_key(rec["config"]):
                continue
            k = (rec["arm"], rec["case_id"])
            if k not in fin or R.order(rec) >= R.order(fin[k]):
                fin[k] = rec
            lc = PR.list_cost(rec, prices) if rec.get("usage") else None
            cost[k] += lc if lc is not None else (rec.get("cost_usd") or 0.0)
    return {k: (v, cost[k]) for k, v in fin.items()}


def rows_for(dm, llm, dp, cases, data):
    """[(task, stratum, truth, dm_pred, dm_conf, llm_pred, dm_cost, llm_cost)] on cases the LLM answered.
    A decision-model non-answer gets confidence -1, so it is escalated at every tau > 0."""
    pos = P.LABELS[dp][0]
    out = []
    for c in cases:
        a, b = data.get((dm, c["case_id"])), data.get((llm, c["case_id"]))
        if not a or not b or b[0]["parsed"]["class"] != "ok":
            continue
        lab = a[0]["parsed"].get("label") if a[0]["parsed"]["class"] == "ok" else None
        conf = (a[0]["parsed"].get("probabilities") or {}).get(lab) if lab else None
        out.append((c["task_id"], S.stratum(c), c["label"] == "yes", lab == pos,
                    -1.0 if conf is None else float(conf), b[0]["parsed"]["label"] == pos, a[1], b[1]))
    return out


def at(rows, tau):
    """Balanced accuracy, cost per 1k and escalation share of the cascade at tau."""
    preds = [(st, t, lp if conf < tau else dp_) for _, st, t, dp_, conf, lp, _, _ in rows]
    esc = sum(1 for r in rows if r[4] < tau)
    cost = sum(r[6] + (r[7] if r[4] < tau else 0.0) for r in rows)
    return {"bal_acc": S._bal(preds), "cost_per_1k": 1000 * cost / len(rows) if rows else None,
            "escalated": esc / len(rows) if rows else None}


def taus(rows):
    return sorted({r[4] for r in rows if r[4] >= 0} | {1.0 + 1e-9})


def choose_tau(dev_rows):
    llm_alone = S._bal([(r[1], r[2], r[5]) for r in dev_rows])
    if llm_alone is None:
        return None, None
    for tau in [0.0] + taus(dev_rows):
        b = at(dev_rows, tau)["bal_acc"]
        if b is not None and b >= llm_alone - MARGIN:
            return tau, llm_alone
    return 1.0 + 1e-9, llm_alone


def ci(rows, tau):
    by = defaultdict(list)
    for r in rows:
        by[r[0]].append((r[1], r[2], r[5] if r[4] < tau else r[3]))
    return S.bal_interval(by)


def analyse(locked, inst, dev_phases, test_phase, dms, llms):
    wanted = {(arm, dp): (locked["configs"].get(arm) or {}).get(dp) or "|".join(P.DEFAULT)
              for arm in dms + llms for dp in I.DPS}
    dev = load(dev_phases, wanted)
    test = load([test_phase], wanted)
    out = {}
    for dp in I.DPS:
        dev_cases = [r for r in inst if r["dp"] == dp and r["split"] == "dev"]
        test_cases = [r for r in inst if r["dp"] == dp and r["split"] == "test"]
        for dm in dms:
            for llm in llms:
                dr = rows_for(dm, llm, dp, dev_cases, dev)
                tr = rows_for(dm, llm, dp, test_cases, test)
                if not dr or not tr:
                    continue
                tau, llm_dev = choose_tau(dr)
                if tau is None:
                    continue
                res = at(tr, tau)
                res.update({"tau": tau, "llm_dev_bal_acc": llm_dev, "n_dev": len(dr), "n_test": len(tr),
                            "bal_acc_ci": ci(tr, tau),
                            "dm_alone": at(tr, 0.0), "llm_alone": at(tr, 1.0 + 1e-9),
                            "curve": [dict(tau=t, **at(tr, t)) for t in taus(tr)[:: max(1, len(taus(tr)) // 40)]]})
                out[f"{dp}|{dm}|{llm}"] = res
    return out


def report(res):
    L = ["# Confidence cascade (secondary analysis, v2.1)", "",
         "The decision model answers every case; a case goes on to the LLM when the decision model's probability for "
         "its own answer is below tau. tau is chosen on dev (smallest tau within 1 point of the LLM's dev balanced "
         "accuracy); every number below is on test. Cost counts the decision call for every case plus the LLM call for "
         "escalated cases.", ""]
    for dp in I.DPS:
        keys = [k for k in res if k.startswith(dp + "|")]
        if not keys:
            continue
        L += [f"## {dp}", "", "| Decision model | LLM | tau (dev) | Escalated | Bal. acc. [95% CI] | LLM alone | Decision model alone | "
              "$ / 1k cascade | $ / 1k LLM alone | n |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for k in sorted(keys, key=lambda k: -(res[k]["bal_acc"] or 0)):
            _, dm, llm = k.split("|")
            r = res[k]
            L.append(f"| {dm} | {llm} | {min(r['tau'], 1.0):.3f} | {S._f(r['escalated'], nd=0)}% | {S._f(r['bal_acc'])} "
                     f"{S._ci(r['bal_acc_ci'])} | {S._f(r['llm_alone']['bal_acc'])} | {S._f(r['dm_alone']['bal_acc'])} | "
                     f"{r['cost_per_1k']:.3f} | {r['llm_alone']['cost_per_1k']:.3f} | {r['n_test']} |")
        L.append("")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dev-phases", default="tune,tune-reason")
    ap.add_argument("--test-phase", default="main")
    ap.add_argument("--instances", default=str(I.OUT))
    ap.add_argument("--locked", default=str(schema.STUDY / "locked-configs.json"))
    ap.add_argument("--out", default=str(schema.STUDY / "CASCADE.md"))
    ap.add_argument("--json", default=str(schema.STUDY / "cascade.json"))
    a = ap.parse_args(argv)
    locked = json.loads(Path(a.locked).read_text())
    inst = I.read(a.instances)
    dms = [n for n, s in A.ARMS.items() if s["family"] == "decision"]
    llms = [n for n, s in A.ARMS.items() if s["family"] == "llm"]
    res = analyse(locked, inst, a.dev_phases.split(","), a.test_phase, dms, llms)
    Path(a.out).write_text(report(res) + "\n")
    Path(a.json).write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    print(f"{len(res)} cascades -> {a.out}")


if __name__ == "__main__":
    main()
