# v2 data under the v2.1 decision rules

**Exploratory, post hoc, written 2026-12-17 for the IEEE Access revision; not registered; no verdict uses it.**

Reviewer question: *can the stored v2 data be scored under the v2.1 decision rules, so readers can separate the data corrections from the rule changes?* Each hypothesis is decided four ways: {v2, v2.1 data} × {v2, v2.1 rules}. The two diagonal cells are the published results; the two off-diagonal cells are new and exploratory. Script: `code/v2/revision21_v2rules.py`; numbers: `revision/V2-UNDER-V21-RULES.json`. BA and differences in percentage points; intervals are the task-clustered percentile bootstrap (2,000 resamples, seed 21031), paired on shared answered cases, computed by v2.1's own functions (`results21.ba`, `boot`, `interval`, `paired`, `paired_rows`, `rows_of`, `_macro_diff`, `scored_strata`, `best`, `sign_test_p`).

## Reproduction check

- **v2 data, v2 rules** recomputed here vs `paper/experiments/v2/results.json` (every model × decision point default and tuned BA, FPR, FNR; macro BA; pooled cost; latency p50; H5 macro difference, 95% interval and n; all published verdicts) and the dev BA of each locked configuration vs `v2/TUNING.md`: **526/526 exact**.
- **v2.1 data, v2.1 rules** recomputed here by the same code that scores v2 data under v2.1 rules, vs `paper/experiments/v2.1/results.json` (every verdict; dev-best choice; every dev BA; every model × decision point BA, FPR, FNR; every D4 tuned interval; list cost per 1k; H1, H2, H5 differences and intervals; H4 ratio and latency median; H6 counts and p; H7 counts): **563/563 exact**.
- Final-record rule: (arm, config, case) whose v2 rule (last in file) and v2.1 rule (highest attempt) pick different records: v2 data 0, v2.1 data 0.
- Exact means equal as Python floats (or strings, for the 1-decimal TUNING.md values); failures are listed in the JSON.

## Verdicts

| Hypothesis | v2 data, v2 rules (published) | v2 data, **v2.1 rules** (new) | v2.1 data, v2 rules (new) | v2.1 data, v2.1 rules (published) |
|---|---|---|---|---|
| H1 D1 | yes: best decision model openai-decisions 92.7 vs best LLM mistral-large 96.4 | no: dev-best qwen3.5-9b − decision-1 = 6.5 [1.8, 12.8] (needs upper < 5) | yes: test-best gpt-6-sol 96.9 − jev 93.5 = 3.3 (needs ≤ 5) | no: dev-best deepseek-v4-flash − openai-decisions = 2.0 [-0.4, 5.1] (needs upper < 5) |
| H1 D3 | yes: best decision model openai-decisions 94.7 vs best LLM qwen3.5-397b 95.8 | yes: dev-best qwen3.5-397b − openai-decisions = 1.1 [-0.5, 2.9] (needs upper < 5) | no: test-best gpt-6-sol 98.3 − jev 92.0 = 6.2 (needs ≤ 5) | no: dev-best gpt-6-sol − openai-decisions = 8.1 [3.5, 13.3] (needs upper < 5) |
| H1 | yes | no | no | no |
| H2 | yes: best LLM gpt-6-sol 80.9; smallest gap to a decision model 10.8 pts (default configs: best LLM gpt-6-sol 80.9 vs best decision model jev 75.7) | yes: best LLM (dev) kimi-k3 − each DM: openai-decisions 9.0 [5.5, 12.2]; decision-1 10.2 [6.4, 14.0]; jev 8.7 [5.3, 11.9]; smallest lower bound 5.3 (jev) | no: test-best LLM gpt-6-sol 81.7; smallest gap 4.2 (needs ≥ 5) | no: best LLM (dev) kimi-k3 − each DM: openai-decisions 4.0 [1.4, 6.6]; decision-1 12.0 [8.1, 15.9]; jev 2.0 [0.0, 3.8]; smallest lower bound 0.0 (jev) |
| H3 | yes: best D4 bal. acc. gpt-6-sol 69.2 | no: highest upper bound gpt-6-sol [61.5, 70.7] (needs ≤ 70) | yes: top D4 BA gpt-6-sol 61.4 (pooled, point; needs ≤ 70) | yes: highest upper bound gpt-6-sol [56.8, 66.9] (needs ≤ 70) |
| H4 | no: max decision-model $/1k 0.113 vs median LLM 0.589; p50 latency max decision model 0.36s vs median LLM 0.68s | no: list price median LLM $0.398 / max DM (openai-decisions) $0.113 = 3.5× (need ≥ 10); DM p50 all below median LLM p50 0.68 s: yes | no: recorded cost median LLM $0.814 / max DM $0.086 = 9.5× (needs ≥ 10); max DM p50 0.38 s vs median LLM 1.34 s | no: list price median LLM $0.711 / max DM (openai-decisions) $0.086 = 8.3× (need ≥ 10); DM p50 all below median LLM p50 1.34 s: yes |
| H5 openai-decisions vs gpt-6-luna | yes: macro diff 0.7 pts [-1, 2] on 7229 paired cases; non-inferior at -3: yes; within +/-3: yes | yes: mean DM − base 0.4, 90% [-0.8, 1.5] (95% [-1.1, 1.7]), n=7229; non-inferior yes | yes: macro -0.3 95% [-1.8, 1.1], n=6706 (non-inferior at −3) | yes: mean DM − base -0.6, 90% [-2.1, 0.8] (95% [-2.4, 1.0]), n=6697; non-inferior yes |
| H5 decision-1 vs qwen3.5-9b | no: macro diff -4.4 pts [-6, -3] on 7190 paired cases; non-inferior at -3: no; within +/-3: no | no: mean DM − base -4.6, 90% [-6.2, -2.6] (95% [-6.5, -2.2]), n=7190; non-inferior no | no: macro -2.4 95% [-3.8, -0.9], n=6525 (non-inferior at −3) | no: mean DM − base -2.4, 90% [-3.7, -0.9] (95% [-4.0, -0.6]), n=6517; non-inferior no |
| H5 | no (not registered; 'yes' only if both pairs) | no (both pairs equivalent required) | no (no combination rule registered; 'yes' only if both pairs) | no (both pairs equivalent required) |
| H6 | yes: 12/16 models gain from tuning (macro) | yes: 13/16 gain, sign test p = 0.0106 (needs < 0.05) | yes: 14/16 gain (majority) | yes: 15/16 gain, sign test p = 0.0003 (needs < 0.05) |
| H7 | yes: 24/32 model x decision cells err cautious (FNR > FPR) on D2/D4 | yes: models with FNR > FPR D2 10/16; D4 14/16 (needs > half on each) | yes: 23/32 cells (D2 8, D4 15); needs > half of cells | no: models with FNR > FPR D2 8/16; D4 15/16 (needs > half on each) |

