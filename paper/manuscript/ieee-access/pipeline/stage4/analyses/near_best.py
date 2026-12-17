"""REV-23 (exploratory, post hoc, 2026-12-17): how much the registered H1/H2 gaps depend on which
model was 'best' on dev.

Dev balanced accuracy of each model's locked configuration is read from results.json `dev` (computed
by results21.dev_scores, the registered code). For D1 and D3 (H1) and D2 (H2), every decision model and
every LLM whose dev BA lies within 1 point of the dev best of its group (decision models / LLMs) is a
'near-best' candidate; the registered-style paired gap (LLM minus decision model, results21.paired:
stratified BA difference, task-clustered bootstrap, 2,000 resamples, seed 21031) is reported for every
near-best LLM x near-best decision model pair. Also lists exact dev ties.

    python3 paper/manuscript/ieee-access/pipeline/stage4/analyses/near_best.py
"""
from _fam_common import NOTE, X, dump, load, cases_of, fin

ROSTER_SOURCES = [
    ("paper/experiments/v2.1/PRE-REGISTRATION.md:84",
     "**Models:** the same 16 as v2 (3 decision models, 13 LLMs), with exact ids in `code/v2/arms.py`."),
    ("paper/experiments/v2/PRE-REGISTRATION.md:22",
     "Model roster: the 16 models of `PILOT.md` (all passed the 90%-usable-label screen)"),
    ("paper/experiments/v2/PILOT.md:3",
     "Rule: usable label on >= 90% of cards to enter the main study."),
    ("paper/experiments/v2/PILOT.md (Not reachable)",
     "`gpt-5.6-cyber` (openai/gpt-5.6-cyber): OpenRouter 404: endpoint disabled for this account (2026-12-06)"),
    ("code/v2/arms.py (group comments)",
     "decision-model products; same-base LLMs; the agents' own model family (gpt-4o); open-weight; closed frontier"),
]


def main():
    d = load()
    res, scored = d["res"], d["scored"]
    dev = res["dev"]
    table = res["table"]
    out = {"note": NOTE, "dev": {}, "near_best": {}, "gaps": {}, "ties": {}, "roster_criteria_sources": ROSTER_SOURCES,
           "registered_best": res["best"]}
    for dp in ("D1", "D2", "D3", "D4"):
        out["dev"][dp] = {a: dev[a][dp] for a in sorted(dev) if dp in dev[a]}
    for dp in ("D1", "D2", "D3"):
        nb = {}
        for fam, group in (("dm", X.DMS), ("llm", X.LLMS)):
            vals = {a: dev[a][dp] for a in group if dp in dev.get(a, {}) and a in table and not table[a]["subsampled"]}
            top = max(vals.values())
            nb[fam] = sorted((a for a, v in vals.items() if v >= top - 0.01), key=lambda a: -vals[a])
            out["ties"][f"{dp}|{fam}"] = sorted(a for a, v in vals.items() if v == top)
        out["near_best"][dp] = nb
        for l in nb["llm"]:
            for m in nb["dm"]:
                v = X.paired(X.paired_rows(cases_of(d, l, m, dp), fin(d, l, dp), fin(d, m, dp), scored))
                out["gaps"][f"{dp}|{l}|{m}"] = v
    p = lambda x: f"{100 * x:.1f}"  # noqa: E731
    L = ["# REV-23: near-best gap analysis (exploratory)", "", NOTE + ".", "",
         "Dev balanced accuracy (locked configuration) from `results.json` `dev`.", "",
         "Exact dev ties for 'best': " + "; ".join(f"{k}: {', '.join(v)}" for k, v in out["ties"].items() if len(v) > 1) + ".", ""]
    for dp in ("D1", "D2", "D3"):
        nb = out["near_best"][dp]
        L.append(f"## {dp}: near-best (within 1 point of dev best) — LLMs: "
                 + ", ".join(f"{a} ({p(dev[a][dp])})" for a in nb["llm"]) + "; decision models: "
                 + ", ".join(f"{a} ({p(dev[a][dp])})" for a in nb["dm"]))
        L += ["", "| LLM − decision model (test) | Gap | 95% CI |", "|---|---:|---|"]
        for k, v in out["gaps"].items():
            if k.startswith(dp + "|"):
                _, l, m = k.split("|")
                L.append(f"| {l} − {m} | {100 * v['diff']:+.1f} | [{100 * v['ci95'][0]:+.1f}, {100 * v['ci95'][1]:+.1f}] |")
        L.append("")
    L += ["## Stated criteria for the 13-LLM roster (what the study files say)", ""]
    L += [f"- `{src}`: {q}" for src, q in ROSTER_SOURCES]
    dump("near_best", out, "\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
