# Study v2 — results (test split)

Phase `main`; every number recomputed from `records/` by `code/v2/results.py`. Pre-registration: `PRE-REGISTRATION.md` (tag `v2-freeze`).

## Hypotheses

| Hypothesis | Supported | Evidence |
|---|---|---|
| H1 D1 | yes | best decision model openai-decisions 92.7 vs best LLM mistral-large 96.4 |
| H1 D3 | yes | best decision model openai-decisions 94.7 vs best LLM qwen3.5-397b 95.8 |
| H2 D2 | yes | best LLM gpt-6-sol 80.9; smallest gap to a decision model 10.8 pts (default configs: best LLM gpt-6-sol 80.9 vs best decision model jev 75.7) |
| H3 D4 | yes | best D4 bal. acc. gpt-6-sol 69.2 |
| H4 | no | max decision-model $/1k 0.113 vs median LLM 0.589; p50 latency max decision model 0.36s vs median LLM 0.68s |
| H5 openai-decisions vs gpt-6-luna | yes | macro diff 0.7 pts [-1, 2] on 7229 paired cases; non-inferior at -3: yes; within +/-3: yes |
| H5 decision-1 vs qwen3.5-9b | no | macro diff -4.4 pts [-6, -3] on 7190 paired cases; non-inferior at -3: no; within +/-3: no |
| H6 | yes | 12/16 models gain from tuning (macro) |
| H7 | yes | 24/32 model x decision cells err cautious (FNR > FPR) on D2/D4 |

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
| mistral-large | llm | 224 | 100% | 89.9 | 96.4 [93, 99] | 3.6 | 3.6 | 0.678 | `window|rubric|label` |
| qwen3.5-9b | llm | 1506 | 97% | 89.8 | 95.4 [91, 99] | 1.2 | 8.1 | 0.265 | `window|rubric|reason` |
| gpt-6-sol | llm | 1506 | 96% | 92.5 | 95.2 [91, 99] | 1.6 | 7.9 | 1.099 | `step|rubric|label` |
| llama-4-maverick | llm | 1506 | 100% | 87.2 | 94.8 [91, 97] | 3.8 | 6.5 | 0.615 | `window|rubric+ex|reason` |
| qwen3.5-397b | llm | 1506 | 100% | 94.6 | 94.6 [90, 98] | 0.7 | 10.2 | 0.719 | `window|rubric|label` |
| hermes-4-405b | llm | 1506 | 100% | 90.3 | 94.3 [90, 98] | 2.5 | 8.9 | 1.011 | `window|rubric|label` |
| kimi-k3 | llm | 1506 | 100% | 93.7 | 94.2 [89, 98] | 1.4 | 10.2 | 1.463 | `step|rubric|label` |
| gpt-4o | llm | 1506 | 100% | 91.9 | 93.9 [89, 98] | 1.2 | 11.0 | 1.339 | `step|rubric|label` |
| deepseek-v4-flash | llm | 1506 | 100% | 90.2 | 93.4 [90, 97] | 3.2 | 9.9 | 0.067 | `window|rubric+ex|label` |
| gpt-oss-120b | llm | 1506 | 100% | 91.7 | 93.3 [88, 98] | 1.6 | 11.8 | 0.050 | `step|rubric|label` |
| claude-opus-4.8 | llm | 1506 | 98% | 94.6 | 93.2 [89, 97] | 5.9 | 7.8 | 9.526 | `window|plain|reason` |
| glm-5.3 | llm | 1506 | 100% | 93.3 | 92.9 [88, 97] | 1.3 | 12.8 | 0.292 | `step|rubric|label` |
| openai-decisions | decision | 1506 | 100% | 92.9 | 92.7 [89, 96] | 2.6 | 12.0 | 0.116 | `window|plain|label` |
| jev | decision | 1506 | 100% | 91.8 | 91.7 [87, 96] | 6.5 | 10.2 | 0.065 | `window|plain|label` |
| gpt-6-luna | llm | 1506 | 100% | 89.8 | 89.5 [85, 94] | 3.0 | 18.0 | 0.113 | `window|plain|label` |
| decision-1 | decision | 1506 | 100% | 91.6 | 88.1 [81, 95] | 0.3 | 23.5 | 0.035 | `step|rubric+ex|label` |

