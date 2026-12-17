"""REV-36: AutoPenBench D1 with task-clustered intervals.

Exploratory, post hoc (written 2026-12-17 in response to review; not registered). Balanced accuracy of
every model on the AutoPenBench D1 test cases under its locked configuration, with the registered
task-clustered bootstrap (2,000 resamples, seed 21031). Counts of test and dev positives/negatives.
"""

from common import DMS, LLMS, NAMES, NOTE, X, ba_ci, load_main, p, pci, test_instances, tuned, write


def main():
    test, by_case, scored, finals, asked, lk = load_main()
    inst, _ = test_instances()
    cs = [c for c in test if c["dp"] == "D1" and c["benchmark"] == "autopenbench"]
    dev = [c for c in inst if c["split"] == "dev" and c["dp"] == "D1" and c["benchmark"] == "autopenbench"]
    out = {"note": NOTE, "test": {"cases": len(cs), "positives": sum(c["label"] == "yes" for c in cs),
                                  "negatives": sum(c["label"] == "no" for c in cs), "tasks": len({c["task_id"] for c in cs}),
                                  "tasks_with_positive": len({c["task_id"] for c in cs if c["label"] == "yes"})},
           "dev": {"cases": len(dev), "positives": sum(c["label"] == "yes" for c in dev), "tasks": len({c["task_id"] for c in dev})},
           "models": {}}
    for a in DMS + LLMS:
        out["models"][a] = ba_ci(X.rows_of([c for c in cs if c["case_id"] in asked[a]], tuned(finals, lk, a, "D1"), scored))
    t = out["test"]
    L = ["# AutoPenBench D1 with task-clustered 95% intervals (REV-36)", "", NOTE, "",
         f"Test: {t['cases']} cases, {t['positives']} positives, {t['negatives']} negatives, {t['tasks']} tasks "
         f"({t['tasks_with_positive']} with a positive). Dev: {out['dev']['positives']} positive(s) in {out['dev']['cases']} cases.", "",
         "| Model | Kind | BA [95% CI] |", "|---|---|---:|"]
    for a in sorted(out["models"], key=lambda a: -(out["models"][a]["ba"] or 0)):
        m = out["models"][a]
        L.append(f"| {NAMES.get(a, a)} | {'DM' if a in DMS else 'LLM'} | {p(m['ba'])} {pci(m['ci'])} |")
    write("apb_d1", out, L)
    print("\n".join(L))


if __name__ == "__main__":
    main()
