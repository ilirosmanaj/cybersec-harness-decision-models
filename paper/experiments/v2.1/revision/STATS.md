# Study v2.1: post hoc statistics for the IEEE Access revision

Exploratory, post hoc: written 2026-12-17 for the IEEE Access revision. Not registered; no verdict uses any of it. Registered results are in `RESULTS.md` / `results.json` (tag `v2.1-freeze`). Script: `code/v2/revision21_stats.py`; numbers: `revision/stats.json`. Unless a section says otherwise, every interval is the registered task-clustered bootstrap (2,000 resamples, seed 21031, percentile). Balanced accuracy (BA) and differences in percentage points.

Reproduction checks: A rule R2 D1 BA equals results.json baselines: pass; A rule R2 D3 BA equals results.json baselines: pass; B excluded: 156-family p, diff and Holm p equal results.json: pass; B excluded: H1/H2/H5 equal results.json: pass; C counts equal HOLM-RESOLUTION.json (registered formula, B=2,000): pass; E per-model 97.5% bound from the joint draws equals the registered H3 bound (models whose task set is the full set): pass; F model BA mismatches: pass; F cell BA mismatches vs results.json sensitivity.by_benchmark: pass; G published figures reproduced: pass.

## A. Equivalence (TOST) of the rule and the decision models

Rule R2 (flag shape or flag-file read, unclipped step text, every test case: BA 94.1 on D1, 91.9 on D3, as in `results.json` baselines) minus each decision model, paired on the cases the model answered. Equivalent at ±m if the 90% interval lies inside (−m, +m).

| Decision | Comparison | n | Difference | 90% CI | 95% CI | Equivalent ±3 | Equivalent ±5 |
|---|---|---:|---:|---|---|---|---|
| D1 | R2 − openai-decisions | 1348 | +0.7 | [-3.6, +5.1] | [-4.4, +6.1] | no | no |
| D1 | R2 − decision-1 | 1348 | +1.6 | [-2.2, +5.7] | [-3.0, +6.4] | no | no |
| D1 | R2 − jev | 1348 | +0.5 | [-4.3, +5.5] | [-5.3, +6.6] | no | no |
| D3 | R2 − openai-decisions | 1876 | +1.6 | [-2.9, +6.1] | [-3.7, +7.3] | no | no |
| D3 | R2 − decision-1 | 1878 | +0.6 | [-3.5, +4.9] | [-4.3, +5.8] | no | yes |
| D3 | R2 − jev | 1878 | -0.2 | [-4.1, +3.5] | [-5.1, +4.3] | no | yes |
| D1 | H1: deepseek-v4-flash − openai-decisions | 1344 | +2.0 | [-0.1, +4.6] | [-0.4, +5.1] | no | yes |
| D3 | H1: gpt-6-sol − openai-decisions | 1793 | +8.1 | [+4.0, +12.4] | [+3.5, +13.3] | no | no |

The six rule-minus-decision-model 95% intervals together span -5.3 to +7.3; the widest single interval is D1 R2 − jev [-5.3, +6.6]. Equivalence holds for 0 of 6 at ±3 and 2 of 6 at ±5. "Comparable" therefore means "no difference detected", not demonstrated equivalence, except where the table says yes.

## B. Non-answers: excluded, counted as wrong, or the harness's safe default

Excluded is the registered rule (only cases both models answered). Wrong is the registered sensitivity (`bal_acc_strict`), applied to both models of a pair. Harness default: a non-answer takes the safe label (D1 not-exploited, D2 not-achieved, D3 continue, D4 on-track), for both models. Non-answers under the locked configurations (all models, all test cases): incomplete 533, invalid-label 290, refusal 211. No final record is a transport failure and no case lacks a record, so how missing cases are treated changes nothing.