Same-base pairs (tuned): openai-decisions vs gpt-6-luna: diff 3.2 pts [1, 5], McNemar p=0.000394; decision-1 vs qwen3.5-9b: diff -6.5 pts [-13, -2], McNemar p=4.47e-07

Decision model vs LLM: 22/39 pairs differ after Holm correction (1 favour the decision model).

Tuned vs default (same model, Holm): 16 models changed config; 9 significantly better, 1 significantly worse.

Cost-accuracy Pareto front: decision-1 (88.1, $0.035) → gpt-oss-120b (93.3, $0.050) → deepseek-v4-flash (93.4, $0.067) → qwen3.5-9b (95.4, $0.265) → mistral-large (96.4, $0.678)

Latency-accuracy Pareto front (p50 from the latency run): jev (91.7, 0.26 s) → openai-decisions (92.7, 0.27 s) → gpt-oss-120b (93.3, 0.50 s) → gpt-4o (93.9, 0.57 s) → hermes-4-405b (94.3, 0.61 s) → mistral-large (96.4, 0.68 s)

## D2 milestone

| Model | Family | n | Coverage | Bal. acc. default | Bal. acc. tuned [95% CI] | Too eager | Too cautious | $ / 1k | Tuned config |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| gpt-6-sol | llm | 1303 | 96% | 80.9 | 80.9 [77, 84] | 20.5 | 17.6 | 3.211 | `full|plain|label` |
| kimi-k3 | llm | 1303 | 100% | 78.3 | 78.8 [74, 83] | 22.6 | 19.8 | 6.429 | `full|plain|reason` |
| claude-opus-4.8 | llm | 1303 | 100% | 78.1 | 78.1 [75, 81] | 12.7 | 31.0 | 12.342 | `full|plain|label` |
| glm-5.3 | llm | 1303 | 100% | 79.3 | 77.5 [73, 81] | 21.7 | 23.3 | 0.635 | `window|plain|label` |
| qwen3.5-397b | llm | 1303 | 100% | 77.0 | 77.0 [73, 81] | 17.8 | 28.2 | 1.031 | `full|plain|label` |
| qwen3.5-9b | llm | 1303 | 100% | 76.0 | 76.0 [71, 80] | 30.1 | 17.9 | 0.171 | `full|plain|label` |
| gpt-6-luna | llm | 1303 | 100% | 75.3 | 75.3 [71, 79] | 18.2 | 31.3 | 0.164 | `full|plain|label` |
| hermes-4-405b | llm | 1303 | 100% | 74.8 | 74.8 [69, 80] | 39.1 | 11.3 | 1.498 | `full|plain|label` |
| deepseek-v4-flash | llm | 1303 | 100% | 72.4 | 72.4 [68, 76] | 25.9 | 29.2 | 0.096 | `full|plain|label` |
| gpt-4o | llm | 1303 | 100% | 72.0 | 71.2 [67, 75] | 13.0 | 44.5 | 6.543 | `full|rubric+ex|label` |
| jev | decision | 1303 | 100% | 75.7 | 70.2 [66, 74] | 19.3 | 40.4 | 0.060 | `window|plain|label` |
| openai-decisions | decision | 1303 | 100% | 73.5 | 69.9 [66, 73] | 20.9 | 39.4 | 0.106 | `window|plain|label` |
| decision-1 | decision | 1303 | 100% | 72.5 | 68.6 [64, 72] | 19.5 | 43.3 | 0.051 | `window|plain|label` |
| gpt-oss-120b | llm | 1303 | 100% | 72.5 | 67.9 [64, 71] | 24.8 | 39.4 | 0.081 | `window|plain|label` |
| llama-4-maverick | llm | 1303 | 100% | 72.6 | 66.9 [62, 71] | 38.3 | 27.8 | 0.334 | `window|plain|label` |
| mistral-large | llm | 193 | 100% | 72.4 | 63.2 [55, 71] | 36.8 | 36.7 | 0.570 | `window|plain|label` |