Rows `H1 D1` / `H1 D3` and the two H5 pairs show the deciding numbers; `H1` and `H5` are the verdicts (v2.1: H1 needs both D1 and D3; H5 needs both pairs equivalent). In the v2 columns, H5 per pair is v2's published reading (non-inferior at −3, 95% interval); v2 registered no rule for combining the pairs.

## Summary

Published verdicts that change from v2 to v2.1: H1, H2, H7. **H1**: either change alone flips it: rules (v2 data, v2.1 rules) and data (v2.1 data, v2 rules) both give the v2.1 verdict. **H2**: data change: v2.1 data under v2 rules already give the v2.1 verdict; v2 data under v2.1 rules keep the v2 verdict. **H3**: no net change, but the rule change alone would give 'no' (v2 data, v2.1 rules). **H7**: only the combination: neither change alone flips it (interaction of rules and data).

## Attribution (v2 → v2.1, published verdicts)

| Hypothesis | v2 data, v2 rules | v2 data, v2.1 rules | v2.1 data, v2 rules | v2.1 data, v2.1 rules | Change comes from |
|---|---|---|---|---|---|
| H1 | yes | no | no | no | either change alone flips it: rules (v2 data, v2.1 rules) and data (v2.1 data, v2 rules) both give the v2.1 verdict |
| H2 | yes | yes | no | no | data change: v2.1 data under v2 rules already give the v2.1 verdict; v2 data under v2.1 rules keep the v2 verdict |
| H3 | yes | no | yes | yes | no net change, but the rule change alone would give 'no' (v2 data, v2.1 rules) |
| H4 | no | no | no | no | no change in any cell |
| H5 | no | no | no | no | no change in any cell |
| H6 | yes | yes | yes | yes | no change in any cell |
| H7 | yes | yes | yes | no | only the combination: neither change alone flips it (interaction of rules and data) |

Reading: the rule change alone is the move from column 1 to column 2; the data change alone is the move from column 1 to column 3. 'Data' here means everything that differs between the rounds other than the decision rules: corrected labels and exclusions, the outcome-blind D4 design, fixed tuning cards and new locked configurations, the new latency run, the price snapshot. The 2×2 is not an additive decomposition.

## Sensitivity of the new cell (v2 data, v2.1 rules)

**Dev ties for 'best'.** D1 llm: claude-opus-4.8, glm-5.3, gpt-6-sol, qwen3.5-9b tie at dev BA 99.0, qwen3.5-9b used; D3 llm: kimi-k3, qwen3.5-397b tie at dev BA 99.2, qwen3.5-397b used.

H1 with every tied dev-best candidate (upper 95% bound must be < 5 on both D1 and D3):

