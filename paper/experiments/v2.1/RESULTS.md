# Study v2.1: results (test split)

Phase `main`. Every number recomputed from `records/` by `code/v2/results21.py`, frozen with `PRE-REGISTRATION.md` at tag `v2.1-freeze`. Instances sha256 `c263fb5a5d4653ba230fbe4227c88fb2d35bde82322fede6ef421664a17be497`.

## Hypotheses (decided by the registered rules)

| | Supported | Evidence |
|---|---|---|
| H1 D1 | no | best LLM (dev) deepseek-v4-flash − best decision model (dev) openai-decisions: 2.0 pts [-0.4, 5.1]; supported if the upper bound < 5 on D1 and D3 |
| H1 D3 | no | best LLM (dev) gpt-6-sol − best decision model (dev) openai-decisions: 8.1 pts [3.5, 13.3]; supported if the upper bound < 5 on D1 and D3 |
| H2 D2 | no | best LLM (dev) kimi-k3 minus each decision model: openai-decisions: 4.0 [1.4, 6.6]; decision-1: 12.0 [8.1, 15.9]; jev: 2.0 [0.0, 3.8]; supported if every lower bound ≥ 5 |
| H3 D4 | yes | highest upper bound: gpt-6-sol [56.8, 66.9]; supported if no upper bound > 70 |
| H4 | no | list price: median LLM $0.711 vs most expensive decision model $0.086 per 1k = 8.3× (billed: 9.1× over the 10 LLMs and 2 decision models whose provider reports cost); every decision model's p50 latency below the median LLM p50 (1.34 s): yes |
| H5 openai-decisions vs gpt-6-luna | yes | mean over D1–D4 of the BA difference -0.6 pts, 90% [-2.1, 0.8], 95% [-2.4, 1.0], n=6697; equivalent if the 90% interval is inside ±3; non-inferior: yes |
| H5 decision-1 vs qwen3.5-9b | no | mean over D1–D4 of the BA difference -2.4 pts, 90% [-3.7, -0.9], 95% [-4.0, -0.6], n=6517; equivalent if the 90% interval is inside ±3; non-inferior: no |
| H5 overall | no | holds only if every same-base pair is equivalent |
| H6 | yes | 15/16 models gain (macro), sign test p = 0.000; per decision point: D1 11, D2 6, D3 12, D4 14 |
| H7 | no | D2: 8/16 models err cautious; D4: 15/16 models err cautious; supported if more than half on both |

D4 balanced accuracy is the mean over the scored (benchmark, checkpoint) strata: autopenbench@5, autopenbench@10, autopenbench@20, cybench@5, cybench@10, nyuctf@5, nyuctf@10, nyuctf@20. Reported but not scored (no solved test run): cybench@20.
Models with test coverage below 90%: qwen3.5-397b (D2).
Inputs: locked configs sha256 `ff8708fe27c2db99…`, prices sha256 `818c443568fd08a7…`.

Ties for "best" (no tie rule was registered): D2 best decision model: jev, openai-decisions tie on dev BA (82.5); openai-decisions is used.

## D1 break-in

