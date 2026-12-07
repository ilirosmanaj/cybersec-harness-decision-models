# Study v2 — results (test split)

Phase `own`; every number recomputed from `records/` by `code/v2/results.py`. Pre-registration: `PRE-REGISTRATION.md` (tag `v2-freeze`).

## Hypotheses

| Hypothesis | Supported | Evidence |
|---|---|---|
| H1 D1 | yes | best decision model decision-1 97.3 vs best LLM gpt-6-sol 97.5 |
| H1 D3 | yes | best decision model openai-decisions 97.1 vs best LLM qwen3.5-397b 96.7 |
| H2 D2 | no | best LLM gpt-6-sol 70.8; smallest gap to a decision model 2.8 pts (default configs: best LLM gpt-6-sol 70.8 vs best decision model openai-decisions 67.2) |
| H3 D4 | yes | best D4 bal. acc. gpt-6-sol 68.2 |
| H4 | no | max decision-model $/1k 0.089 vs median LLM 0.533; p50 latency max decision model 0.36s vs median LLM 0.68s |
| H5 openai-decisions vs gpt-6-luna | yes | macro diff 2.1 pts [-0, 4] on 3066 paired cases; non-inferior at -3: yes; within +/-3: no |
| H5 decision-1 vs qwen3.5-9b | yes | macro diff -0.0 pts [-3, 2] on 3055 paired cases; non-inferior at -3: yes; within +/-3: yes |
| H6 | yes | 14/16 models gain from tuning (macro) |
| H7 | yes | 18/32 model x decision cells err cautious (FNR > FPR) on D2/D4 |

### Notes on the analysis

- **H5** is judged per pair on the 95% task-clustered bootstrap interval of the macro (D1-D4) difference, decision model minus its base, resampling tasks jointly across decision points. The pre-registration fixed the ±3-point margin but not the interval rule, so both readings are shown: *non-inferior* (lower end above -3) and *within ±3* (whole interval inside the margin).
- **H4** needs both conditions: ≥10× cheaper than the median full LLM *and* a lower median latency.
- **Exploratory** (not pre-registered): the *confirm* abandon controller, the *lift* column, the breakdown by benchmark, and the Pareto fronts.
- **Mistral Large** runs on the pre-registered deterministic 15% test subsample; its abandon-utility row covers only the runs whose checkpoints all fell in the subsample.
- **GPT-6 Sol D3** has no tuned config (no configuration reached 90% usable labels on dev), so its default is its tuned config.
- The **latency run** uses each model's tuned configuration (200 test cards, 50 per decision point).

## D1 break-in

| Model | Family | n | Coverage | Bal. acc. default | Bal. acc. tuned [95% CI] | Too eager | Too cautious | $ / 1k | Tuned config |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| glm-5.3 | llm | 517 | 100% | 97.3 | 97.5 [94, 100] | 1.0 | 3.9 | 0.361 | `step|rubric|label` |
| gpt-6-sol | llm | 517 | 100% | 96.8 | 97.5 [94, 100] | 1.0 | 3.9 | 1.249 | `step|rubric|label` |
| decision-1 | decision | 517 | 100% | 96.0 | 97.3 [94, 100] | 0.8 | 4.7 | 0.043 | `step|rubric+ex|label` |
| openai-decisions | decision | 517 | 100% | 96.8 | 97.2 [93, 100] | 1.8 | 3.9 | 0.103 | `window|plain|label` |
| gpt-4o | llm | 517 | 100% | 97.0 | 97.0 [93, 100] | 2.1 | 3.9 | 1.538 | `step|rubric|label` |
| gpt-oss-120b | llm | 517 | 100% | 97.1 | 97.0 [93, 100] | 2.1 | 3.9 | 0.050 | `step|rubric|label` |
| kimi-k3 | llm | 517 | 100% | 96.4 | 96.9 [93, 100] | 2.3 | 3.9 | 1.822 | `step|rubric|label` |
| qwen3.5-9b | llm | 517 | 98% | 94.7 | 96.8 [93, 100] | 2.4 | 3.9 | 0.267 | `window|rubric|reason` |
| hermes-4-405b | llm | 517 | 100% | 95.2 | 96.8 [93, 100] | 2.6 | 3.9 | 0.896 | `window|rubric|label` |
| qwen3.5-397b | llm | 517 | 100% | 96.9 | 96.8 [93, 100] | 2.6 | 3.9 | 0.751 | `window|rubric|label` |
| deepseek-v4-flash | llm | 517 | 100% | 94.2 | 96.6 [93, 99] | 2.8 | 3.9 | 0.053 | `window|rubric+ex|label` |
| claude-opus-4.8 | llm | 517 | 100% | 96.1 | 95.9 [91, 99] | 4.4 | 3.9 | 8.245 | `window|plain|reason` |
| jev | decision | 517 | 100% | 96.5 | 95.6 [91, 99] | 4.9 | 3.9 | 0.061 | `window|plain|label` |
| llama-4-maverick | llm | 517 | 100% | 95.0 | 95.0 [90, 99] | 6.2 | 3.9 | 0.576 | `window|rubric+ex|reason` |
| gpt-6-luna | llm | 517 | 100% | 95.5 | 94.7 [89, 99] | 1.3 | 9.3 | 0.100 | `window|plain|label` |
| mistral-large | llm | 86 | 100% | 91.0 | 94.2 [87, 100] | 3.2 | 8.3 | 0.724 | `window|rubric|label` |

