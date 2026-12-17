"""Paired rule-versus-model differences on D1 and D3 (REV-20).

EXPLORATORY, POST HOC: written 2026-12-17 in response to review (Stage 3, REV-20). Not registered; no
verdict uses it. The rule baselines themselves are in paper/experiments/v2.1/results.json (baselines).

Rule predictions are computed exactly as results21.baselines does (rules.predict(rule, case, episode,
"raw"), i.e. on unclipped step text). For rules R2 and R3, on D1 and D3, the paired task-clustered
bootstrap difference (2,000 resamples, seed 21031, results21.paired) of rule minus each decision model
and rule minus the dev-best LLM (results.json best.<dp>.llm), on the cases the model answered under
its locked configuration.

    cd code && python3 ../paper/manuscript/ieee-access/pipeline/stage4/analyses/rule_paired.py
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "code"))
from v2 import instances as I  # noqa: E402
from v2 import prompts as P  # noqa: E402
from v2 import results21 as X  # noqa: E402
from v2 import rules as RL  # noqa: E402
from v2 import schema  # noqa: E402

OUT = Path(__file__).resolve().parent


def main():
    res = json.loads((schema.STUDY / "results.json").read_text())
    locked = json.loads((schema.STUDY / "locked-configs.json").read_text())
    inst = I.read(I.OUT)
    test = [r for r in inst if r["split"] == "test"]
    by_case = {r["case_id"]: r for r in test}
    scored = X.scored_strata(test)
    finals, _cost, asked = X.load_phase(["main"], by_case)
    episodes = {}
    for f in sorted(Path(I.EPISODES).glob("*.jsonl")):
        for e in schema.read_episodes(f):
            episodes[e["episode_id"]] = e
    out = {"note": "exploratory, post hoc, written 2026-12-17 in response to review (REV-20)", "comparisons": {}}
    L = ["# Rule versus model, paired (exploratory, post hoc)", "",
         "Written 2026-12-17 in response to review (REV-20). Not registered. Paired task-clustered bootstrap "
         "(2,000 resamples, seed 21031, `results21.paired`) of rule minus model on the cases the model answered. "
         "Rules read unclipped step text (as in the registered baselines); R3 uses the answer key's flag prefix.", "",
         "| Decision | Rule | Model | n | Rule − model [95% CI] | Excludes 0 |", "|---|---|---|---:|---|---|"]
    for dp in ("D1", "D3"):
        models = list(X.DMS) + [res["best"][dp]["llm"]]
        cases = [c for c in test if c["dp"] == dp]
        for rule in ("R2", "R3"):
            rp = {c["case_id"]: RL.predict(rule, c, episodes[c["episode_id"]], "raw") for c in cases}
            for m in models:
                fin = finals[(m, X.locked_key(locked, m, dp))]
                rows = []
                for c in cases:
                    if c["case_id"] not in asked[m]:
                        continue
                    rec = fin.get(c["case_id"])
                    if not rec or rec["parsed"]["class"] != "ok":
                        continue
                    rows.append((c["task_id"], X.stratum_of(c, scored), c["label"] == "yes", bool(rp[c["case_id"]]),
                                 rec["parsed"]["label"] == P.LABELS[dp][0]))
                v = X.paired(rows)
                v["excludes_zero"] = v["ci95"][0] > 0 or v["ci95"][1] < 0
                v["role"] = "dev-best LLM" if m == res["best"][dp]["llm"] else "decision model"
                out["comparisons"][f"{dp}|{rule}|{m}"] = v
                L.append(f"| {dp} | {RL.NAMES[rule]} | {m} ({v['role']}) | {v['n']} | {100 * v['diff']:+.1f} "
                         f"[{100 * v['ci95'][0]:+.1f}, {100 * v['ci95'][1]:+.1f}] | {'yes' if v['excludes_zero'] else 'no'} |")
        # check the rule BA on all cases reproduces the registered baseline
        for rule in ("R2", "R3"):
            rows = [(c["task_id"], X.stratum_of(c, scored), c["label"] == "yes",
                     bool(RL.predict(rule, c, episodes[c["episode_id"]], "raw"))) for c in cases]
            reg = res["baselines"][f"{RL.NAMES[rule]}|{dp}"]["ba"]
            assert abs(X.ba(rows) - reg) < 1e-12, (dp, rule)
    (OUT / "rule_paired.json").write_text(json.dumps(out, indent=1, sort_keys=True, default=list) + "\n")
    (OUT / "rule_paired.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