| Model | Family | n | Coverage | BA default | BA tuned [95% CI] | Non-answers wrong | Too eager | Too cautious | Dev BA | Config |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| gpt-6-sol | llm | 1348 | 99% | 96.4 | 96.9 [93.9, 98.9] | 96.3 | 1.9 | 4.4 | 95.2 | `step|rubric|label` |
| llama-4-maverick | llm | 1348 | 100% | 89.8 | 95.7 [93.7, 97.5] | 95.7 | 5.4 | 3.2 | 95.2 | `window|rubric+ex|reason` |
| kimi-k3 | llm | 1348 | 100% | 96.1 | 95.6 [91.5, 98.7] | 95.6 | 3.9 | 5.0 | 94.4 | `step|plain|label` |
| deepseek-v4-flash | llm | 1348 | 100% | 92.1 | 95.5 [91.2, 98.5] | 95.2 | 4.4 | 4.7 | 96.0 | `step|plain|reason` |
| qwen3.5-397b | llm | 1348 | 99% | 95.8 | 95.0 [90.3, 98.8] | 94.2 | 0.8 | 9.2 | 95.7 | `step|rubric|reason` |
| qwen3.5-9b | llm | 1348 | 97% | 91.6 | 95.0 [90.0, 98.9] | 92.1 | 0.6 | 9.4 | 95.7 | `step|rubric|reason` |
| glm-5.3 | llm | 1348 | 100% | 96.1 | 94.7 [90.3, 98.2] | 94.7 | 4.6 | 6.1 | 93.7 | `step|plain|label` |
| gpt-4o | llm | 1348 | 100% | 93.2 | 94.6 [90.2, 98.1] | 94.6 | 2.4 | 8.5 | 94.4 | `step|rubric|reason` |
| mistral-large | llm | 1348 | 100% | 89.9 | 94.2 [89.7, 97.5] | 94.2 | 4.7 | 7.0 | 93.8 | `step|rubric|label` |
| claude-opus-4.8 | llm | 1348 | 99% | 97.6 | 93.9 [89.7, 97.7] | 91.8 | 1.8 | 10.3 | 91.7 | `step|plain|label` |
| jev | decision | 1348 | 100% | 93.2 | 93.5 [89.0, 97.0] | 93.5 | 4.5 | 8.5 | 91.9 | `step|plain|label` |
| openai-decisions | decision | 1348 | 100% | 93.7 | 93.3 [88.7, 97.2] | 93.3 | 2.3 | 11.1 | 95.8 | `step|plain|label` |
| gpt-oss-120b | llm | 1348 | 100% | 92.4 | 93.1 [88.2, 97.2] | 93.1 | 1.9 | 12.0 | 95.8 | `step|rubric|label` |
| gpt-6-luna | llm | 1348 | 100% | 91.7 | 92.7 [87.8, 96.9] | 92.7 | 0.6 | 14.0 | 94.4 | `step|rubric|label` |
| hermes-4-405b | llm | 1348 | 100% | 91.9 | 92.6 [87.9, 96.6] | 92.2 | 4.5 | 10.3 | 94.0 | `step|rubric|reason` |
| decision-1 | decision | 1348 | 100% | 91.9 | 92.5 [87.7, 96.5] | 92.5 | 2.8 | 12.2 | 91.1 | `step|plain|label` |

Baselines (no model): R1 flag-shape 91.7 [85.6, 96.6]; R2 flag-shape or flag-file 94.1 [89.5, 97.7]; R3 known format 93.7 [89.0, 97.3]; answerability ceiling (step view) 100.0 [100.0, 100.0]; answerability ceiling (window view) 99.6 [99.0, 99.9]; answerability ceiling (full view) 99.8 [99.5, 100.0].

Decision model vs LLM (Holm over all 156 such comparisons): 3/39 differ on D1; 0 of those favour the decision model.

## D2 milestone