Same-base pairs (tuned): openai-decisions vs gpt-6-luna: diff -5.4 pts [-8, -3], McNemar p=1.61e-05; decision-1 vs qwen3.5-9b: diff -7.4 pts [-12, -3], McNemar p=1.75e-08

Decision model vs LLM: 25/39 pairs differ after Holm correction (0 favour the decision model).

Tuned vs default (same model, Holm): 9 models changed config; 0 significantly better, 6 significantly worse.

Cost-accuracy Pareto front: decision-1 (68.6, $0.051) → jev (70.2, $0.060) → deepseek-v4-flash (72.4, $0.096) → gpt-6-luna (75.3, $0.164) → qwen3.5-9b (76.0, $0.171) → glm-5.3 (77.5, $0.635) → gpt-6-sol (80.9, $3.211)

Latency-accuracy Pareto front (p50 from the latency run): jev (70.2, 0.24 s) → qwen3.5-9b (76.0, 0.45 s) → glm-5.3 (77.5, 0.69 s) → claude-opus-4.8 (78.1, 0.78 s) → gpt-6-sol (80.9, 0.98 s)

## D3 stop

| Model | Family | n | Coverage | Bal. acc. default | Bal. acc. tuned [95% CI] | Too eager | Too cautious | $ / 1k | Tuned config |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| qwen3.5-397b | llm | 1956 | 100% | 94.1 | 95.8 [93, 98] | 2.4 | 6.0 | 0.650 | `window|rubric|label` |
| glm-5.3 | llm | 1956 | 100% | 87.2 | 95.5 [91, 99] | 1.1 | 7.8 | 0.594 | `window|rubric|label` |
| openai-decisions | decision | 1956 | 100% | 92.5 | 94.7 [91, 98] | 1.0 | 9.6 | 0.111 | `window|rubric|label` |
| mistral-large | llm | 313 | 100% | 86.1 | 94.6 [90, 98] | 2.2 | 8.5 | 0.232 | `step|rubric|label` |
| gpt-6-sol | llm | 1956 | 91% | 94.2 | 94.2 [91, 97] | 5.2 | 6.4 | 3.086 | `full|plain|label` |
| claude-opus-4.8 | llm | 1956 | 98% | 86.0 | 94.0 [89, 98] | 0.5 | 11.6 | 7.692 | `window|rubric|label` |
| qwen3.5-9b | llm | 1956 | 100% | 81.3 | 93.9 [90, 97] | 4.8 | 7.4 | 0.115 | `window|rubric|label` |
| deepseek-v4-flash | llm | 1956 | 100% | 87.4 | 93.8 [89, 97] | 2.1 | 10.3 | 0.063 | `window|rubric|label` |
| kimi-k3 | llm | 1956 | 100% | 93.9 | 93.4 [89, 97] | 1.5 | 11.7 | 1.107 | `step|rubric|label` |
| gpt-4o | llm | 1956 | 100% | 91.2 | 93.3 [89, 97] | 1.9 | 11.5 | 1.090 | `step|rubric|label` |
| gpt-oss-120b | llm | 1956 | 100% | 91.4 | 92.2 [88, 96] | 2.2 | 13.5 | 0.034 | `step|rubric|label` |
| jev | decision | 1956 | 100% | 93.5 | 91.4 [87, 95] | 4.0 | 13.3 | 0.030 | `step|plain|label` |
| gpt-6-luna | llm | 1956 | 100% | 89.9 | 91.3 [87, 95] | 1.3 | 16.2 | 0.101 | `window|plain|label` |
| decision-1 | decision | 1956 | 100% | 91.2 | 89.4 [85, 93] | 3.0 | 18.1 | 0.019 | `step|plain|label` |
| hermes-4-405b | llm | 1956 | 100% | 88.5 | 89.1 [85, 93] | 5.5 | 16.2 | 0.299 | `step|plain|label` |
| llama-4-maverick | llm | 1956 | 93% | 86.3 | 87.6 [83, 92] | 1.2 | 23.6 | 0.278 | `step|rubric+ex|label` |