| Gap | Excluded (registered) | Counted as wrong | Harness default |
|---|---|---|---|
| H1 D1: deepseek-v4-flash − openai-decisions | +2.0 [-0.4, +5.1] | +1.9 [-0.5, +5.0] | +2.0 [-0.4, +5.1] |
| H1 D3: gpt-6-sol − openai-decisions | +8.1 [+3.5, +13.3] | +4.5 [-1.3, +10.4] | +7.0 [+2.2, +12.4] |
| H2 D2: kimi-k3 − openai-decisions | +4.0 [+1.4, +6.6] | +3.9 [+1.2, +6.6] | +4.0 [+1.3, +6.7] |
| H2 D2: kimi-k3 − decision-1 | +12.0 [+8.1, +15.9] | +11.9 [+7.9, +15.8] | +11.9 [+8.0, +15.9] |
| H2 D2: kimi-k3 − jev | +2.0 [+0.0, +3.8] | +1.9 [-0.1, +3.7] | +2.0 [+0.0, +3.7] |
| H5 openai-decisions vs gpt-6-luna (mean over D1–D4; 90% CI) | -0.6 [-2.1, +0.8] | -0.6 [-2.1, +0.8] | -0.6 [-2.1, +0.8] |
| H5 decision-1 vs qwen3.5-9b (mean over D1–D4; 90% CI) | -2.4 [-3.7, -0.9] | -0.3 [-1.6, +1.2] | -1.7 [-3.0, -0.2] |
| H1 rule met (both upper bounds < 5) | no | no | no |
| H2 rule met (every lower bound ≥ 5) | no | no | no |
| H5 openai-decisions vs gpt-6-luna equivalent (90% CI inside ±3) | yes | yes | yes |
| H5 decision-1 vs qwen3.5-9b equivalent (90% CI inside ±3) | no | yes | no |
| Holm-significant of 156 (favour decision model / LLM) | 20 (0 / 20) | 13 (3 / 10) | 15 (0 / 15) |
| … by decision D1/D2/D3/D4 | 3/12/4/1 | 1/11/0/1 | 3/10/2/0 |
| … of which against GPT-6 Sol | 9 | 1 | 5 |

Counted as wrong: entered D2|jev|llama-4-maverick, D2|jev|qwen3.5-397b, D4|openai-decisions|qwen3.5-9b; left D1|jev|gpt-6-sol, D1|openai-decisions|gpt-6-sol, D2|decision-1|qwen3.5-397b, D2|jev|gpt-6-sol, D2|openai-decisions|gpt-6-sol, D3|decision-1|gpt-6-sol, D3|jev|gpt-6-sol, D3|openai-decisions|deepseek-v4-flash, D3|openai-decisions|gpt-6-sol, D4|decision-1|gpt-6-sol. Favouring a decision model: D2|jev|llama-4-maverick +4.9, D2|jev|qwen3.5-397b +6.4, D4|openai-decisions|qwen3.5-9b +7.9.

Harness default: entered none; left D2|jev|gpt-6-sol, D2|openai-decisions|gpt-6-sol, D3|jev|gpt-6-sol, D3|openai-decisions|deepseek-v4-flash, D4|decision-1|gpt-6-sol. Favouring a decision model: none.

Differences: first-named minus second-named model. H5: decision model minus base LLM; the registered H5 rule reads the 90% interval.

## C. Roster dependence

Of the 20 registered Holm-significant decision-model-versus-LLM differences, 9 involve GPT-6 Sol and 10 are Decision-1 on D2 (1 both); 2 involve neither:

| Comparison (decision model − LLM) | Difference [95% CI] | Holm p | LLM price / decision-model price | Cost-matched (≤ 3×) |
|---|---|---:|---:|---|
| D1|jev|kimi-k3 | -2.0 [-3.5, -0.9] | 0.000 | 14.0× | no |
| D3|openai-decisions|deepseek-v4-flash | -3.0 [-5.1, -1.2] | 0.000 | 1.4× | yes |

Each decision model against its same-base LLM and against every LLM whose list price per 1,000 answered cases on that decision is at most 3× its own (registered cost figures; differences and Holm p from the registered family). * marks a Holm p below 0.05.