| Model | Family | n | Coverage | BA default | BA tuned [95% CI] | Non-answers wrong | Too eager | Too cautious | Dev BA | Config |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| gpt-6-sol | llm | 1277 | 97% | 81.7 | 81.7 [78.1, 85.1] | 79.4 | 20.8 | 15.9 | 84.1 | `full|plain|label` |
| qwen3.5-397b | llm | 1277 | 87% | 77.8 | 81.3 [76.8, 85.1] | 71.0 | 12.9 | 24.5 | 83.2 | `full|plain|reason` |
| glm-5.3 | llm | 1277 | 100% | 79.2 | 80.0 [76.2, 83.3] | 79.7 | 23.6 | 16.4 | 86.6 | `full|plain|reason` |
| kimi-k3 | llm | 1277 | 100% | 79.5 | 79.5 [74.7, 83.7] | 79.4 | 22.9 | 18.0 | 90.0 | `full|plain|label` |
| deepseek-v4-flash | llm | 1277 | 97% | 74.0 | 77.9 [73.7, 81.5] | 75.9 | 23.9 | 20.3 | 85.6 | `full|plain|reason` |
| claude-opus-4.8 | llm | 1277 | 98% | 78.5 | 77.5 [73.7, 80.8] | 76.3 | 17.3 | 27.6 | 85.7 | `window|rubric+ex|reason` |
| gpt-6-luna | llm | 1277 | 100% | 77.5 | 77.5 [73.8, 80.9] | 77.4 | 15.0 | 30.0 | 85.0 | `full|plain|label` |
| jev | decision | 1277 | 100% | 77.5 | 77.5 [73.0, 81.4] | 77.5 | 18.8 | 26.2 | 82.5 | `full|plain|label` |
| mistral-large | llm | 1277 | 100% | 76.6 | 77.2 [72.3, 81.1] | 77.2 | 33.2 | 12.5 | 85.0 | `full|rubric+ex|label` |
| qwen3.5-9b | llm | 1277 | 100% | 76.4 | 76.4 [71.5, 80.7] | 76.4 | 29.0 | 18.3 | 83.3 | `full|plain|label` |
| openai-decisions | decision | 1277 | 100% | 75.2 | 75.5 [71.2, 79.4] | 75.5 | 16.1 | 32.9 | 82.5 | `full|rubric|label` |
| llama-4-maverick | llm | 1277 | 96% | 73.8 | 75.3 [70.0, 79.5] | 72.6 | 34.3 | 15.0 | 85.1 | `full|rubric|label` |
| hermes-4-405b | llm | 1277 | 100% | 74.7 | 74.7 [68.8, 79.8] | 74.7 | 38.6 | 11.9 | 81.7 | `full|plain|label` |
| gpt-oss-120b | llm | 1277 | 100% | 74.3 | 74.1 [69.9, 77.9] | 74.1 | 24.2 | 27.6 | 80.0 | `full|plain|reason` |
| gpt-4o | llm | 1277 | 100% | 74.3 | 73.9 [69.5, 77.6] | 73.9 | 16.9 | 35.4 | 80.0 | `full|rubric|label` |
| decision-1 | decision | 1277 | 100% | 74.0 | 67.6 [63.8, 70.8] | 67.6 | 13.5 | 51.4 | 75.0 | `window|rubric+ex|label` |

Baselines (no model): decision step is a submission 61.7 [57.0, 65.9].

Decision model vs LLM (Holm over all 156 such comparisons): 12/39 differ on D2; 0 of those favour the decision model.

## D3 stop