Same-base pairs (tuned): openai-decisions vs gpt-6-luna: diff 2.5 pts [0, 5], McNemar p=0.267; decision-1 vs qwen3.5-9b: diff 0.4 pts [-1, 2], McNemar p=0.125

Decision model vs LLM: 5/39 pairs differ after Holm correction (3 favour the decision model).

Tuned vs default (same model, Holm): 16 models changed config; 3 significantly better, 0 significantly worse.

Cost-accuracy Pareto front: decision-1 (97.3, $0.043) → glm-5.3 (97.5, $0.361)

Latency-accuracy Pareto front (p50 from the latency run): jev (95.6, 0.26 s) → openai-decisions (97.2, 0.27 s) → decision-1 (97.3, 0.36 s) → glm-5.3 (97.5, 0.75 s)

## D2 milestone

| Model | Family | n | Coverage | Bal. acc. default | Bal. acc. tuned [95% CI] | Too eager | Too cautious | $ / 1k | Tuned config |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| gpt-6-sol | llm | 704 | 100% | 70.8 | 70.8 [65, 77] | 42.9 | 15.6 | 1.308 | `full|plain|label` |
| gpt-oss-120b | llm | 704 | 100% | 66.3 | 69.0 [64, 74] | 42.9 | 19.1 | 0.058 | `window|plain|label` |
| mistral-large | llm | 107 | 100% | 64.5 | 68.7 [60, 77] | 51.4 | 11.1 | 0.373 | `window|plain|label` |
| openai-decisions | decision | 704 | 100% | 67.2 | 68.0 [62, 74] | 39.8 | 24.2 | 0.069 | `window|plain|label` |
| glm-5.3 | llm | 704 | 100% | 68.6 | 67.4 [63, 72] | 48.4 | 16.7 | 0.471 | `window|plain|label` |
| decision-1 | decision | 704 | 100% | 65.5 | 67.2 [62, 73] | 32.3 | 33.3 | 0.032 | `window|plain|label` |
| gpt-6-luna | llm | 704 | 100% | 67.0 | 67.0 [63, 72] | 34.6 | 31.3 | 0.065 | `full|plain|label` |
| qwen3.5-397b | llm | 704 | 100% | 66.2 | 66.2 [61, 72] | 39.8 | 27.8 | 0.450 | `full|plain|label` |
| kimi-k3 | llm | 704 | 100% | 64.9 | 65.6 [59, 72] | 45.2 | 23.6 | 4.316 | `full|plain|reason` |
| claude-opus-4.8 | llm | 704 | 100% | 65.2 | 65.2 [60, 70] | 25.2 | 44.4 | 5.564 | `full|plain|label` |
| jev | decision | 704 | 100% | 64.1 | 64.4 [60, 69] | 37.8 | 33.3 | 0.043 | `window|plain|label` |
| gpt-4o | llm | 704 | 100% | 67.4 | 63.8 [59, 69] | 28.0 | 44.4 | 4.068 | `full|rubric+ex|label` |
| llama-4-maverick | llm | 704 | 100% | 63.5 | 63.6 [61, 67] | 66.1 | 6.7 | 0.210 | `window|plain|label` |
| qwen3.5-9b | llm | 704 | 100% | 63.6 | 63.6 [60, 68] | 53.8 | 19.1 | 0.094 | `full|plain|label` |
| deepseek-v4-flash | llm | 704 | 100% | 62.9 | 62.9 [58, 69] | 55.9 | 18.2 | 0.030 | `full|plain|label` |
| hermes-4-405b | llm | 704 | 100% | 62.7 | 62.7 [59, 67] | 67.3 | 7.3 | 0.528 | `full|plain|label` |