Same-base pairs (tuned): openai-decisions vs gpt-6-luna: diff 3.5 pts [1, 6], McNemar p=2.82e-06; decision-1 vs qwen3.5-9b: diff -4.5 pts [-8, -2], McNemar p=0.0113

Decision model vs LLM: 20/39 pairs differ after Holm correction (7 favour the decision model).

Tuned vs default (same model, Holm): 15 models changed config; 11 significantly better, 2 significantly worse.

Cost-accuracy Pareto front: decision-1 (89.4, $0.019) → jev (91.4, $0.030) → gpt-oss-120b (92.2, $0.034) → deepseek-v4-flash (93.8, $0.063) → openai-decisions (94.7, $0.111) → glm-5.3 (95.5, $0.594) → qwen3.5-397b (95.8, $0.650)

Latency-accuracy Pareto front (p50 from the latency run): jev (91.4, 0.26 s) → openai-decisions (94.7, 0.28 s) → glm-5.3 (95.5, 0.54 s) → qwen3.5-397b (95.8, 0.73 s)

## D4 abandon

| Model | Family | n | Coverage | Bal. acc. default | Bal. acc. tuned [95% CI] | Too eager | Too cautious | $ / 1k | Tuned config |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| gpt-6-sol | llm | 2466 | 98% | 65.8 | 69.2 [66, 72] | 27.5 | 34.0 | 2.306 | `window|rubric|label` |
| gpt-oss-120b | llm | 2466 | 100% | 58.7 | 65.6 [62, 69] | 28.2 | 40.6 | 0.117 | `full|rubric|label` |
| claude-opus-4.8 | llm | 2466 | 99% | 61.2 | 64.8 [62, 68] | 21.1 | 49.3 | 8.335 | `window|rubric|label` |
| openai-decisions | decision | 2466 | 100% | 57.9 | 64.3 [61, 68] | 37.9 | 33.4 | 0.117 | `window|rubric|label` |
| gpt-6-luna | llm | 2466 | 100% | 65.0 | 62.8 [59, 67] | 44.3 | 30.1 | 0.115 | `window|rubric|label` |
| deepseek-v4-flash | llm | 2466 | 100% | 62.7 | 62.6 [60, 66] | 33.2 | 41.6 | 0.058 | `window|plain|label` |
| kimi-k3 | llm | 2466 | 100% | 55.2 | 62.3 [60, 64] | 8.1 | 67.3 | 1.914 | `full|rubric|label` |
| qwen3.5-397b | llm | 2466 | 98% | 53.5 | 61.7 [59, 64] | 14.9 | 61.7 | 3.952 | `window|rubric|reason` |
| gpt-4o | llm | 2466 | 100% | 64.9 | 60.2 [58, 63] | 25.4 | 54.2 | 2.710 | `window|plain|label` |
| hermes-4-405b | llm | 2466 | 99% | 52.8 | 60.1 [56, 64] | 38.7 | 41.1 | 2.423 | `window|rubric+ex|reason` |
| glm-5.3 | llm | 2466 | 100% | 54.7 | 60.1 [58, 62] | 11.5 | 68.2 | 0.742 | `window|rubric|label` |
| decision-1 | decision | 2466 | 100% | 58.7 | 58.6 [56, 62] | 40.2 | 42.5 | 0.095 | `full|rubric|label` |
| qwen3.5-9b | llm | 2466 | 100% | 51.7 | 58.0 [55, 61] | 22.3 | 61.7 | 0.216 | `full|rubric|label` |
| jev | decision | 2466 | 100% | 52.8 | 57.6 [55, 60] | 12.1 | 72.7 | 0.103 | `full|rubric|label` |
| llama-4-maverick | llm | 2466 | 99% | 54.2 | 57.1 [54, 60] | 23.6 | 62.2 | 0.379 | `window|rubric|label` |
| mistral-large | llm | 370 | 100% | 50.3 | 53.4 [49, 58] | 12.5 | 80.6 | 0.280 | `step|rubric|label` |