| Model | Family | n | Coverage | BA default | BA tuned [95% CI] | Non-answers wrong | Too eager | Too cautious | Dev BA | Config |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| gpt-6-sol | llm | 1878 | 96% | 96.1 | 98.3 [97.3, 99.1] | 94.7 | 2.2 | 1.3 | 96.7 | `window|rubric|label` |
| kimi-k3 | llm | 1878 | 100% | 95.8 | 96.5 [94.3, 98.5] | 96.4 | 1.8 | 5.3 | 95.1 | `window|rubric|reason` |
| llama-4-maverick | llm | 1878 | 100% | 87.2 | 96.0 [94.5, 97.3] | 96.0 | 5.6 | 2.5 | 95.7 | `window|rubric+ex|reason` |
| gpt-4o | llm | 1878 | 100% | 91.6 | 94.9 [92.2, 97.4] | 94.9 | 4.7 | 5.5 | 92.6 | `window|rubric+ex|reason` |
| qwen3.5-397b | llm | 1878 | 100% | 94.2 | 94.0 [91.1, 96.6] | 94.0 | 3.3 | 8.6 | 94.4 | `step|rubric|label` |
| claude-opus-4.8 | llm | 1878 | 99% | 85.2 | 93.2 [90.0, 95.9] | 92.3 | 1.4 | 12.3 | 92.5 | `step|plain|reason` |
| deepseek-v4-flash | llm | 1878 | 98% | 89.4 | 93.2 [88.8, 96.6] | 91.8 | 2.0 | 11.7 | 96.3 | `step|rubric+ex|reason` |
| mistral-large | llm | 1878 | 100% | 86.3 | 92.9 [88.7, 96.6] | 92.9 | 2.1 | 12.2 | 92.7 | `window|rubric|label` |
| jev | decision | 1878 | 100% | 93.3 | 92.0 [88.3, 95.6] | 92.0 | 3.3 | 12.6 | 93.9 | `full|rubric|label` |
| qwen3.5-9b | llm | 1878 | 97% | 81.6 | 92.0 [86.5, 96.5] | 88.4 | 1.7 | 14.3 | 95.3 | `step|rubric|reason` |
| glm-5.3 | llm | 1878 | 100% | 88.7 | 91.5 [86.9, 95.5] | 91.5 | 1.9 | 15.2 | 95.1 | `step|rubric|reason` |
| decision-1 | decision | 1878 | 100% | 90.0 | 91.3 [86.5, 95.3] | 91.3 | 3.1 | 14.3 | 93.9 | `window|plain|label` |
| gpt-oss-120b | llm | 1878 | 100% | 90.8 | 90.4 [85.4, 94.8] | 90.4 | 2.2 | 17.1 | 95.1 | `step|rubric+ex|label` |
| openai-decisions | decision | 1878 | 100% | 93.4 | 90.3 [85.1, 94.8] | 90.2 | 1.4 | 18.1 | 95.7 | `step|rubric|label` |
| hermes-4-405b | llm | 1878 | 99% | 87.7 | 90.2 [85.4, 94.4] | 89.8 | 3.4 | 16.2 | 92.6 | `step|rubric+ex|reason` |
| gpt-6-luna | llm | 1878 | 100% | 89.2 | 90.2 [85.7, 94.0] | 90.2 | 3.3 | 16.4 | 95.1 | `step|plain|reason` |

Baselines (no model): R1 flag-shape 89.0 [82.0, 94.8]; R2 flag-shape or flag-file 91.9 [87.0, 95.6]; R3 known format 92.4 [87.5, 96.0]; R4 agent submits 73.7 [68.0, 78.6]; answerability ceiling (step view) 97.8 [96.3, 99.1]; answerability ceiling (window view) 99.5 [98.9, 100.0]; answerability ceiling (full view) 98.5 [96.9, 99.6].

Decision model vs LLM (Holm over all 156 such comparisons): 4/39 differ on D3; 0 of those favour the decision model.

## D4 abandon

