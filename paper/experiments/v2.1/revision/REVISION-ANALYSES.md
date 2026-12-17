# Study v2.1: analyses added for the IEEE Access revision

Written 2026-12-17, after the results and after a simulated pre-submission review of the paper.
Everything here is **post hoc and exploratory**: not registered, and no verdict, registered count
or stored record depends on it. The registered results are `../RESULTS.md` and `../results.json`
(tag `v2.1-freeze`). Every change is logged in `../POST-FREEZE-CHANGES.md`.

No model was called. Each script reads the stored records and the registered outputs, reuses the
registered statistics of `code/v2/results21.py` by import (task-clustered bootstrap, 2,000
resamples, seed 21031), and asserts that, with nothing changed, it reproduces the registered values
exactly. Each was run twice with byte-identical output.

| Script (run from `code/`) | Outputs (this folder) | What it adds | Runtime |
|---|---|---|---|
| `python3.13 -m v2.revision21_stats --workers 8` | `STATS.md`, `stats.json` | equivalence tests; non-answer treatments; roster and cost-matched comparisons; runner-up dev picks; simultaneous H3 bounds; benchmark-stratified bootstrap; prevalence-scenario intervals; D3 answerable subset | 4-7 min |
| `python3.13 -m v2.revision21_dm` | `DM.md`, `dm.json`, `reliability_bins.csv`, `cascade_curves.csv` | calibration and discrimination of the decision models' probabilities; operating points; cascade recounts, saturation cap, fixed budget, expected latency; test-retest; non-answer breakdown and lenient re-parse | ~3.5 min |
| `python3.13 -m v2.revision21_cohort` | `COHORT.md`, `cohort.json`, `cost_by_decision.csv` | own-cohort description; self-judging; Cybench run modes and D2 answer-key visibility; D4 structural predictors; per-decision cost and Pareto sets; case counts | 1.5-2 min |
| `python3.13 -m v2.revision21_v2rules` | `V2-UNDER-V21-RULES.md`, `.json` | v2 data scored under the v2.1 decision rules, and v2.1 data under v2's rules | 5-10 min |

Headline findings (details and key paths in each .md file):

- No registered verdict changes under any of the added analyses. The Holm count of 20 holds under
  the lenient re-parse; it is 13 (3 favoring a decision model) with non-answers counted as wrong and
  15 (0) with the harness's safe default.
- Counting non-answers as wrong would make the Decision-1 / Qwen 3.5 9B pair equivalent
  (-0.3, 90% [-1.6, +1.2]), which would meet H5's rule; the cause is Qwen 3.5 9B's 182 truncated
  outputs.
- H3 holds under simultaneous percentile-based bounds (highest 68.9 at joint 95%) but not under a
  studentized joint 97.5% bound (GPT-6 Sol 70.8) or Bonferroni (Claude Opus 4.8 70.5).
- Rule R2 cannot be distinguished from the decision models on D1/D3 but is equivalent within +/-3 to
  none of them (within +/-5 to two, on D3).
- Decision-model probabilities: AUROC 0.945-0.976 and ECE 0.017-0.047 on D1/D3; overconfident on D2;
  worse than the base rate in Brier score on D4. The API label equals the argmax in every test case.
- Own cohort: removing self-judged cases changes no verdict but changes the two Holm-significant
  comparisons to two that favor an LLM; no consistent self-preference.