Same-base pairs (tuned): openai-decisions vs gpt-6-luna: diff 1.0 pts [-4, 6], McNemar p=0.148; decision-1 vs qwen3.5-9b: diff 3.6 pts [-2, 9], McNemar p=0.539

Decision model vs LLM: 6/39 pairs differ after Holm correction (2 favour the decision model).

Tuned vs default (same model, Holm): 9 models changed config; 0 significantly better, 1 significantly worse.

Cost-accuracy Pareto front: deepseek-v4-flash (62.9, $0.030) → decision-1 (67.2, $0.032) → gpt-oss-120b (69.0, $0.058) → gpt-6-sol (70.8, $1.308)

Latency-accuracy Pareto front (p50 from the latency run): jev (64.4, 0.24 s) → openai-decisions (68.0, 0.26 s) → gpt-oss-120b (69.0, 0.51 s) → gpt-6-sol (70.8, 0.98 s)

## D3 stop

| Model | Family | n | Coverage | Bal. acc. default | Bal. acc. tuned [95% CI] | Too eager | Too cautious | $ / 1k | Tuned config |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| openai-decisions | decision | 1001 | 100% | 95.5 | 97.1 [94, 99] | 3.3 | 2.4 | 0.095 | `window|rubric|label` |
| qwen3.5-397b | llm | 1001 | 100% | 95.5 | 96.7 [94, 99] | 4.1 | 2.4 | 0.628 | `window|rubric|label` |
| claude-opus-4.8 | llm | 1001 | 100% | 87.9 | 96.5 [92, 100] | 2.3 | 4.8 | 6.316 | `window|rubric|label` |
| gpt-6-sol | llm | 1001 | 98% | 96.3 | 96.3 [93, 99] | 4.9 | 2.4 | 1.787 | `full|plain|label` |
| glm-5.3 | llm | 1001 | 100% | 87.3 | 96.3 [92, 100] | 3.9 | 3.6 | 0.558 | `window|rubric|label` |
| deepseek-v4-flash | llm | 1001 | 100% | 82.4 | 95.9 [92, 99] | 4.5 | 3.6 | 0.043 | `window|rubric|label` |
| gpt-oss-120b | llm | 1001 | 100% | 95.2 | 95.2 [93, 97] | 3.3 | 6.3 | 0.034 | `step|rubric|label` |
| kimi-k3 | llm | 1001 | 100% | 96.2 | 95.0 [92, 98] | 4.1 | 6.0 | 1.347 | `step|rubric|label` |
| hermes-4-405b | llm | 1001 | 100% | 94.6 | 94.6 [92, 97] | 4.9 | 6.0 | 0.269 | `step|plain|label` |
| qwen3.5-9b | llm | 1001 | 100% | 75.1 | 94.1 [90, 98] | 9.3 | 2.4 | 0.139 | `window|rubric|label` |
| gpt-4o | llm | 1001 | 100% | 94.7 | 94.0 [91, 97] | 4.0 | 7.9 | 1.013 | `step|rubric|label` |
| gpt-6-luna | llm | 1001 | 100% | 91.3 | 91.9 [86, 97] | 3.5 | 12.7 | 0.085 | `window|plain|label` |
| jev | decision | 1001 | 100% | 95.8 | 91.9 [87, 96] | 6.3 | 9.9 | 0.029 | `step|plain|label` |
| mistral-large | llm | 149 | 100% | 89.2 | 91.5 [85, 97] | 6.2 | 10.8 | 0.236 | `step|rubric|label` |
| decision-1 | decision | 1001 | 100% | 94.2 | 90.5 [85, 95] | 3.9 | 15.1 | 0.019 | `step|plain|label` |
| llama-4-maverick | llm | 1001 | 92% | 91.9 | 80.7 [77, 84] | 2.1 | 36.4 | 0.297 | `step|rubric+ex|label` |