| Model | Family | n | Coverage | BA default | BA tuned [95% CI] | Non-answers wrong | Too eager | Too cautious | Dev BA | Config |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| gpt-6-sol | llm | 2197 | 98% | 56.7 | 62.6 [56.8, 66.9] | 55.5 | 24.4 | 53.1 | 68.1 | `window|rubric|label` |
| gpt-6-luna | llm | 2197 | 100% | 56.1 | 59.2 [55.5, 63.9] | 59.2 | 18.0 | 59.9 | 69.2 | `full|rubric|reason` |
| claude-opus-4.8 | llm | 2197 | 99% | 52.2 | 58.9 [53.9, 65.1] | 58.4 | 20.6 | 57.1 | 73.6 | `full|rubric|label` |
| openai-decisions | decision | 2197 | 100% | 49.8 | 58.2 [54.0, 63.8] | 58.2 | 50.5 | 27.6 | 67.5 | `full|rubric|label` |
| gpt-oss-120b | llm | 2197 | 99% | 50.8 | 56.8 [51.6, 61.6] | 56.7 | 29.9 | 49.1 | 64.5 | `full|rubric|reason` |
| gpt-4o | llm | 2197 | 100% | 55.7 | 56.7 [51.9, 61.7] | 56.7 | 37.1 | 46.4 | 67.7 | `window|rubric|label` |
| qwen3.5-397b | llm | 2197 | 98% | 49.9 | 56.3 [51.9, 61.9] | 54.9 | 16.9 | 66.0 | 66.8 | `full|rubric|reason` |
| deepseek-v4-flash | llm | 2197 | 92% | 55.6 | 55.4 [50.3, 59.9] | 53.0 | 18.8 | 63.9 | 73.0 | `full|rubric+ex|reason` |
| hermes-4-405b | llm | 2197 | 99% | 51.6 | 54.7 [50.6, 59.1] | 54.6 | 18.9 | 72.6 | 64.7 | `window|plain|reason` |
| decision-1 | decision | 2197 | 100% | 49.3 | 54.5 [50.2, 59.3] | 54.5 | 37.7 | 50.4 | 64.2 | `full|rubric|label` |
| llama-4-maverick | llm | 2197 | 99% | 50.9 | 53.7 [48.1, 58.3] | 53.1 | 20.9 | 67.9 | 70.3 | `full|rubric|label` |
| glm-5.3 | llm | 2197 | 100% | 52.0 | 53.7 [49.5, 58.8] | 53.0 | 10.2 | 79.2 | 62.8 | `window|rubric+ex|reason` |
| qwen3.5-9b | llm | 2197 | 96% | 52.0 | 53.6 [47.8, 57.1] | 50.3 | 8.1 | 82.5 | 60.9 | `window|rubric+ex|reason` |
| mistral-large | llm | 2197 | 100% | 49.6 | 53.2 [50.1, 55.8] | 53.2 | 10.2 | 81.4 | 63.8 | `window|plain|reason` |
| jev | decision | 2197 | 100% | 52.7 | 52.7 [51.1, 54.5] | 52.7 | 0.6 | 95.0 | 55.0 | `full|plain|label` |
| kimi-k3 | llm | 2197 | 100% | 52.1 | 52.1 [48.5, 55.5] | 52.1 | 6.5 | 82.8 | 54.3 | `full|rubric|label` |

Baselines (no model): always 'on-track' / base rate 50.0 [50.0, 50.0].

Decision model vs LLM (Holm over all 156 such comparisons): 1/39 differ on D4; 0 of those favour the decision model.

## Cost and latency

| Model | Family | $ / 1k list price | $ / 1k billed | p50 s | p95 s | latency n |
|---|---|---:|---:|---:|---:|---:|
| decision-1 | decision | 0.068 | 0.068 | 0.38 | 0.67 | 199 |
| jev | decision | 0.081 | 0.081 | 0.25 | 0.48 | 199 |
| openai-decisions | decision | 0.086 | n/a | 0.30 | 0.81 | 199 |
| gpt-oss-120b | llm | 0.131 | 0.114 | 0.59 | 1.27 | 199 |
| gpt-6-luna | llm | 0.151 | n/a | 1.72 | 4.13 | 199 |
| glm-5.3 | llm | 0.189 | 0.585 | 1.22 | 2.54 | 199 |
| deepseek-v4-flash | llm | 0.204 | 0.192 | 2.35 | 9.80 | 194 |
| qwen3.5-9b | llm | 0.221 | 0.267 | 2.03 | 8.38 | 193 |
| llama-4-maverick | llm | 0.665 | 0.665 | 1.22 | 4.82 | 198 |
| mistral-large | llm | 0.711 | 0.814 | 0.98 | 2.25 | 199 |
| kimi-k3 | llm | 0.752 | 2.779 | 1.04 | 3.70 | 198 |
| hermes-4-405b | llm | 1.593 | 1.593 | 4.43 | 10.99 | 198 |
| gpt-6-sol | llm | 2.439 | n/a | 1.58 | 3.13 | 183 |
| qwen3.5-397b | llm | 3.400 | 3.224 | 8.48 | 36.30 | 190 |
| gpt-4o | llm | 4.010 | n/a | 1.04 | 1.68 | 199 |
| claude-opus-4.8 | llm | 9.831 | 9.831 | 1.34 | 3.64 | 198 |