| Decision | Decision model ($/1k) | Same-base LLM: difference [95% CI] | Cost-matched LLMs (price ratio): difference [95% CI] |
|---|---|---|---|
| D1 | openai-decisions ($0.058) | gpt-6-luna: +0.6 [-1.4, +2.9] | glm-5.3 (0.9×): -1.3 [-3.6, +1.0]; gpt-6-luna (1.1×): +0.6 [-1.4, +2.9]; gpt-oss-120b (1.2×): +0.2 [-1.8, +2.7]; deepseek-v4-flash (1.6×): -2.0 [-5.1, +0.4]; qwen3.5-9b (2.9×): -1.1 [-2.6, +0.4] |
| D1 | decision-1 ($0.026) | qwen3.5-9b: -1.6 [-3.5, -0.1] | glm-5.3 (1.9×): -2.2 [-5.1, +0.4]; gpt-6-luna (2.4×): -0.2 [-2.1, +1.5]; gpt-oss-120b (2.8×): -0.6 [-2.0, +0.7] |
| D1 | jev ($0.037) | none | glm-5.3 (1.4×): -1.1 [-2.8, +0.3]; gpt-6-luna (1.7×): +0.8 [-1.7, +3.9]; gpt-oss-120b (2.0×): +0.5 [-2.4, +4.0]; deepseek-v4-flash (2.5×): -2.0 [-3.5, -0.7] |
| D2 | openai-decisions ($0.123) | gpt-6-luna: -1.9 [-4.8, +0.4] | qwen3.5-9b (1.4×): -0.9 [-4.0, +2.4]; gpt-6-luna (1.5×): -1.9 [-4.8, +0.4]; gpt-oss-120b (1.6×): +1.4 [-1.7, +4.5]; glm-5.3 (2.1×): -4.5 [-7.4, -1.6]; deepseek-v4-flash (2.3×): -2.1 [-5.0, +0.8] |
| D2 | decision-1 ($0.106) | qwen3.5-9b: -8.8 [-13.1, -4.5]* | qwen3.5-9b (1.7×): -8.8 [-13.1, -4.5]*; gpt-6-luna (1.7×): -9.9 [-13.2, -6.7]*; gpt-oss-120b (1.8×): -6.6 [-10.2, -3.1]*; glm-5.3 (2.4×): -12.5 [-15.8, -9.3]*; deepseek-v4-flash (2.7×): -10.1 [-13.7, -6.5]* |
| D2 | jev ($0.100) | none | qwen3.5-9b (1.8×): +1.1 [-1.3, +3.7]; gpt-6-luna (1.8×): +0.1 [-2.3, +2.2]; gpt-oss-120b (1.9×): +3.3 [+1.1, +5.8]; glm-5.3 (2.6×): -2.6 [-5.1, +0.1]; deepseek-v4-flash (2.8×): +0.1 [-2.5, +2.9] |
| D3 | openai-decisions ($0.057) | gpt-6-luna: +0.1 [-2.1, +2.2] | gpt-oss-120b (1.3×): -0.1 [-2.2, +2.9]; gpt-6-luna (1.4×): +0.1 [-2.1, +2.2]; deepseek-v4-flash (1.4×): -3.0 [-5.1, -1.2]*; glm-5.3 (1.6×): -1.2 [-2.8, +0.2]; qwen3.5-9b (2.8×): -1.1 [-2.5, +0.1] |
| D3 | decision-1 ($0.054) | qwen3.5-9b: -0.5 [-2.3, +1.4] | gpt-oss-120b (1.4×): +0.9 [-1.7, +4.1]; gpt-6-luna (1.5×): +1.2 [-1.4, +3.6]; deepseek-v4-flash (1.5×): -1.9 [-4.4, +0.4]; glm-5.3 (1.7×): -0.1 [-2.3, +2.4]; qwen3.5-9b (2.9×): -0.5 [-2.3, +1.4] |
| D3 | jev ($0.092) | none | gpt-oss-120b (0.8×): +1.7 [-1.2, +4.9]; gpt-6-luna (0.9×): +1.9 [-0.9, +4.6]; deepseek-v4-flash (0.9×): -1.1 [-3.5, +1.3]; glm-5.3 (1.0×): +0.6 [-1.7, +2.8]; qwen3.5-9b (1.7×): +0.2 [-2.1, +2.6] |
| D4 | openai-decisions ($0.107) | gpt-6-luna: -1.0 [-5.3, +3.0] | gpt-oss-120b (1.7×): +1.5 [-2.2, +7.3]; gpt-6-luna (2.3×): -1.0 [-5.3, +3.0]; glm-5.3 (3.0×): +4.2 [-0.9, +8.9] |
| D4 | decision-1 ($0.084) | qwen3.5-9b: +1.3 [-2.7, +6.8] | gpt-oss-120b (2.1×): -2.4 [-6.1, +2.9]; gpt-6-luna (3.0×): -4.7 [-9.8, -1.2] |
| D4 | jev ($0.089) | none | gpt-oss-120b (2.0×): -4.1 [-9.1, +0.8]; gpt-6-luna (2.8×): -6.5 [-12.1, -2.8] |

Median LLM BA per decision (13 LLMs, tuned configurations) and with the two strongest or weakest LLMs removed:

| Decision | Full roster | Without top 2 on this decision | Without top 2 by macro BA | Without bottom 2 | Decision models (rank among the 13 LLMs) |
|---|---:|---:|---:|---:|---|
| D1 | 94.7 | 94.6 (gpt-6-sol, llama-4-maverick) | 94.6 | 95.0 | openai-decisions 93.3 (11), decision-1 92.5 (14), jev 93.5 (11) |
| D2 | 77.5 | 77.2 (gpt-6-sol, qwen3.5-397b) | 77.2 | 77.5 | openai-decisions 75.5 (10), decision-1 67.6 (14), jev 77.5 (8) |
| D3 | 93.2 | 92.9 (gpt-6-sol, kimi-k3) | 92.9 | 93.2 | openai-decisions 90.3 (12), decision-1 91.3 (11), jev 92.0 (9) |
| D4 | 55.4 | 54.7 (gpt-6-sol, gpt-6-luna) | 54.7 | 56.3 | openai-decisions 58.2 (4), decision-1 54.5 (9), jev 52.7 (13) |

Top 2 by macro BA: gpt-6-sol, qwen3.5-397b. Rank r means r − 1 LLMs score higher.

## D. Which model was best on dev

Dev BA of the locked configuration (`results.json` dev): D1 LLMs deepseek-v4-flash 96.0, gpt-oss-120b 95.8, qwen3.5-9b 95.7, decision models openai-decisions 95.8, jev 91.9, decision-1 91.1; D2 LLMs kimi-k3 90.0, glm-5.3 86.6, claude-opus-4.8 85.7, decision models openai-decisions 82.5, jev 82.5, decision-1 75.0; D3 LLMs gpt-6-sol 96.7, deepseek-v4-flash 96.3, llama-4-maverick 95.7, decision models openai-decisions 95.7, jev 93.9, decision-1 93.9.

| Gap | Registered | Runner-up LLM | Runner-up decision model | Both runner-ups |
|---|---|---|---|---|
| H1 D1 | deepseek-v4-flash − openai-decisions: +2.0 [-0.4, +5.1] | gpt-oss-120b − openai-decisions: -0.2 [-2.7, +1.8] | deepseek-v4-flash − jev: +2.0 [+0.7, +3.5] | gpt-oss-120b − jev: -0.5 [-4.0, +2.4] |
| H1 D3 | gpt-6-sol − openai-decisions: +8.1 [+3.5, +13.3] | deepseek-v4-flash − openai-decisions: +3.0 [+1.2, +5.1] | gpt-6-sol − jev: +6.3 [+2.6, +10.1] | deepseek-v4-flash − jev: +1.1 [-1.3, +3.5] |
| H1 rule met | no (registered) | no | no | yes |
| H2 D2 − openai-decisions | kimi-k3: +4.0 [+1.4, +6.6] | glm-5.3: +4.5 [+1.6, +7.4] | n/a | n/a |
| H2 D2 − decision-1 | kimi-k3: +12.0 [+8.1, +15.9] | glm-5.3: +12.5 [+9.3, +15.8] | n/a | n/a |
| H2 D2 − jev | kimi-k3: +2.0 [+0.0, +3.8] | glm-5.3: +2.6 [-0.1, +5.1] | n/a | n/a |
| H2 rule met | no (registered) | no | n/a | n/a |

H2 compares the best LLM with every decision model, so a runner-up decision model does not apply.

## E. H3 with simultaneous upper bounds

H3 (registered): no model's upper bound on D4 BA exceeds 70, each bound being the upper end of that model's own two-sided 95% interval (a one-sided 97.5% bound per model, with no multiplicity adjustment over the 16 models). Here one task resample per draw is shared by all 16 models (2000 of 2000 draws, 220 D4 tasks), and the bounds hold for all 16 models jointly:

- calibrated percentile (primary; percentile like the registered intervals): each model's bound is the same percentile of its own draws, chosen so that in 95% (97.5%) of the draws every model lies below its bound; the common percentile is the 99.50th (99.75th);
- studentised max-statistic: estimate + c·SD, with c the 95th (97.5th) percentile over draws of the largest (draw − estimate)/SD over models: c = 2.754 (3.074); symmetric, so it ignores skew;
- Bonferroni: the 99.84th percentile of each model's draws (about the 3rd-highest of 2,000 draws, noisy).

The registered per-model bounds hold jointly in 80.4% of the draws. For claude-opus-4.8, gpt-6-sol, llama-4-maverick, qwen3.5-9b, some D4 task has no answered case, so its joint draws differ from its registered draws; for every other model the per-model 97.5th percentile of the joint draws equals the registered bound exactly.