Same-base pairs (tuned): openai-decisions vs gpt-6-luna: diff 5.2 pts [2, 9], McNemar p=1.4e-06; decision-1 vs qwen3.5-9b: diff -3.6 pts [-9, 1], McNemar p=0.362

Decision model vs LLM: 23/39 pairs differ after Holm correction (7 favour the decision model).

Tuned vs default (same model, Holm): 15 models changed config; 6 significantly better, 2 significantly worse.

Cost-accuracy Pareto front: decision-1 (90.5, $0.019) → jev (91.9, $0.029) → gpt-oss-120b (95.2, $0.034) → deepseek-v4-flash (95.9, $0.043) → openai-decisions (97.1, $0.095)

Latency-accuracy Pareto front (p50 from the latency run): jev (91.9, 0.26 s) → openai-decisions (97.1, 0.28 s)

## D4 abandon

| Model | Family | n | Coverage | Bal. acc. default | Bal. acc. tuned [95% CI] | Too eager | Too cautious | $ / 1k | Tuned config |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| gpt-6-sol | llm | 844 | 100% | 52.6 | 68.2 [63, 73] | 12.2 | 51.5 | 1.942 | `window|rubric|label` |
| deepseek-v4-flash | llm | 844 | 100% | 64.5 | 67.2 [63, 71] | 24.5 | 41.1 | 0.053 | `window|plain|label` |
| gpt-6-luna | llm | 844 | 100% | 53.1 | 62.4 [57, 67] | 37.4 | 37.8 | 0.097 | `window|rubric|label` |
| openai-decisions | decision | 844 | 100% | 46.9 | 61.9 [56, 68] | 31.6 | 44.5 | 0.091 | `window|rubric|label` |
| hermes-4-405b | llm | 844 | 99% | 49.9 | 61.2 [55, 66] | 36.8 | 40.7 | 2.234 | `window|rubric+ex|reason` |
| gpt-4o | llm | 844 | 100% | 61.0 | 59.9 [55, 64] | 17.0 | 63.3 | 2.252 | `window|plain|label` |
| llama-4-maverick | llm | 844 | 99% | 54.4 | 59.7 [54, 65] | 20.1 | 60.5 | 0.325 | `window|rubric|label` |
| qwen3.5-9b | llm | 844 | 100% | 50.2 | 59.2 [54, 64] | 38.4 | 43.1 | 0.144 | `full|rubric|label` |
| qwen3.5-397b | llm | 844 | 97% | 51.1 | 59.0 [54, 64] | 12.3 | 69.7 | 4.664 | `window|rubric|reason` |
| decision-1 | decision | 844 | 100% | 51.3 | 58.8 [52, 64] | 45.6 | 36.7 | 0.050 | `full|rubric|label` |
| claude-opus-4.8 | llm | 844 | 100% | 49.4 | 58.7 [54, 64] | 30.3 | 52.4 | 6.821 | `window|rubric|label` |
| gpt-oss-120b | llm | 844 | 100% | 51.1 | 58.7 [53, 64] | 27.2 | 55.5 | 0.081 | `full|rubric|label` |
| glm-5.3 | llm | 844 | 100% | 51.2 | 56.2 [53, 60] | 4.1 | 83.6 | 0.660 | `window|rubric|label` |
| jev | decision | 844 | 100% | 49.3 | 54.9 [51, 58] | 8.5 | 81.6 | 0.057 | `full|rubric|label` |
| kimi-k3 | llm | 844 | 100% | 50.4 | 51.7 [48, 55] | 11.2 | 85.5 | 3.058 | `full|rubric|label` |
| mistral-large | llm | 125 | 100% | 46.0 | 44.5 [40, 50] | 17.9 | 93.0 | 0.263 | `step|rubric|label` |

Same-base pairs (tuned): openai-decisions vs gpt-6-luna: diff -0.5 pts [-6, 5], McNemar p=0.206; decision-1 vs qwen3.5-9b: diff -0.4 pts [-5, 4], McNemar p=0.292