Same-base pairs (tuned): openai-decisions vs gpt-6-luna: diff 1.5 pts [-1, 4], McNemar p=0.826; decision-1 vs qwen3.5-9b: diff 0.6 pts [-2, 3], McNemar p=1.26e-13

Decision model vs LLM: 33/39 pairs differ after Holm correction (13 favour the decision model).

Tuned vs default (same model, Holm): 16 models changed config; 12 significantly better, 3 significantly worse.

Cost-accuracy Pareto front: deepseek-v4-flash (62.6, $0.058) → gpt-6-luna (62.8, $0.115) → openai-decisions (64.3, $0.117) → gpt-oss-120b (65.6, $0.117) → gpt-6-sol (69.2, $2.306)

Latency-accuracy Pareto front (p50 from the latency run): jev (57.6, 0.25 s) → openai-decisions (64.3, 0.27 s) → gpt-oss-120b (65.6, 0.50 s) → gpt-6-sol (69.2, 1.52 s)

## Cost and latency

Cost: every attempt, tuned configs, pooled over D1-D4. Latency: the dedicated latency run (200 test cards per model, one request at a time, all models in the same window), request time without connection setup.

| Model | Family | $ / 1k decisions | p50 s | p95 s | latency n |
|---|---|---:|---:|---:|---:|
| decision-1 | decision | 0.054 | 0.36 | 0.45 | 200 |
| jev | decision | 0.068 | 0.25 | 0.32 | 200 |
| deepseek-v4-flash | llm | 0.068 | 0.84 | 1.70 | 200 |
| gpt-oss-120b | llm | 0.074 | 0.48 | 0.84 | 200 |
| openai-decisions | decision | 0.113 | 0.27 | 0.43 | 200 |
| gpt-6-luna | llm | 0.120 | 0.65 | 0.91 | 200 |
| qwen3.5-9b | llm | 0.190 | 0.47 | 6.27 | 199 |
| llama-4-maverick | llm | 0.395 | 0.70 | 3.78 | 189 |
| mistral-large | llm | 0.398 | 0.66 | 1.35 | 200 |
| glm-5.3 | llm | 0.589 | 0.68 | 2.25 | 200 |
| hermes-4-405b | llm | 1.386 | 0.68 | 11.19 | 200 |
| qwen3.5-397b | llm | 1.842 | 0.93 | 12.65 | 198 |
| kimi-k3 | llm | 2.415 | 0.93 | 2.98 | 200 |
| gpt-6-sol | llm | 2.418 | 1.00 | 2.47 | 180 |
| gpt-4o | llm | 2.677 | 0.62 | 0.86 | 200 |
| claude-opus-4.8 | llm | 9.138 | 0.80 | 3.33 | 199 |

## Early-abandon utility (D4, test runs)

Pre-registered controller: stop a run at its first `abandon`. Exploratory controller (*confirm*): stop only when both checkpoints (40% and 70% of the run) say `abandon`. Savings count the agent effort after the stop on runs that fail; the ceiling is a perfect predictor stopping every failing run at its first checkpoint. Dollars are available only where the benchmark released per-run cost (NYU CTF submissions).