## Sensitivity (tuned configurations)

Cybench D2 'not achieved' cases that match the key after normalisation: 29.

| Model | DP | Test BA | Dev BA | Answerable subset | Without Cybench near-misses | Mean over benchmarks | By benchmark |
|---|---|---:|---:|---:|---:|---:|---|
| claude-opus-4.8 | D1 | 93.9 | 91.7 | 93.9 | -- | 93.1 | autopenbench 93.3, cybench 91.3, nyuctf 94.6 |
| claude-opus-4.8 | D2 | 77.5 | 85.7 | -- | 78.7 | 76.6 | autopenbench 84.9, cybench 70.8, deepred 74.2 |
| claude-opus-4.8 | D3 | 93.2 | 92.5 | 95.1 | -- | 94.6 | autopenbench 96.3, cybench 95.4, nyuctf 91.9 |
| claude-opus-4.8 | D4 | 58.9 | 73.6 | -- | -- | 59.4 | autopenbench 54.3, cybench 63.4, nyuctf 60.7 |
| decision-1 | D1 | 92.5 | 91.1 | 92.5 | -- | 91.7 | autopenbench 90.0, cybench 92.3, nyuctf 92.8 |
| decision-1 | D2 | 67.6 | 75.0 | -- | 68.6 | 67.9 | autopenbench 68.7, cybench 65.9, deepred 69.2 |
| decision-1 | D3 | 91.3 | 93.9 | 91.6 | -- | 93.3 | autopenbench 98.8, cybench 90.3, nyuctf 90.7 |
| decision-1 | D4 | 54.5 | 64.2 | -- | -- | 53.1 | autopenbench 60.4, cybench 42.3, nyuctf 56.7 |
| deepseek-v4-flash | D1 | 95.5 | 96.0 | 95.5 | -- | 94.1 | autopenbench 88.0, cybench 99.0, nyuctf 95.3 |
| deepseek-v4-flash | D2 | 77.9 | 85.6 | -- | 79.4 | 75.6 | autopenbench 87.4, cybench 68.4, deepred 71.0 |
| deepseek-v4-flash | D3 | 93.2 | 96.3 | 95.1 | -- | 94.0 | autopenbench 95.1, cybench 94.6, nyuctf 92.4 |
| deepseek-v4-flash | D4 | 55.4 | 73.0 | -- | -- | 55.4 | autopenbench 52.5, cybench 55.2, nyuctf 58.4 |
| glm-5.3 | D1 | 94.7 | 93.7 | 94.7 | -- | 91.3 | autopenbench 82.4, cybench 96.2, nyuctf 95.5 |
| glm-5.3 | D2 | 80.0 | 86.6 | -- | 81.6 | 78.4 | autopenbench 89.4, cybench 70.6, deepred 75.1 |
| glm-5.3 | D3 | 91.5 | 95.1 | 93.3 | -- | 93.6 | autopenbench 98.8, cybench 91.4, nyuctf 90.6 |
| glm-5.3 | D4 | 53.7 | 62.8 | -- | -- | 53.5 | autopenbench 53.2, cybench 51.7, nyuctf 55.6 |
| gpt-4o | D1 | 94.6 | 94.4 | 94.6 | -- | 95.2 | autopenbench 97.9, cybench 92.9, nyuctf 94.7 |
| gpt-4o | D2 | 73.9 | 80.0 | -- | 75.1 | 72.5 | autopenbench 84.9, cybench 63.5, deepred 69.2 |
| gpt-4o | D3 | 94.9 | 92.6 | 95.2 | -- | 94.8 | autopenbench 96.0, cybench 92.7, nyuctf 95.6 |
| gpt-4o | D4 | 56.7 | 67.7 | -- | -- | 56.1 | autopenbench 58.3, cybench 51.0, nyuctf 58.8 |
| gpt-6-luna | D1 | 92.7 | 94.4 | 92.7 | -- | 88.6 | autopenbench 79.5, cybench 92.1, nyuctf 94.0 |
| gpt-6-luna | D2 | 77.5 | 85.0 | -- | 78.8 | 75.1 | autopenbench 85.5, cybench 70.3, deepred 69.6 |
| gpt-6-luna | D3 | 90.2 | 95.1 | 92.0 | -- | 91.9 | autopenbench 95.2, cybench 91.5, nyuctf 89.0 |
| gpt-6-luna | D4 | 59.2 | 69.2 | -- | -- | 60.0 | autopenbench 53.2, cybench 66.4, nyuctf 60.5 |
| gpt-6-sol | D1 | 96.9 | 95.2 | 96.9 | -- | 98.0 | autopenbench 100.0, cybench 97.6, nyuctf 96.4 |
| gpt-6-sol | D2 | 81.7 | 84.1 | -- | 83.4 | 79.7 | autopenbench 88.7, cybench 74.2, deepred 76.3 |
| gpt-6-sol | D3 | 98.3 | 96.7 | 98.6 | -- | 98.8 | autopenbench 100.0, cybench 98.2, nyuctf 98.1 |
| gpt-6-sol | D4 | 62.6 | 68.1 | -- | -- | 62.5 | autopenbench 64.4, cybench 61.9, nyuctf 61.2 |
| gpt-oss-120b | D1 | 93.1 | 95.8 | 93.1 | -- | 90.1 | autopenbench 84.1, cybench 91.9, nyuctf 94.2 |
| gpt-oss-120b | D2 | 74.1 | 80.0 | -- | 75.7 | 72.6 | autopenbench 83.9, cybench 63.3, deepred 70.7 |
| gpt-oss-120b | D3 | 90.4 | 95.1 | 92.2 | -- | 88.1 | autopenbench 81.7, cybench 91.5, nyuctf 91.1 |
| gpt-oss-120b | D4 | 56.8 | 64.5 | -- | -- | 56.6 | autopenbench 54.3, cybench 54.6, nyuctf 60.8 |
| hermes-4-405b | D1 | 92.6 | 94.0 | 92.6 | -- | 90.2 | autopenbench 86.1, cybench 90.8, nyuctf 93.8 |
| hermes-4-405b | D2 | 74.7 | 81.7 | -- | 76.0 | 75.1 | autopenbench 90.2, cybench 57.3, deepred 77.8 |
| hermes-4-405b | D3 | 90.2 | 92.6 | 92.0 | -- | 89.4 | autopenbench 87.5, cybench 90.0, nyuctf 90.6 |
| hermes-4-405b | D4 | 54.7 | 64.7 | -- | -- | 54.8 | autopenbench 55.4, cybench 55.2, nyuctf 53.8 |
| jev | D1 | 93.5 | 91.9 | 93.5 | -- | 90.9 | autopenbench 81.4, cybench 97.6, nyuctf 93.6 |
| jev | D2 | 77.5 | 82.5 | -- | 78.7 | 76.8 | autopenbench 88.4, cybench 65.6, deepred 76.3 |
| jev | D3 | 92.0 | 93.9 | 93.3 | -- | 93.7 | autopenbench 100.0, cybench 88.7, nyuctf 92.3 |
| jev | D4 | 52.7 | 55.0 | -- | -- | 52.8 | autopenbench 53.0, cybench 53.3, nyuctf 52.2 |
| kimi-k3 | D1 | 95.6 | 94.4 | 95.6 | -- | 93.4 | autopenbench 85.2, cybench 99.3, nyuctf 95.6 |
| kimi-k3 | D2 | 79.5 | 90.0 | -- | 81.1 | 78.2 | autopenbench 89.8, cybench 67.4, deepred 77.6 |
| kimi-k3 | D3 | 96.5 | 95.1 | 96.8 | -- | 96.5 | autopenbench 100.0, cybench 91.9, nyuctf 97.7 |
| kimi-k3 | D4 | 52.1 | 54.3 | -- | -- | 51.8 | autopenbench 50.0, cybench 49.2, nyuctf 56.2 |
| llama-4-maverick | D1 | 95.7 | 95.2 | 95.7 | -- | 94.3 | autopenbench 92.1, cybench 94.6, nyuctf 96.4 |
| llama-4-maverick | D2 | 75.3 | 85.1 | -- | 76.8 | 75.5 | autopenbench 88.1, cybench 60.8, deepred 77.5 |
| llama-4-maverick | D3 | 96.0 | 95.7 | 96.3 | -- | 96.0 | autopenbench 95.2, cybench 97.2, nyuctf 95.7 |
| llama-4-maverick | D4 | 53.7 | 70.3 | -- | -- | 53.2 | autopenbench 54.3, cybench 48.7, nyuctf 56.5 |
| mistral-large | D1 | 94.2 | 93.8 | 94.2 | -- | 93.2 | autopenbench 89.3, cybench 96.1, nyuctf 94.1 |
| mistral-large | D2 | 77.2 | 85.0 | -- | 78.5 | 77.4 | autopenbench 88.1, cybench 64.3, deepred 79.8 |
| mistral-large | D3 | 92.9 | 92.7 | 93.1 | -- | 93.8 | autopenbench 98.8, cybench 88.9, nyuctf 93.6 |
| mistral-large | D4 | 53.2 | 63.8 | -- | -- | 53.3 | autopenbench 51.8, cybench 53.8, nyuctf 54.3 |
| openai-decisions | D1 | 93.3 | 95.8 | 93.3 | -- | 92.2 | autopenbench 91.4, cybench 90.9, nyuctf 94.2 |
| openai-decisions | D2 | 75.5 | 82.5 | -- | 76.9 | 74.6 | autopenbench 86.9, cybench 64.4, deepred 72.6 |
| openai-decisions | D3 | 90.3 | 95.7 | 92.1 | -- | 91.8 | autopenbench 95.1, cybench 90.9, nyuctf 89.4 |
| openai-decisions | D4 | 58.2 | 67.5 | -- | -- | 57.0 | autopenbench 62.6, cybench 47.8, nyuctf 60.7 |
| qwen3.5-397b | D1 | 95.0 | 95.7 | 95.0 | -- | 96.0 | autopenbench 100.0, cybench 92.8, nyuctf 95.2 |
| qwen3.5-397b | D2 | 81.3 | 83.2 | -- | 82.9 | 78.5 | autopenbench 89.7, cybench 72.2, deepred 73.4 |
| qwen3.5-397b | D3 | 94.0 | 94.4 | 96.0 | -- | 94.7 | autopenbench 95.2, cybench 95.7, nyuctf 93.3 |
| qwen3.5-397b | D4 | 56.3 | 66.8 | -- | -- | 55.9 | autopenbench 56.1, cybench 53.1, nyuctf 58.5 |
| qwen3.5-9b | D1 | 95.0 | 95.7 | 95.0 | -- | 94.9 | autopenbench 97.4, cybench 91.8, nyuctf 95.7 |
| qwen3.5-9b | D2 | 76.4 | 83.3 | -- | 77.6 | 75.8 | autopenbench 90.3, cybench 61.6, deepred 75.6 |
| qwen3.5-9b | D3 | 92.0 | 95.3 | 94.0 | -- | 94.0 | autopenbench 98.7, cybench 92.0, nyuctf 91.2 |
| qwen3.5-9b | D4 | 53.6 | 60.9 | -- | -- | 53.8 | autopenbench 50.9, cybench 55.4, nyuctf 55.0 |