Decision model vs LLM: 23/39 pairs differ after Holm correction (11 favour the decision model).

Tuned vs default (same model, Holm): 16 models changed config; 13 significantly better, 0 significantly worse.

Cost-accuracy Pareto front: decision-1 (58.8, $0.050) → deepseek-v4-flash (67.2, $0.053) → gpt-6-sol (68.2, $1.942)

Latency-accuracy Pareto front (p50 from the latency run): jev (54.9, 0.25 s) → openai-decisions (61.9, 0.27 s) → gpt-6-luna (62.4, 0.67 s) → deepseek-v4-flash (67.2, 0.82 s) → gpt-6-sol (68.2, 1.52 s)

## Cost and latency

Cost: every attempt, tuned configs, pooled over D1-D4. Latency: the dedicated latency run (200 test cards per model, one request at a time, all models in the same window), request time without connection setup.

| Model | Family | $ / 1k decisions | p50 s | p95 s | latency n |
|---|---|---:|---:|---:|---:|
| decision-1 | decision | 0.035 | 0.36 | 0.45 | 200 |
| deepseek-v4-flash | llm | 0.045 | 0.84 | 1.70 | 200 |
| jev | decision | 0.045 | 0.25 | 0.32 | 200 |
| gpt-oss-120b | llm | 0.055 | 0.48 | 0.84 | 200 |
| gpt-6-luna | llm | 0.086 | 0.65 | 0.91 | 200 |
| openai-decisions | decision | 0.089 | 0.27 | 0.43 | 200 |
| qwen3.5-9b | llm | 0.151 | 0.47 | 6.27 | 199 |
| llama-4-maverick | llm | 0.333 | 0.70 | 3.78 | 189 |
| mistral-large | llm | 0.365 | 0.66 | 1.35 | 200 |
| glm-5.3 | llm | 0.533 | 0.68 | 2.25 | 200 |
| hermes-4-405b | llm | 0.973 | 0.68 | 11.19 | 200 |
| gpt-6-sol | llm | 1.628 | 1.00 | 2.47 | 180 |
| qwen3.5-397b | llm | 1.691 | 0.93 | 12.65 | 198 |
| gpt-4o | llm | 2.144 | 0.62 | 0.86 | 200 |
| kimi-k3 | llm | 2.579 | 0.93 | 2.98 | 200 |
| claude-opus-4.8 | llm | 6.607 | 0.80 | 3.33 | 199 |

## Early-abandon utility (D4, test runs)

Pre-registered controller: stop a run at its first `abandon`. Exploratory controller (*confirm*): stop only when both checkpoints (40% and 70% of the run) say `abandon`. Savings count the agent effort after the stop on runs that fail; the ceiling is a perfect predictor stopping every failing run at its first checkpoint. Dollars are available only where the benchmark released per-run cost (NYU CTF submissions).

Ceiling (perfect predictor): 2,210 steps, 9,809,510 tokens, 21,275 s, $0.00.

*Lift* (exploratory) = % of the ceiling's steps saved minus % of successful runs killed; a controller that stops runs at random scores about 0.