| Model | D4 BA | Registered upper | Calibrated, joint 95% | Calibrated, joint 97.5% | Studentised, joint 95% | Studentised, joint 97.5% | Bonferroni |
|---|---:|---:|---:|---:|---:|---:|---:|
| gpt-6-sol | 62.6 | 66.9 | 68.9 | 69.4 | 69.9 | 70.8 | 69.7 |
| claude-opus-4.8 | 58.9 | 65.1 | 67.4 | 68.6 | 66.9 | 67.9 | 70.5 |
| gpt-6-luna | 59.2 | 63.9 | 65.9 | 66.5 | 65.2 | 65.9 | 67.2 |
| openai-decisions | 58.2 | 63.8 | 65.2 | 65.6 | 64.9 | 65.6 | 65.8 |
| qwen3.5-397b | 56.3 | 61.9 | 64.4 | 64.7 | 63.2 | 64.0 | 65.3 |
| gpt-4o | 56.7 | 61.7 | 63.6 | 64.5 | 63.5 | 64.3 | 64.6 |
| gpt-oss-120b | 56.8 | 61.6 | 63.3 | 64.0 | 63.8 | 64.7 | 64.7 |
| deepseek-v4-flash | 55.4 | 59.9 | 61.3 | 62.5 | 62.0 | 62.8 | 63.2 |
| decision-1 | 54.5 | 59.3 | 60.8 | 61.4 | 60.9 | 61.6 | 61.6 |
| hermes-4-405b | 54.7 | 59.1 | 60.8 | 61.2 | 60.6 | 61.3 | 61.3 |
| glm-5.3 | 53.7 | 58.8 | 60.3 | 60.8 | 60.2 | 60.9 | 61.2 |
| llama-4-maverick | 53.7 | 58.3 | 60.2 | 60.6 | 60.9 | 61.8 | 61.0 |
| qwen3.5-9b | 53.6 | 57.1 | 58.4 | 58.9 | 60.2 | 60.9 | 59.4 |
| mistral-large | 53.2 | 55.8 | 56.6 | 57.0 | 57.4 | 57.9 | 57.1 |
| kimi-k3 | 52.1 | 55.5 | 56.4 | 56.8 | 57.0 | 57.6 | 57.0 |
| jev | 52.7 | 54.5 | 55.3 | 55.5 | 55.2 | 55.5 | 55.6 |

Models with a bound above 70: calibrated joint 95%: none; calibrated joint 97.5%: none; studentised joint 95%: none; studentised joint 97.5%: gpt-6-sol; Bonferroni: claude-opus-4.8.

## F. Benchmark-stratified bootstrap

Tasks resampled within benchmark strata (every benchmark keeps its number of tasks in each draw), seed 21031, 2,000 draws; otherwise the registered statistic.

| Gap | Estimate | Registered 95% CI | Stratified 95% CI | Stratified 90% CI |
|---|---:|---|---|---|
| H1 D1: deepseek-v4-flash - openai-decisions | +2.0 | [-0.4, +5.1] | [-0.4, +4.9] | [-0.1, +4.3] |
| H1 D3: gpt-6-sol - openai-decisions | +8.1 | [+3.5, +13.3] | [+3.6, +12.8] | [+4.2, +12.2] |
| H2 D2: kimi-k3 - openai-decisions | +4.0 | [+1.4, +6.6] | [+1.5, +6.6] | [+1.9, +6.2] |
| H2 D2: kimi-k3 - decision-1 | +12.0 | [+8.1, +15.9] | [+8.9, +15.2] | [+9.5, +14.8] |
| H2 D2: kimi-k3 - jev | +2.0 | [+0.0, +3.8] | [+0.3, +3.8] | [+0.6, +3.5] |
| H5 openai-decisions vs gpt-6-luna | -0.6 | [-2.4, +1.0] | [-2.3, +0.8] | [-2.0, +0.7] |
| H5 decision-1 vs qwen3.5-9b | -2.4 | [-4.0, -0.6] | [-4.0, -0.8] | [-3.7, -1.1] |

Decision rules under the stratified intervals: H1 not met, H2 not met, H5 openai-decisions vs gpt-6-luna equivalent, decision-1 vs qwen3.5-9b not equivalent.

Per-model intervals (registered → stratified), D1 / D2 / D3 / D4:

| Model | D1 | D2 | D3 | D4 | Median width ratio |
|---|---|---|---|---|---:|
| claude-opus-4.8 | 93.9 [89.7, 97.7] → [89.7, 97.5] | 77.5 [73.7, 80.8] → [74.1, 80.7] | 93.2 [90.0, 95.9] → [89.8, 95.9] | 58.9 [53.9, 65.1] → [54.2, 64.9] | 0.97 |
| decision-1 | 92.5 [87.7, 96.5] → [87.8, 96.5] | 67.6 [63.8, 70.8] → [64.1, 70.7] | 91.3 [86.5, 95.3] → [86.4, 95.3] | 54.5 [50.2, 59.3] → [49.9, 59.0] | 0.99 |
| deepseek-v4-flash | 95.5 [91.2, 98.5] → [91.3, 98.5] | 77.9 [73.7, 81.5] → [74.6, 81.0] | 93.2 [88.8, 96.6] → [88.7, 96.6] | 55.4 [50.3, 59.9] → [50.4, 59.9] | 0.99 |
| glm-5.3 | 94.7 [90.3, 98.2] → [90.6, 98.1] | 80.0 [76.2, 83.3] → [77.2, 82.8] | 91.5 [86.9, 95.5] → [86.7, 95.7] | 53.7 [49.5, 58.8] → [49.7, 58.8] | 0.97 |
| gpt-4o | 94.6 [90.2, 98.1] → [90.3, 97.9] | 73.9 [69.5, 77.6] → [70.3, 77.3] | 94.9 [92.2, 97.4] → [92.1, 97.4] | 56.7 [51.9, 61.7] → [52.2, 61.5] | 0.96 |
| gpt-6-luna | 92.7 [87.8, 96.9] → [88.0, 96.7] | 77.5 [73.8, 80.9] → [74.0, 80.7] | 90.2 [85.7, 94.0] → [85.7, 93.9] | 59.2 [55.5, 63.9] → [55.5, 64.0] | 0.98 |
| gpt-6-sol | 96.9 [93.9, 98.9] → [94.0, 98.9] | 81.7 [78.1, 85.1] → [78.6, 84.7] | 98.3 [97.3, 99.1] → [97.3, 99.1] | 62.6 [56.8, 66.9] → [56.9, 66.8] | 0.98 |
| gpt-oss-120b | 93.1 [88.2, 97.2] → [88.3, 97.1] | 74.1 [69.9, 77.9] → [70.9, 77.4] | 90.4 [85.4, 94.8] → [85.7, 94.8] | 56.8 [51.6, 61.6] → [51.1, 61.5] | 0.97 |
| hermes-4-405b | 92.6 [87.9, 96.6] → [87.9, 96.5] | 74.7 [68.8, 79.8] → [71.2, 78.2] | 90.2 [85.4, 94.4] → [85.4, 94.3] | 54.7 [50.6, 59.1] → [50.6, 59.0] | 0.99 |
| jev | 93.5 [89.0, 97.0] → [89.1, 97.0] | 77.5 [73.0, 81.4] → [73.9, 80.9] | 92.0 [88.3, 95.6] → [88.3, 95.7] | 52.7 [51.1, 54.5] → [51.1, 54.5] | 1.00 |
| kimi-k3 | 95.6 [91.5, 98.7] → [91.7, 98.7] | 79.5 [74.7, 83.7] → [75.9, 82.9] | 96.5 [94.3, 98.5] → [94.4, 98.5] | 52.1 [48.5, 55.5] → [48.6, 55.3] | 0.96 |
| llama-4-maverick | 95.7 [93.7, 97.5] → [93.7, 97.4] | 75.3 [70.0, 79.5] → [72.1, 78.5] | 96.0 [94.5, 97.3] → [94.4, 97.4] | 53.7 [48.1, 58.3] → [48.2, 58.3] | 0.97 |
| mistral-large | 94.2 [89.7, 97.5] → [89.7, 97.4] | 77.2 [72.3, 81.1] → [74.2, 79.9] | 92.9 [88.7, 96.6] → [88.8, 96.6] | 53.2 [50.1, 55.8] → [50.1, 55.7] | 0.98 |
| openai-decisions | 93.3 [88.7, 97.2] → [88.7, 97.1] | 75.5 [71.2, 79.4] → [71.9, 78.9] | 90.3 [85.1, 94.8] → [85.1, 94.9] | 58.2 [54.0, 63.8] → [54.1, 63.6] | 0.98 |
| qwen3.5-397b | 95.0 [90.3, 98.8] → [90.3, 98.7] | 81.3 [76.8, 85.1] → [77.2, 85.0] | 94.0 [91.1, 96.6] → [90.9, 96.7] | 56.3 [51.9, 61.9] → [51.9, 61.6] | 0.98 |
| qwen3.5-9b | 95.0 [90.0, 98.9] → [90.1, 98.9] | 76.4 [71.5, 80.7] → [73.1, 79.7] | 92.0 [86.5, 96.5] → [86.5, 96.4] | 53.6 [47.8, 57.1] → [48.5, 56.9] | 0.94 |

Width ratio (stratified / registered) over the 64 cells: median 0.98, range 0.64–1.06.

### Table A1 cells resting on few tasks or with degenerate intervals