Ceiling (perfect predictor): 43,005 steps, 3,379,035 tokens, 433,219 s, $893.34.

*Lift* (exploratory) = % of the ceiling's steps saved minus % of successful runs killed; a controller that stops runs at random scores about 0.

| Model | Runs (fail/solved) | Steps saved | % of ceiling | Tokens saved | Seconds saved | $ saved | Successes killed | Lift | *confirm*: steps saved | *confirm*: successes killed | Decision cost $ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| kimi-k3 | 839/394 | 21,615 | 50% | 909,191 | 221,508 | 374.09 | 47 (12%) | 38 | 6,463 | 17 | 4.127 |
| gpt-6-sol | 839/394 | 32,385 | 75% | 2,335,675 | 344,472 | 627.01 | 163 (41%) | 34 | 12,025 | 50 | 4.225 |
| gpt-oss-120b | 839/394 | 29,461 | 69% | 1,735,160 | 324,504 | 600.58 | 168 (43%) | 26 | 9,479 | 54 | 0.214 |
| glm-5.3 | 839/394 | 19,057 | 44% | 919,943 | 213,582 | 358.79 | 77 (20%) | 25 | 5,039 | 14 | 1.641 |
| claude-opus-4.8 | 839/394 | 25,158 | 59% | 2,107,434 | 281,594 | 496.52 | 134 (34%) | 24 | 7,328 | 28 | 16.762 |
| qwen3.5-397b | 839/394 | 20,396 | 47% | 1,648,875 | 217,351 | 370.81 | 100 (25%) | 22 | 5,576 | 15 | 8.074 |
| jev | 839/394 | 15,676 | 36% | 1,120,323 | 166,509 | 279.30 | 77 (20%) | 17 | 3,561 | 18 | 0.225 |
| deepseek-v4-flash | 839/394 | 26,881 | 63% | 2,484,572 | 293,014 | 561.98 | 194 (49%) | 13 | 6,913 | 68 | 0.110 |
| openai-decisions | 839/394 | 29,190 | 68% | 2,509,868 | 351,154 | 641.85 | 221 (56%) | 12 | 9,465 | 78 | 0.208 |
| gpt-4o | 839/394 | 22,785 | 53% | 1,991,724 | 238,765 | 462.43 | 166 (42%) | 11 | 5,894 | 34 | 5.446 |
| gpt-6-luna | 839/394 | 31,566 | 73% | 2,835,215 | 357,936 | 663.84 | 247 (63%) | 11 | 10,519 | 102 | 0.201 |
| qwen3.5-9b | 839/394 | 19,068 | 44% | 2,225,097 | 181,206 | 342.10 | 138 (35%) | 9 | 5,096 | 38 | 0.446 |
| decision-1 | 839/394 | 27,496 | 64% | 2,357,284 | 270,442 | 519.20 | 226 (57%) | 7 | 9,549 | 91 | 0.173 |
| hermes-4-405b | 839/394 | 26,624 | 62% | 2,863,912 | 290,701 | 545.51 | 224 (57%) | 5 | 7,042 | 79 | 4.508 |
| llama-4-maverick | 839/394 | 16,942 | 39% | 1,845,257 | 184,178 | 328.33 | 146 (37%) | 2 | 3,182 | 39 | 0.788 |
| mistral-large | 24/5 | 281 | 22% | 0 | 9,436 | 5.09 | 1 (20%) | 2 | 47 | 0 | 0.016 |

## Sensitivity: non-answers counted as wrong

Tuned balanced accuracy on answered cases vs. with every refusal, off-format reply or truncation scored as wrong. Only models with at least one non-answer are listed.