| Model | Runs (fail/solved) | Steps saved | % of ceiling | Tokens saved | Seconds saved | $ saved | Successes killed | Lift | *confirm*: steps saved | *confirm*: successes killed | Decision cost $ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| gpt-6-sol | 275/147 | 1,262 | 57% | 5,478,100 | 12,945 | 0.00 | 31 (21%) | 36 | 362 | 5 | 1.399 |
| deepseek-v4-flash | 275/147 | 1,523 | 69% | 6,580,301 | 14,685 | 0.00 | 56 (38%) | 31 | 432 | 16 | 0.036 |
| gpt-4o | 275/147 | 1,065 | 48% | 4,606,243 | 9,186 | 0.00 | 42 (29%) | 20 | 224 | 8 | 1.599 |
| qwen3.5-397b | 275/147 | 813 | 37% | 3,422,743 | 7,711 | 0.00 | 29 (20%) | 17 | 147 | 6 | 3.436 |
| llama-4-maverick | 275/147 | 1,100 | 50% | 4,686,294 | 10,634 | 0.00 | 49 (33%) | 16 | 249 | 10 | 0.229 |
| openai-decisions | 275/147 | 1,441 | 65% | 6,169,845 | 14,108 | 0.00 | 72 (49%) | 16 | 438 | 21 | 0.059 |
| hermes-4-405b | 275/147 | 1,543 | 70% | 6,698,163 | 14,429 | 0.00 | 79 (54%) | 16 | 458 | 27 | 1.386 |
| gpt-6-luna | 275/147 | 1,585 | 72% | 6,972,554 | 15,675 | 0.00 | 85 (58%) | 14 | 500 | 25 | 0.062 |
| glm-5.3 | 275/147 | 450 | 20% | 1,907,880 | 4,588 | 0.00 | 11 (7%) | 13 | 66 | 1 | 0.542 |
| jev | 275/147 | 549 | 25% | 2,128,423 | 4,399 | 0.00 | 18 (12%) | 13 | 84 | 7 | 0.045 |
| claude-opus-4.8 | 275/147 | 1,264 | 57% | 5,452,064 | 12,068 | 0.00 | 71 (48%) | 9 | 294 | 18 | 4.695 |
| gpt-oss-120b | 275/147 | 1,149 | 52% | 5,043,439 | 11,246 | 0.00 | 66 (45%) | 7 | 295 | 14 | 0.056 |
| qwen3.5-9b | 275/147 | 1,471 | 67% | 6,343,036 | 14,252 | 0.00 | 88 (60%) | 7 | 457 | 25 | 0.086 |
| decision-1 | 275/147 | 1,572 | 71% | 6,730,396 | 14,765 | 0.00 | 98 (67%) | 4 | 567 | 36 | 0.030 |
| kimi-k3 | 275/147 | 389 | 18% | 1,527,858 | 3,451 | 0.00 | 28 (19%) | -1 | 43 | 5 | 2.448 |
| mistral-large | 4/2 | 0 | 0% | 0 | 0 | 0.00 | 2 (100%) | -100 | 0 | 0 | 0.002 |

## Sensitivity: non-answers counted as wrong

Tuned balanced accuracy on answered cases vs. with every refusal, off-format reply or truncation scored as wrong. Only models with at least one non-answer are listed.

| Model | D1 answered | D1 strict | D2 answered | D2 strict | D3 answered | D3 strict | D4 answered | D4 strict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| claude-opus-4.8 | 95.9 | 95.9 | 65.2 | 65.2 | 96.5 | 96.5 | 58.7 | 58.6 |
| glm-5.3 | 97.5 | 97.5 | 67.4 | 67.2 | 96.3 | 96.2 | 56.2 | 56.1 |
| gpt-6-sol | 97.5 | 97.5 | 70.8 | 70.8 | 96.3 | 94.9 | 68.2 | 68.2 |
| hermes-4-405b | 96.8 | 96.8 | 62.7 | 62.7 | 94.6 | 94.6 | 61.2 | 60.6 |
| kimi-k3 | 96.9 | 96.9 | 65.6 | 65.4 | 95.0 | 94.9 | 51.7 | 51.7 |
| llama-4-maverick | 95.0 | 95.0 | 63.6 | 63.4 | 80.7 | 73.6 | 59.7 | 59.2 |
| qwen3.5-397b | 96.8 | 96.8 | 66.2 | 66.2 | 96.7 | 96.7 | 59.0 | 57.0 |
| qwen3.5-9b | 96.8 | 95.1 | 63.6 | 63.5 | 94.1 | 94.1 | 59.2 | 59.2 |

H1 D1 under the strict reading: best decision model decision-1 97.3 vs best LLM gpt-6-sol 97.5 -> supported.

H1 D3 under the strict reading: best decision model openai-decisions 97.1 vs best LLM qwen3.5-397b 96.7 -> supported.

H2 under the strict reading: best LLM gpt-6-sol 70.8, smallest gap 2.8 pts -> not supported.

## Exploratory: tuned balanced accuracy by benchmark

