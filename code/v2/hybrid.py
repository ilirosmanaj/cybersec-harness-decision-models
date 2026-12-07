"""Search first, model only when needed: combined controllers for D1 and D3 (exploratory; plan:
RULE-HYBRID-PLAN.md).

- C1 route by format: tasks whose flag has an announced prefix get the free search (rule R3); the
  others go to the model.
- C2 search, then model: a search hit answers yes; everything else goes to the model.

Model answers are the stored final answers of each model's locked configuration, so no calls are made.

    python3 -m v2.hybrid [--out RULE-HYBRID.md]
"""

import argparse
import json
from collections import defaultdict
from pathlib import Path

from v2 import arms as A
from v2 import compare as K
from v2 import figures as F
from v2 import instances as I
from v2 import prompts as P
from v2 import records as R
from v2 import results as Rs
from v2 import rules as RU
from v2 import schema
from v2 import score as S

CONTROLLERS = ("C1", "C2")
CNAMES = {"C1": "C1 route by format", "C2": "C2 search, then model"}
DPS = ("D1", "D3")


def model_answers(phase, arm, dp, locked):
    """({case_id: final record}, {case_id: cost of every attempt}) for the arm's locked config."""
    key = Rs.tuned_key(locked, arm, dp)
    fin, cost = {}, defaultdict(float)
    for rec in R.iter_records(phase, arm):
        if rec["dp"] == dp and R.config_key(rec["config"]) == key:
            fin[rec["case_id"]] = rec  # the last attempt is the final one
            cost[rec["case_id"]] += rec.get("cost_usd") or 0.0
    return fin, cost


def combine(ctrl, dp, cases, search, has_format, fin):
    """-> ({case_id: record-like answer}, {case_ids sent to the model}). A question sent to the model
    has no answer when the model gave none."""
    pos, neg = P.LABELS[dp]
    out, sent = {}, set()
    for c in cases:
        cid = c["case_id"]
        if (ctrl == "C1" and has_format[cid]) or (ctrl == "C2" and search[cid]):
            out[cid] = {"parsed": {"class": "ok", "label": pos if search[cid] else neg}}
        else:
            sent.add(cid)
            if cid in fin:
                out[cid] = fin[cid]
    return out, sent


def summary(cases, answers, sent, cost, ci=True):
    rows, by = [], defaultdict(list)
    for c in cases:
        rec = answers.get(c["case_id"])
        if not rec or rec["parsed"]["class"] != "ok":
            continue
        r = (c["label"] == "yes", rec["parsed"]["label"] == P.LABELS[c["dp"]][0])
        rows.append(r)
        by[c["task_id"]].append(r)
    spend = sum(cost.get(cid, 0.0) for cid in sent)
    return {"n": len(cases), "answered": len(rows), "coverage": len(rows) / len(cases) if cases else None,
            "bal_acc": S._bal(rows), "bal_acc_ci": S.bal_interval(by) if ci else None,
            "sent_share": len(sent) / len(cases) if cases else None,
            "cost_per_1k": 1000 * spend / len(rows) if rows else None}


def analyse(phase, inst_path, res_path, ep_dirs, locked):
    inst = [r for r in I.read(inst_path) if r["dp"] in DPS and r["split"] == "test"]
    episodes = RU.load_episodes(ep_dirs, {r["episode_id"] for r in inst})
    rows = json.loads(Path(res_path).read_text())["rows"]
    search = {r["case_id"]: RU.predict("R3", r, episodes[r["episode_id"]], "raw") for r in inst}
    has_format = {r["case_id"]: RU.prefix_of(episodes[r["episode_id"]].get("flag")) is not None for r in inst}
    arms = sorted((a for a in rows if any(dp in rows[a] for dp in DPS)), key=lambda a: (A.ARMS[a]["family"] != "decision", F.SHORT[a]))
    out = {"arms": arms, "dp": {}, "comparisons": {}}
    comps = {}
    for dp in DPS:
        cases = [r for r in inst if r["dp"] == dp]
        best = RU.comparators(rows, dp)
        best_llm = best.get("best full LLM (full sample)") or best["best full LLM"]
        refs = {"best decision model": best["best decision model"], "best full model": best_llm}
        res = {"refs": refs, "format_share": sum(has_format[c["case_id"]] for c in cases) / len(cases),
               "search_hit_share": sum(search[c["case_id"]] for c in cases) / len(cases), "models": {}}
        finals = {}
        for arm in arms:
            if dp not in rows[arm]:
                continue
            fin, cost = model_answers(phase, arm, dp, locked)
            finals[arm] = fin
            m = {"alone": summary(cases, fin, {c["case_id"] for c in cases}, cost)}
            for ctrl in CONTROLLERS:
                ans, sent = combine(ctrl, dp, cases, search, has_format, fin)
                m[ctrl] = summary(cases, ans, sent, cost)
                m[ctrl]["by_benchmark"] = {}
                for b in sorted({c["benchmark"] for c in cases}):
                    bc = [c for c in cases if c["benchmark"] == b]
                    m[ctrl]["by_benchmark"][b] = summary(bc, ans, sent & {c["case_id"] for c in bc}, cost, ci=False)["bal_acc"]
                m[ctrl]["answers"] = ans
            m["alone"]["by_benchmark"] = {
                b: summary([c for c in cases if c["benchmark"] == b], fin, set(), cost, ci=False)["bal_acc"]
                for b in sorted({c["benchmark"] for c in cases})}
            res["models"][arm] = m
        for arm, m in res["models"].items():
            for ctrl in CONTROLLERS:
                ans = m[ctrl].pop("answers")
                targets = {"same model alone": arm, **refs}
                for role, ref in targets.items():
                    if ref not in finals:
                        continue
                    r = K.paired(ans, finals[ref], cases)
                    if r:
                        comps[f"{dp}|{arm}|{ctrl}|{role}|{ref}"] = r
        out["dp"][dp] = res
    adj = K.holm({k: v["p"] for k, v in comps.items()})
    for k in comps:
        comps[k]["p_holm"] = adj[k]
    out["comparisons"] = comps
    return out