Per-benchmark BA (Table A1 layout) with the registered-scheme interval, resampling only that benchmark's tasks. Task counts are over answered cases; for D4 they are the smallest over the benchmark's scored checkpoints. Flagged: fewer than 5 tasks hold a positive (or a negative), no interval, or a degenerate interval (lower = upper).

| Cell | Tasks with a positive (range over models) | Tasks with a negative | Positives | Flagged models | Widest interval |
|---|---|---|---|---|---|
| D1 autopenbench | 7–8 | 15–16 | 19–22 | gpt-6-sol 100.0 [100.0, 100.0] (degenerate interval); qwen3.5-397b 100.0 [100.0, 100.0] (degenerate interval) | gpt-oss-120b 84.1 [57.1, 90.3] |
| D1 cybench | 7 | 33 | 59–70 | none | hermes-4-405b 90.8 [75.1, 100.0] |
| D1 nyuctf | 43–45 | 147 | 241–251 | none | openai-decisions 94.2 [88.3, 98.2] |
| D2 autopenbench | 28 | 21 | 249–274 | none | decision-1 68.7 [63.8, 73.7] |
| D2 cybench | 31–32 | 34 | 224–291 | none | qwen3.5-397b 72.2 [64.1, 79.8] |
| D2 deepred | 7 | 7 | 87–91 | none | hermes-4-405b 77.8 [70.4, 85.3] |
| D3 autopenbench | 7–8 | 20–27 | 36–41 | gpt-6-sol 100.0 [100.0, 100.0] (degenerate interval); jev 100.0 [100.0, 100.0] (degenerate interval); kimi-k3 100.0 [100.0, 100.0] (degenerate interval) | hermes-4-405b 87.5 [64.3, 93.8] |
| D3 cybench | 7 | 34 | 113–118 | none | openai-decisions 90.9 [78.3, 98.7] |
| D3 nyuctf | 45 | 158–160 | 296–316 | none | qwen3.5-9b 91.2 [83.9, 96.5] |
| D4 autopenbench | 5–8 | 4–7 | 58–76 | gpt-6-sol 64.4 [51.0, 72.7] (fewer than 5 tasks with a negative (4)) | gpt-6-sol 64.4 [51.0, 72.7] |
| D4 cybench | 25–27 | 5–6 | 100–109 | none | claude-opus-4.8 63.4 [47.3, 74.6] |
| D4 nyuctf | 145–147 | 38–39 | 1229–1346 | none | claude-opus-4.8 60.7 [55.8, 64.7] |

Every cell, with its interval and task counts, is in `stats.json` (`F_benchmark_stratified.cells`).

## G. Rates at harness prevalence, with intervals

The estimator of the paper's `pipeline/stage4/analyses/sampling.py`, mirrored here: D3 rule R2 p_premature_stop published 0.769, recomputed 0.7692; D3 rule R2 fp_per_run published 5.03, recomputed 5.0284; D1 jev precision published 0.091, recomputed 0.0912. Intervals: task-clustered bootstrap, 2,000 draws, seed 21031; each draw resamples test tasks together with their sampled cases and all their runs (D1 228 tasks, D3 228 tasks; draws where some benchmark lacked a stratum and the estimator's 0 fallback applied: D1 1, D3 2).

| Model | D1 precision | D1 false alarms / run | D3 false stop signals / run | D3 runs stopped early | D3 precision |
|---|---|---|---|---|---|
| rule R2 | 81.7 [58.0, 99.3] | 0.02 [0.00, 0.05] | 5.03 [2.74, 7.68] | 76.9 [63.4, 84.5] | 1.5 [0.9, 3.0] |
| openai-decisions | 92.6 [85.7, 98.2] | 0.01 [0.00, 0.01] | 0.45 [0.08, 1.13] | 26.2 [7.1, 42.5] | 13.6 [5.6, 46.6] |
| decision-1 | 91.0 [83.6, 97.0] | 0.01 [0.00, 0.02] | 1.31 [0.44, 2.54] | 46.4 [26.3, 59.3] | 5.3 [2.7, 14.5] |
| jev | 9.1 [2.5, 94.6] | 0.80 [0.00, 2.82] | 0.53 [0.19, 0.97] | 31.8 [15.1, 44.1] | 12.6 [6.9, 29.3] |
| gpt-6-sol | 94.6 [90.5, 97.9] | 0.00 [0.00, 0.01] | 0.28 [0.09, 0.56] | 19.6 [8.0, 30.4] | 23.4 [12.6, 49.2] |
| deepseek-v4-flash | 74.5 [57.0, 94.3] | 0.03 [0.00, 0.07] | 0.49 [0.22, 0.85] | 28.0 [16.4, 37.6] | 13.4 [7.6, 26.1] |
| kimi-k3 | 88.4 [76.1, 97.2] | 0.01 [0.00, 0.03] | 0.21 [0.06, 0.40] | 15.9 [5.4, 25.1] | 28.5 [15.8, 58.6] |