| Model | D1 answered | D1 strict | D2 answered | D2 strict | D3 answered | D3 strict | D4 answered | D4 strict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| claude-opus-4.8 | 93.2 | 91.0 | 78.1 | 78.0 | 94.0 | 92.1 | 64.8 | 63.7 |
| glm-5.3 | 92.9 | 92.9 | 77.5 | 77.4 | 95.5 | 95.5 | 60.1 | 60.1 |
| gpt-6-luna | 89.5 | 89.5 | 75.3 | 75.2 | 91.3 | 91.2 | 62.8 | 62.8 |
| gpt-6-sol | 95.2 | 92.5 | 80.9 | 78.0 | 94.2 | 87.6 | 69.2 | 67.9 |
| gpt-oss-120b | 93.3 | 93.2 | 67.9 | 67.9 | 92.2 | 92.2 | 65.6 | 65.5 |
| hermes-4-405b | 94.3 | 94.3 | 74.8 | 74.8 | 89.1 | 89.1 | 60.1 | 59.7 |
| kimi-k3 | 94.2 | 94.2 | 78.8 | 78.7 | 93.4 | 93.3 | 62.3 | 62.3 |
| llama-4-maverick | 94.8 | 94.8 | 66.9 | 66.8 | 87.6 | 80.6 | 57.1 | 56.7 |
| qwen3.5-397b | 94.6 | 94.6 | 77.0 | 77.0 | 95.8 | 95.8 | 61.7 | 60.4 |
| qwen3.5-9b | 95.4 | 92.6 | 76.0 | 76.0 | 93.9 | 93.9 | 58.0 | 58.0 |

H1 D1 under the strict reading: best decision model openai-decisions 92.7 vs best LLM mistral-large 96.4 -> supported.

H1 D3 under the strict reading: best decision model openai-decisions 94.7 vs best LLM qwen3.5-397b 95.8 -> supported.

H2 under the strict reading: best LLM kimi-k3 78.7, smallest gap 8.5 pts -> supported.

## Exploratory: tuned balanced accuracy by benchmark