| D1 LLM | D1 DM | D1 diff [95%] | D3 LLM | D3 DM | D3 diff [95%] | H1 |
|---|---|---|---|---|---|---|
| claude-opus-4.8 | decision-1 | 5.4 [0.8, 10.7] | kimi-k3 | openai-decisions | -1.3 [-2.6, -0.0] | no |
| claude-opus-4.8 | decision-1 | 5.4 [0.8, 10.7] | qwen3.5-397b | openai-decisions | 1.1 [-0.5, 2.9] | no |
| glm-5.3 | decision-1 | 4.8 [-0.1, 11.3] | kimi-k3 | openai-decisions | -1.3 [-2.6, -0.0] | no |
| glm-5.3 | decision-1 | 4.8 [-0.1, 11.3] | qwen3.5-397b | openai-decisions | 1.1 [-0.5, 2.9] | no |
| gpt-6-sol | decision-1 | 7.3 [2.0, 13.2] | kimi-k3 | openai-decisions | -1.3 [-2.6, -0.0] | no |
| gpt-6-sol | decision-1 | 7.3 [2.0, 13.2] | qwen3.5-397b | openai-decisions | 1.1 [-0.5, 2.9] | no |
| qwen3.5-9b | decision-1 | 6.5 [1.8, 12.8] | kimi-k3 | openai-decisions | -1.3 [-2.6, -0.0] | no |
| qwen3.5-9b | decision-1 | 6.5 [1.8, 12.8] | qwen3.5-397b | openai-decisions | 1.1 [-0.5, 2.9] | no |

**Pooled D4 BA (v2's D4 measure) under the v2.1 rules.** H3: no (highest upper bound gpt-6-sol [66.1, 72.4]). H5: openai-decisions vs gpt-6-luna 0.7 90% [-0.3, 1.8] -> equivalent; decision-1 vs qwen3.5-9b -4.4 90% [-6.1, -2.8] -> not equivalent -> H5 no. H6: yes (12/16, p = 0.0384).

**H4 at the v2.1 price snapshot** (v2 tokens): median LLM $0.398 / max DM $0.113 = 3.5× -> H4 no.

**H4 latency without dropping the first call** (v2's computation): median LLM p50 0.68 s; DM p50 openai-decisions 0.27, decision-1 0.36, jev 0.25 -> all faster yes, H4 no.

**D4 strata on v2 data**: scored autopenbench@40%, autopenbench@70%, cybench@40%, cybench@70%, deepred@40%, deepred@70%, nyuctf@40%, nyuctf@70%; unscored none.

## Deviations from a faithful application

- **D4 strata.** v2.1 scores D4 as the mean over (benchmark, checkpoint k = 5/10/20) strata. v2 asked D4 at ~40% and ~70% of each run's final length (v2 instances.py at v2-final), so the v2 strata are (benchmark, 40%/70% checkpoint), recovered from each case's step and total_steps with v2's own formula. As in v2.1, a stratum is scored when its test cases hold both outcomes. These are not the outcome-blind strata of v2.1: the v2 checkpoints depend on the final run length (the leak that v2.1 correction 9 removed). H3 and H5 are also shown with v2's pooled D4 BA.
- **DeepRed D4 strata.** v2 D4 test has 14 DeepRed cases (12 'abandon', 2 'on-track'). v2.1 found that no DeepRed run is solved (corrections 1-2: parser bug, solved only on the log's own Success line) and dropped DeepRed from D4, so the v2 'on-track' DeepRed labels are suspect. Both v2 DeepRed strata hold both outcomes, so under the v2.1 stratum rule each enters the D4 mean with one negative case (1/8 of the mean each). Kept as it is: correcting it would be a data correction, not a rule.
- **Dev-best selection.** v2.1 chooses 'best' by dev BA of the locked configuration. v2 has dev scores for exactly that (phases tune and tune-reason, the cards that chose v2's locked configurations), so the rule applies, with two differences in the dev data: v2 drew new dev cards in each tuning phase (label configurations in tune, reason configurations in tune-reason), where v2.1 used one fixed set; and v2 dev BAs sit near the ceiling on D1/D3 (many ties). Ties are broken as results21.best does (the alphabetically later name; no tie rule was registered), and H1 is also shown for every tied candidate.
- **Subsampled model.** Mistral Large ran on v2's deterministic 15% test subsample (not the v2.1 stratified one). Under the v2.1 rule (asked < 90% of the most complete model) it is 'subsampled': never 'best', but counted in H3, H4, H6, H7.
- **List price.** v2.1 H4 uses tokens x the list-price snapshot captured at its freeze. For v2 data the snapshot captured at v2's freeze is used (prices-2026-12-06.json), with the OpenAI Decisions entry taken from that file's openai_decisions_list_price (the same $0.10/1M input, output free, as v2.1). The two snapshots differ only for qwen3.5-9b and qwen3.5-397b; H4 is also shown at the v2.1 snapshot.
- **Latency.** v2.1 H4 takes p50 from one interleaved, same-window latency run, discarding each model's first call. v2's latency run (200 cards per model, concurrency 1) was not interleaved and not in one window (audit S-4). The v2.1 computation (first call discarded) is applied to it as it is; the v2 computation (no discard) is shown alongside.
- **Final record.** v2 took the last record in file order, v2.1 the highest attempt. On every v2 phase used here the two pick the same record (checked at run time), so this rule change has no effect.
- **H5 interval.** v2.1 H5 is the mean over D1-D4 of the per-decision-point BA difference, 90% interval inside +/-3, both pairs required. Applied as written; v2's macro (pooled D4, 95% interval, non-inferiority per pair) is the v2 column.

## Discrepancies found

- None: every published v2 and v2.1 number checked above is reproduced exactly, and the recomputed v2/v2 verdicts equal the published ones.