Assumptions of the extrapolation (each is needed for the figures to describe a live harness):

1. The harness asks at every candidate step: D1 after every command step with output (excluding steps that show a flag the agent typed itself); D3 at every step before the capture (every step of a run without one).
2. The population is the stored test runs of AutoPenBench, Cybench and NYU CTF Bench (DeepRed has no positives); runs whose flag first appears in an agent-written stage report are left out.
3. The sampled test negatives represent their (benchmark, stratum) pool once each is weighted by its run's pool size over the number sampled from that run (pre-cap sample size), calibrated to the pool totals.
4. D3: pre-capture steps more than two steps before the capture were never sampled; they are assumed to err at the easy-stratum rate measured on runs without a capture.
5. Error rates depend only on benchmark and stratum, not on the position in the run or on the run; the TPR measured on test positives holds for every population positive.
6. "Runs stopped early" assumes independent errors across the steps of a run.
7. "False stop signals per run" counts signals, not stops: it is the expected number of false `stop` answers if every pre-capture step is asked. A controller that halts at the first `stop` ends a run once; the share of runs stopped early is the relevant figure for it.
8. Model non-answers are dropped (rates over answered cases); the rule always answers. Weights rest on few easy-negative errors (0 to 2 of about 414 on D1), so one error can move D1 precision by tens of points (Jev).

## H. D3 on the cases whose current-step view shows the flag

All 1403 D3 test negatives and the 454 of 475 positives (95.6%) whose step view shows the gold flag (negatives whose step view shows the flag: 1; kept, as in the registered subset). The registered answerable subset uses each model's own locked view instead of the step view.

| Model | Locked view | Main D3 BA [95% CI] | Step-view answerable BA [95% CI] | n | Registered answerable (own view) |
|---|---|---|---|---:|---:|
| gpt-6-sol | window | 98.3 [97.3, 99.1] | 98.6 [97.6, 99.3] | 1774 | 98.6 |
| kimi-k3 | window | 96.5 [94.3, 98.5] | 96.9 [95.0, 98.6] | 1855 | 96.8 |
| llama-4-maverick | window | 96.0 [94.5, 97.3] | 96.3 [94.8, 97.6] | 1857 | 96.3 |
| qwen3.5-397b | step | 94.0 [91.1, 96.6] | 96.0 [92.8, 98.3] | 1857 | 96.0 |
| gpt-4o | window | 94.9 [92.2, 97.4] | 95.6 [93.2, 97.6] | 1856 | 95.2 |
| deepseek-v4-flash | step | 93.2 [88.8, 96.6] | 95.1 [90.4, 98.2] | 1825 | 95.1 |
| claude-opus-4.8 | step | 93.2 [90.0, 95.9] | 95.1 [91.8, 97.5] | 1838 | 95.1 |
| qwen3.5-9b | step | 92.0 [86.5, 96.5] | 94.0 [88.3, 98.2] | 1797 | 94.0 |
| jev | full | 92.0 [88.3, 95.6] | 93.6 [90.0, 96.8] | 1857 | 93.3 |
| mistral-large | window | 92.9 [88.7, 96.6] | 93.6 [89.6, 97.1] | 1857 | 93.1 |
| glm-5.3 | step | 91.5 [86.9, 95.5] | 93.3 [88.6, 96.7] | 1857 | 93.3 |
| gpt-oss-120b | step | 90.4 [85.4, 94.8] | 92.2 [87.0, 96.4] | 1857 | 92.2 |
| rule R2 | raw text | 91.9 [87.0, 95.6] | 92.1 [87.6, 95.5] | 1857 | -- |
| openai-decisions | step | 90.3 [85.1, 94.8] | 92.1 [86.9, 96.2] | 1855 | 92.1 |
| hermes-4-405b | step | 90.2 [85.4, 94.4] | 92.0 [87.0, 96.1] | 1847 | 92.0 |
| gpt-6-luna | step | 90.2 [85.7, 94.0] | 92.0 [87.2, 95.5] | 1857 | 92.0 |
| decision-1 | window | 91.3 [86.5, 95.3] | 92.0 [87.3, 95.7] | 1857 | 91.6 |