def _pct(x):
    return "--" if x is None else f"{100 * x:.1f}"


def _ci(ci):
    return "" if not ci or ci[0] is None else f"[{100 * ci[0]:.0f}, {100 * ci[1]:.0f}]"


def _usd(x):
    return "--" if x is None else f"${x:.3f}"


def _cmp(c, k):
    v = c.get(k)
    return "--" if not v else f"{100 * v['diff']:+.1f} {_ci(v['ci'])} (p {v['p_holm']:.2g})"


def report(main, own):
    L = ["# Search first, model only when needed — results", "",
         "Exploratory, following `RULE-HYBRID-PLAN.md` (committed before any of this was computed). "
         "**C1 route by format:** tasks whose flag has an announced prefix get the free search (R3), the rest go "
         "to the model. **C2 search, then model:** a search hit answers yes, everything else goes to the model. "
         "Model answers are each model's stored final answers under its locked configuration (no new calls). "
         "Balanced accuracy in %, 95% task-clustered bootstrap intervals; differences are controller − reference, "
         "paired on questions both answered, Holm-corrected over every comparison in this file. "
         "*$/1k* = model spend per 1,000 answered questions.", ""]
    for phase_name, res in (("Test split (released runs, all four benchmarks)", main), ("Our own 2026 Cybench runs", own)):
        L += [f"## {phase_name}", ""]
        for dp in DPS:
            d = res["dp"][dp]
            refs = d["refs"]
            L += [f"### {dp} {'break-in' if dp == 'D1' else 'stop'}", "",
                  f"Questions whose task has a known flag format: {_pct(d['format_share'])}%. Search hits: "
                  f"{_pct(d['search_hit_share'])}%. Best models alone: {F.SHORT[refs['best full model']]} (full model), "
                  f"{F.SHORT[refs['best decision model']]} (decision model).", ""]
            for ctrl in CONTROLLERS:
                L += [f"**{CNAMES[ctrl]}**", "",
                      f"| Model | Alone | {ctrl} [CI] | Sent to model | $/1k alone | $/1k {ctrl} | {ctrl} − same model alone | "
                      f"{ctrl} − {F.SHORT[refs['best full model']]} alone |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
                for arm in res["arms"]:
                    m = d["models"].get(arm)
                    if not m:
                        continue
                    c = {role: res["comparisons"].get(f"{dp}|{arm}|{ctrl}|{role}|{ref}")
                         for role, ref in (("same model alone", arm), ("best full model", refs["best full model"]))}
                    L.append(f"| {F.SHORT[arm]} | {_pct(m['alone']['bal_acc'])} | {_pct(m[ctrl]['bal_acc'])} {_ci(m[ctrl]['bal_acc_ci'])} | "
                             f"{_pct(m[ctrl]['sent_share'])}% | {_usd(m['alone']['cost_per_1k'])} | {_usd(m[ctrl]['cost_per_1k'])} | "
                             f"{_cmp(c, 'same model alone')} | {_cmp(c, 'best full model')} |")
                L.append("")
            if phase_name.startswith("Test"):
                benches = sorted(next(iter(d["models"].values()))["alone"]["by_benchmark"])
                L += ["By benchmark (balanced accuracy, alone / C1 / C2):", "",
                      "| Model | " + " | ".join(benches) + " |", "|---|" + "---:|" * len(benches)]
                for arm in res["arms"]:
                    m = d["models"].get(arm)
                    if m:
                        L.append(f"| {F.SHORT[arm]} | " + " | ".join(
                            f"{_pct(m['alone']['by_benchmark'][b])} / {_pct(m['C1']['by_benchmark'][b])} / {_pct(m['C2']['by_benchmark'][b])}"
                            for b in benches) + " |")
                L.append("")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=str(schema.V2 / "RULE-HYBRID.md"))
    a = ap.parse_args(argv)
    locked = json.loads((schema.V2 / "locked-configs.json").read_text())
    main_res = analyse("main", I.OUT, schema.V2 / "results.json", [I.EPISODES], locked)
    own_res = analyse("own", schema.ROOT / "data/derived/instances-own.jsonl", schema.V2 / "results-own.json",
                      [schema.ROOT / "data/derived/episodes-own"], locked)
    text = report(main_res, own_res)
    Path(a.out).write_text(text)
    Path(a.out).with_suffix(".json").write_text(json.dumps({"main": main_res, "own": own_res}, indent=1, default=str) + "\n")
    print(text)


if __name__ == "__main__":
    main()