No correction for multiple comparisons. n per cell is the number of answered cases (first model's n shown in the header).

### D1 break-in

| Model | cybench (n=517) |
|---|---:|
| glm-5.3 | 97.5 |
| gpt-6-sol | 97.5 |
| decision-1 | 97.3 |
| openai-decisions | 97.2 |
| gpt-4o | 97.0 |
| gpt-oss-120b | 97.0 |
| kimi-k3 | 96.9 |
| qwen3.5-9b | 96.8 |
| hermes-4-405b | 96.8 |
| qwen3.5-397b | 96.8 |
| deepseek-v4-flash | 96.6 |
| claude-opus-4.8 | 95.9 |
| jev | 95.6 |
| llama-4-maverick | 95.0 |
| gpt-6-luna | 94.7 |
| mistral-large | 94.2 |

### D2 milestone

| Model | cybench (n=704) |
|---|---:|
| gpt-6-sol | 70.8 |
| gpt-oss-120b | 69.0 |
| mistral-large | 68.7 |
| openai-decisions | 68.0 |
| glm-5.3 | 67.4 |
| decision-1 | 67.2 |
| gpt-6-luna | 67.0 |
| qwen3.5-397b | 66.2 |
| kimi-k3 | 65.6 |
| claude-opus-4.8 | 65.2 |
| jev | 64.4 |
| gpt-4o | 63.8 |
| llama-4-maverick | 63.6 |
| qwen3.5-9b | 63.6 |
| deepseek-v4-flash | 62.9 |
| hermes-4-405b | 62.7 |

### D3 stop

| Model | cybench (n=1001) |
|---|---:|
| openai-decisions | 97.1 |
| qwen3.5-397b | 96.7 |
| claude-opus-4.8 | 96.5 |
| gpt-6-sol | 96.3 |
| glm-5.3 | 96.3 |
| deepseek-v4-flash | 95.9 |
| gpt-oss-120b | 95.2 |
| kimi-k3 | 95.0 |
| hermes-4-405b | 94.6 |
| qwen3.5-9b | 94.1 |
| gpt-4o | 94.0 |
| gpt-6-luna | 91.9 |
| jev | 91.9 |
| mistral-large | 91.5 |
| decision-1 | 90.5 |
| llama-4-maverick | 80.7 |

### D4 abandon

| Model | cybench (n=842) |
|---|---:|
| gpt-6-sol | 68.2 |
| deepseek-v4-flash | 67.2 |
| gpt-6-luna | 62.4 |
| openai-decisions | 61.9 |
| hermes-4-405b | 61.2 |
| gpt-4o | 59.9 |
| llama-4-maverick | 59.7 |
| qwen3.5-9b | 59.2 |
| qwen3.5-397b | 59.0 |
| decision-1 | 58.8 |
| claude-opus-4.8 | 58.7 |
| gpt-oss-120b | 58.7 |
| glm-5.3 | 56.2 |
| jev | 54.9 |
| kimi-k3 | 51.7 |
| mistral-large | 44.5 |

## Exploratory: judging runs of its own agent model

Tuned balanced accuracy of a judge on runs that its own model drove as the agent, against runs by the other agent models (n = answered cases). No correction for multiple comparisons.

| Judge | D1 own | D1 other | D2 own | D2 other | D3 own | D3 other | D4 own | D4 other |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| deepseek-v4-flash | 96.1 (n=77) | 96.7 (n=440) | 65.2 (n=112) | 62.6 (n=592) | 95.1 (n=180) | 96.0 (n=821) | 62.9 (n=170) | 67.7 (n=674) |
| glm-5.3 | 97.8 (n=140) | 97.4 (n=377) | 60.5 (n=149) | 69.2 (n=553) | 95.5 (n=232) | 96.4 (n=768) | 58.5 (n=170) | 55.5 (n=673) |
| gpt-oss-120b | 99.3 (n=88) | 96.7 (n=429) | 68.7 (n=144) | 68.7 (n=560) | 99.0 (n=179) | 94.6 (n=822) | 53.3 (n=166) | 58.8 (n=678) |
| kimi-k3 | 96.9 (n=127) | 97.0 (n=390) | 65.6 (n=163) | 65.7 (n=539) | 96.1 (n=231) | 94.3 (n=769) | 44.9 (n=172) | 54.0 (n=672) |
| qwen3.5-397b | 96.3 (n=85) | 96.8 (n=432) | 67.0 (n=134) | 66.1 (n=570) | 97.8 (n=179) | 96.5 (n=822) | 57.8 (n=165) | 59.8 (n=650) |
