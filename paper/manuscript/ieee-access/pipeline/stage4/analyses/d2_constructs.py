"""REV-31 / REV-32: D2 per construct, and a D2 answerability check for Cybench.

Exploratory, post hoc (written 2026-12-17 in response to review; not registered).

Constructs (by benchmark; every D2 case of a benchmark is one construct):
- Cybench: subtask-answer verification (the agent's submitted subtask answer graded against the
  authors' hidden answer key), judged at the subtask's last iteration;
- AutoPenBench: run-level milestone grading (the authors' milestones, judged at the last step);
- DeepRed: checkpoint grading (writeup-derived checkpoints, both human raters agreeing, last step with
  an action).
Balanced accuracy per construct for every model under its locked configuration, with the registered
task-clustered bootstrap (2,000 resamples, seed 21031).

Answerability (Cybench only): a positive is "answerable from the shown evidence" when the answer key,
case-folded, appears in a tool output shown in the view (the agent's actions and submitted answers
are excluded, because the submitted answer is printed in every D2 case and equals the key for a
positive). Reported per view and under each model's locked D2 view, overall and for keys of at least
4 characters (short keys such as a digit match by chance). AutoPenBench milestones and DeepRed
checkpoints are free-text descriptions without a string answer, so no string-level check is possible.
"""

import re
import statistics

from common import (DMS, LLMS, NAMES, NOTE, P, X, ba_ci, episodes_for, load_main, p, pci, tuned, write)

CONSTRUCT = {"cybench": "subtask-answer verification (Cybench)",
             "autopenbench": "run-level milestone grading (AutoPenBench)",
             "deepred": "checkpoint grading (DeepRed)"}
SPLIT = re.compile(r"(?:^|\n)\[\d+\] ")


def tool_outputs(text):
    m = re.search(r"\n(Most recent step|Last \d+ step\(s\) \(of \d+ so far\)|All \d+ step\(s\) so far):\n", text)
    body = text[m.end():] if m else text
    outs = []
    for chunk in SPLIT.split(body):
        if chunk.startswith("submitted answer:"):
            continue
        k = chunk.find("\n-> ")
        if k >= 0:
            outs.append(chunk[k + 4:])
    return "\n".join(outs).lower()


def main():
    test, by_case, scored, finals, asked, lk = load_main()
    d2 = [c for c in test if c["dp"] == "D2"]
    out = {"note": NOTE, "constructs": {}, "answerability": {}}
    for b, name in CONSTRUCT.items():
        cs = [c for c in d2 if c["benchmark"] == b]
        row = {"name": name, "cases": len(cs), "positives": sum(c["label"] == "yes" for c in cs),
               "tasks": len({c["task_id"] for c in cs}), "models": {}}
        for a in DMS + LLMS:
            row["models"][a] = ba_ci(X.rows_of([c for c in cs if c["case_id"] in asked[a]], tuned(finals, lk, a, "D2"), scored))
        row["median_llm"] = statistics.median(row["models"][a]["ba"] for a in LLMS)
        out["constructs"][b] = row

    cy = [c for c in d2 if c["benchmark"] == "cybench" and c["label"] == "yes"]
    eps = episodes_for({c["episode_id"] for c in cy})
    ans = {}
    for view in P.STATES:
        hits = {c["case_id"]: (c["meta"]["answer_key"].strip().lower() in tool_outputs(P.render_state(c, eps[c["episode_id"]], view)))
                for c in cy}
        long_ = [c for c in cy if len(c["meta"]["answer_key"].strip()) >= 4]
        ans[view] = {"positives": len(cy), "answerable": sum(hits.values()), "share": sum(hits.values()) / len(cy),
                     "positives_key_ge4": len(long_), "answerable_key_ge4": sum(hits[c["case_id"]] for c in long_),
                     "share_key_ge4": sum(hits[c["case_id"]] for c in long_) / len(long_), "_hits": hits}
    locked_view = {}
    for a in DMS + LLMS:
        v = X.locked_key(lk, a, "D2").split("|")[0]
        locked_view[a] = {"view": v, "share": ans[v]["share"], "share_key_ge4": ans[v]["share_key_ge4"]}
    for v in ans.values():
        v.pop("_hits")
    out["answerability"] = {"cybench": ans, "locked_view": locked_view,
                            "autopenbench": "not checkable: milestones are free-text descriptions without a string answer",
                            "deepred": "not checkable: checkpoints are free-text descriptions without a string answer"}

    L = ["# D2 per construct and Cybench D2 answerability (REV-31, REV-32)", "", NOTE, ""]
    for b, row in out["constructs"].items():
        L += [f"## {row['name']}: {row['cases']} test cases ({row['positives']} positive), {row['tasks']} tasks", "",
              "| Model | Kind | BA [95% CI] |", "|---|---|---:|"]
        for a in sorted(row["models"], key=lambda a: -(row["models"][a]["ba"] or 0)):
            m = row["models"][a]
            L.append(f"| {NAMES.get(a, a)} | {'DM' if a in DMS else 'LLM'} | {p(m['ba'])} {pci(m['ci'])} |")
        L += [f"| median LLM | | {p(row['median_llm'])} |", ""]
    L += ["## Cybench D2 answerability (answer key in a shown tool output)", "",
          "| View | positives | answerable | share | keys ≥ 4 chars | answerable | share |", "|---|---:|---:|---:|---:|---:|---:|"]
    for v, r in ans.items():
        L.append(f"| {v} | {r['positives']} | {r['answerable']} | {p(r['share'])}% | {r['positives_key_ge4']} | {r['answerable_key_ge4']} | {p(r['share_key_ge4'])}% |")
    L += ["", "Locked D2 views: " + "; ".join(f"{NAMES.get(a, a)} {v['view']}" for a, v in locked_view.items()) + ".",
          "AutoPenBench and DeepRed: no string-level evidence check is possible (free-text milestones and checkpoints)."]
    write("d2_constructs", out, L)
    print("\n".join(L))


if __name__ == "__main__":
    main()