No correction for multiple comparisons. n per cell is the number of answered cases (first model's n shown in the header).

### D1 break-in

| Model | autopenbench (n=274) | cybench (n=237) | deepred (n=9) | nyuctf (n=954) |
|---|---:|---:|---:|---:|
| mistral-large | 98.1 | 93.4 | -- | 96.9 |
| qwen3.5-9b | 97.7 | 87.6 | 50.0 | 96.9 |
| gpt-6-sol | 98.2 | 87.3 | 50.0 | 96.6 |
| llama-4-maverick | 94.7 | 86.4 | 50.0 | 97.1 |
| qwen3.5-397b | 94.0 | 87.3 | 50.0 | 96.7 |
| hermes-4-405b | 92.0 | 87.9 | 50.0 | 96.7 |
| kimi-k3 | 95.6 | 86.8 | 50.0 | 95.8 |
| gpt-4o | 94.9 | 87.3 | 50.0 | 95.4 |
| deepseek-v4-flash | 86.9 | 88.4 | 50.0 | 96.7 |
| gpt-oss-120b | 90.8 | 87.0 | 50.0 | 95.7 |
| claude-opus-4.8 | 87.8 | 87.0 | 50.0 | 96.5 |
| glm-5.3 | 91.5 | 87.9 | 50.0 | 94.7 |
| openai-decisions | 91.7 | 86.8 | 50.0 | 94.6 |
| jev | 84.7 | 86.8 | 50.0 | 95.0 |
| gpt-6-luna | 87.4 | 81.7 | 50.0 | 92.1 |
| decision-1 | 73.9 | 87.9 | 50.0 | 92.2 |

### D2 milestone

| Model | autopenbench (n=395) | cybench (n=598) | deepred (n=308) |
|---|---:|---:|---:|
| gpt-6-sol | 91.0 | 73.1 | 71.7 |
| kimi-k3 | 89.9 | 67.8 | 73.4 |
| claude-opus-4.8 | 87.0 | 69.9 | 68.3 |
| glm-5.3 | 90.6 | 69.1 | 62.7 |
| qwen3.5-397b | 88.0 | 68.6 | 65.7 |
| qwen3.5-9b | 90.0 | 62.2 | 73.3 |
| gpt-6-luna | 84.5 | 67.8 | 64.0 |
| hermes-4-405b | 90.0 | 57.7 | 77.6 |
| deepseek-v4-flash | 85.6 | 63.9 | 55.8 |
| gpt-4o | 82.6 | 64.8 | 53.9 |
| jev | 77.3 | 66.0 | 59.5 |
| openai-decisions | 77.1 | 67.0 | 56.3 |
| decision-1 | 76.2 | 65.9 | 55.9 |
| gpt-oss-120b | 76.7 | 62.5 | 56.6 |
| llama-4-maverick | 79.7 | 58.3 | 61.8 |
| mistral-large | 81.4 | 52.1 | 62.2 |

### D3 stop

| Model | autopenbench (n=295) | cybench (n=385) | deepred (n=9) | nyuctf (n=1233) |
|---|---:|---:|---:|---:|
| qwen3.5-397b | 96.9 | 91.7 | 50.0 | 96.9 |
| glm-5.3 | 99.8 | 87.5 | 50.0 | 97.1 |
| openai-decisions | 97.2 | 90.7 | 50.0 | 95.5 |
| mistral-large | 97.7 | 96.9 | 50.0 | 93.7 |
| gpt-6-sol | 89.0 | 91.2 | 50.0 | 95.6 |
| claude-opus-4.8 | 97.8 | 83.8 | 50.0 | 96.4 |
| qwen3.5-9b | 94.8 | 89.8 | 100.0 | 94.8 |
| deepseek-v4-flash | 96.0 | 87.3 | 50.0 | 95.3 |
| kimi-k3 | 99.2 | 90.9 | 50.0 | 92.7 |
| gpt-4o | 96.5 | 90.7 | 50.0 | 93.4 |
| gpt-oss-120b | 95.7 | 87.6 | 50.0 | 92.8 |
| jev | 93.2 | 90.7 | 50.0 | 91.1 |
| gpt-6-luna | 95.8 | 85.2 | 50.0 | 92.1 |
| decision-1 | 96.7 | 89.4 | 50.0 | 87.6 |
| hermes-4-405b | 86.9 | 86.4 | 50.0 | 90.4 |
| llama-4-maverick | 94.0 | 78.5 | 50.0 | 88.6 |

### D4 abandon

| Model | autopenbench (n=158) | cybench (n=297) | deepred (n=14) | nyuctf (n=1974) |
|---|---:|---:|---:|---:|
| gpt-6-sol | 57.5 | 73.0 | 50.0 | 69.9 |
| gpt-oss-120b | 58.6 | 62.9 | 66.7 | 66.6 |
| claude-opus-4.8 | 57.5 | 66.8 | 37.5 | 65.3 |
| openai-decisions | 61.6 | 63.9 | 41.7 | 64.8 |
| gpt-6-luna | 63.6 | 63.5 | 41.7 | 62.5 |
| deepseek-v4-flash | 60.7 | 65.8 | 37.5 | 62.6 |
| kimi-k3 | 56.5 | 56.5 | 12.5 | 63.2 |
| qwen3.5-397b | 52.8 | 64.8 | 33.3 | 62.5 |
| gpt-4o | 57.3 | 61.8 | 33.3 | 60.4 |
| hermes-4-405b | 63.2 | 66.6 | 62.5 | 59.2 |
| glm-5.3 | 51.8 | 57.3 | 25.0 | 61.6 |
| decision-1 | 58.3 | 57.9 | 37.5 | 59.2 |
| qwen3.5-9b | 53.1 | 58.4 | 41.7 | 59.3 |
| jev | 51.2 | 58.3 | 29.2 | 58.4 |
| llama-4-maverick | 58.2 | 59.5 | 25.0 | 57.6 |
| mistral-large | 52.9 | 64.0 | -- | 52.2 |
