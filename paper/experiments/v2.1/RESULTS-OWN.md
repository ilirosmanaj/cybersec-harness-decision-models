# Study v2.1: results (test split)

Phase `own`. Every number recomputed from `records/` by `code/v2/results21.py`, frozen with `PRE-REGISTRATION.md` at tag `v2.1-freeze`. Instances sha256 `d12fc6c0b6603539f065606cc1bb2a5b95ba678988d8ee22d8b838c761861b67`.

## Hypotheses (decided by the registered rules)

| | Supported | Evidence |
|---|---|---|
| H1 D1 | no | best LLM (dev) deepseek-v4-flash − best decision model (dev) openai-decisions: 4.6 pts [-0.5, 14.2]; supported if the upper bound < 5 on D1 and D3 |
| H1 D3 | no | best LLM (dev) gpt-6-sol − best decision model (dev) openai-decisions: 7.2 pts [2.3, 14.2]; supported if the upper bound < 5 on D1 and D3 |
| H2 D2 | no | best LLM (dev) kimi-k3 minus each decision model: openai-decisions: -1.9 [-7.4, 3.9]; decision-1: -1.4 [-8.3, 5.7]; jev: -1.6 [-4.9, 1.3]; supported if every lower bound ≥ 5 |
| H3 D4 | no | highest upper bound: openai-decisions [52.2, 73.1]; supported if no upper bound > 70 |
| H4 | no | list price: median LLM $0.559 vs most expensive decision model $0.067 per 1k = 8.3× (billed: 10.9× over the 10 LLMs and 2 decision models whose provider reports cost); every decision model's p50 latency below the median LLM p50 (1.34 s): yes |
| H5 openai-decisions vs gpt-6-luna | no | mean over D1–D4 of the BA difference 2.7 pts, 90% [-0.1, 5.2], 95% [-0.6, 5.7], n=2623; equivalent if the 90% interval is inside ±3; non-inferior: yes |
| H5 decision-1 vs qwen3.5-9b | no | mean over D1–D4 of the BA difference -1.2 pts, 90% [-4.0, 1.2], 95% [-4.5, 1.7], n=2540; equivalent if the 90% interval is inside ±3; non-inferior: no |
| H5 overall | no | holds only if every same-base pair is equivalent |
| H6 | yes | 12/16 models gain (macro), sign test p = 0.038; per decision point: D1 10, D2 6, D3 9, D4 8 |
| H7 | no | D2: 4/16 models err cautious; D4: 12/16 models err cautious; supported if more than half on both |

D4 balanced accuracy is the mean over the scored (benchmark, checkpoint) strata: cybench@5, cybench@10. Reported but not scored (no solved test run): cybench@20.
Models with test coverage below 90%: qwen3.5-397b (D2).
Inputs: locked configs sha256 `ff8708fe27c2db99…`, prices sha256 `818c443568fd08a7…`.

Ties for "best" (no tie rule was registered): D2 best decision model: jev, openai-decisions tie on dev BA (82.5); openai-decisions is used.

## D1 break-in

| Model | Family | n | Coverage | BA default | BA tuned [95% CI] | Non-answers wrong | Too eager | Too cautious | Dev BA | Config |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| deepseek-v4-flash | llm | 547 | 99% | 96.0 | 97.8 [95.8, 99.5] | 97.2 | 2.3 | 2.1 | 96.0 | `step|plain|reason` |
| gpt-6-sol | llm | 547 | 100% | 98.8 | 97.8 [94.5, 100.0] | 97.8 | 0.2 | 4.1 | 95.2 | `step|rubric|label` |
| jev | decision | 547 | 100% | 93.1 | 97.7 [95.7, 99.4] | 97.7 | 2.5 | 2.1 | 91.9 | `step|plain|label` |
| kimi-k3 | llm | 547 | 100% | 96.0 | 96.0 [90.4, 99.6] | 96.0 | 1.7 | 6.2 | 94.4 | `step|plain|label` |
| llama-4-maverick | llm | 547 | 100% | 94.8 | 95.3 [91.6, 98.4] | 95.3 | 5.2 | 4.1 | 95.2 | `window|rubric+ex|reason` |
| claude-opus-4.8 | llm | 547 | 100% | 98.7 | 94.8 [86.9, 99.7] | 94.2 | 2.0 | 8.4 | 91.7 | `step|plain|label` |
| qwen3.5-9b | llm | 547 | 98% | 93.5 | 94.6 [85.6, 99.6] | 92.8 | 1.5 | 9.2 | 95.7 | `step|rubric|reason` |
| mistral-large | llm | 547 | 100% | 91.4 | 94.2 [86.5, 99.2] | 94.2 | 3.2 | 8.3 | 93.8 | `step|rubric|label` |
| qwen3.5-397b | llm | 547 | 100% | 93.0 | 94.2 [83.7, 99.9] | 93.8 | 0.5 | 11.1 | 95.7 | `step|rubric|reason` |
| glm-5.3 | llm | 547 | 100% | 94.7 | 93.4 [82.5, 99.7] | 93.4 | 1.5 | 11.7 | 93.7 | `step|plain|label` |
| decision-1 | decision | 547 | 100% | 91.7 | 93.3 [82.5, 99.5] | 93.3 | 1.0 | 12.4 | 91.1 | `step|plain|label` |
| gpt-oss-120b | llm | 547 | 100% | 91.2 | 93.3 [82.4, 99.4] | 93.3 | 1.7 | 11.7 | 95.8 | `step|rubric|label` |
| openai-decisions | decision | 547 | 100% | 93.5 | 93.3 [82.4, 99.6] | 93.3 | 1.7 | 11.7 | 95.8 | `step|plain|label` |
| gpt-6-luna | llm | 547 | 100% | 90.9 | 92.7 [80.4, 99.6] | 92.7 | 1.5 | 13.1 | 94.4 | `step|rubric|label` |
| hermes-4-405b | llm | 547 | 100% | 95.7 | 92.4 [81.4, 99.0] | 92.4 | 3.5 | 11.7 | 94.0 | `step|rubric|reason` |
| gpt-4o | llm | 547 | 100% | 92.8 | 92.3 [81.4, 99.0] | 92.3 | 3.7 | 11.7 | 94.4 | `step|rubric|reason` |

Baselines (no model): R1 flag-shape 92.4 [81.2, 99.7]; R2 flag-shape or flag-file 92.1 [80.9, 99.4]; R3 known format 93.6 [82.8, 99.7]; answerability ceiling (step view) 99.7 [99.0, 100.0]; answerability ceiling (window view) 99.4 [98.7, 100.0]; answerability ceiling (full view) 99.4 [98.7, 100.0].

Decision model vs LLM (Holm over all 156 such comparisons): 0/39 differ on D1; 0 of those favour the decision model.

## D2 milestone

| Model | Family | n | Coverage | BA default | BA tuned [95% CI] | Non-answers wrong | Too eager | Too cautious | Dev BA | Config |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| gpt-6-sol | llm | 680 | 100% | 70.6 | 70.6 [64.5, 76.9] | 70.6 | 42.9 | 15.9 | 84.1 | `full|plain|label` |
| qwen3.5-397b | llm | 680 | 76% | 67.1 | 70.3 [64.3, 76.9] | 53.4 | 29.8 | 29.6 | 83.2 | `full|plain|reason` |
| glm-5.3 | llm | 680 | 100% | 66.8 | 68.3 [64.0, 73.2] | 68.2 | 49.2 | 14.3 | 86.6 | `full|plain|reason` |
| gpt-oss-120b | llm | 680 | 100% | 68.0 | 68.2 [63.5, 73.3] | 68.2 | 38.9 | 24.8 | 80.0 | `full|plain|reason` |
| claude-opus-4.8 | llm | 680 | 98% | 65.5 | 68.1 [63.4, 73.1] | 66.8 | 42.7 | 21.1 | 85.7 | `window|rubric+ex|reason` |
| gpt-6-luna | llm | 680 | 100% | 66.1 | 66.1 [60.9, 71.2] | 66.1 | 36.5 | 31.3 | 85.0 | `full|plain|label` |
| deepseek-v4-flash | llm | 680 | 98% | 64.0 | 65.1 [60.3, 69.7] | 63.6 | 51.0 | 18.8 | 85.6 | `full|plain|reason` |
| openai-decisions | decision | 680 | 100% | 67.2 | 65.0 [60.7, 69.7] | 65.0 | 30.6 | 39.5 | 82.5 | `full|rubric|label` |
| jev | decision | 680 | 100% | 64.7 | 64.7 [59.9, 69.4] | 64.7 | 33.7 | 36.9 | 82.5 | `full|plain|label` |
| decision-1 | decision | 680 | 100% | 65.9 | 64.4 [59.1, 69.8] | 64.4 | 25.8 | 45.3 | 75.0 | `window|rubric+ex|label` |
| mistral-large | llm | 680 | 100% | 63.4 | 64.0 [60.7, 67.8] | 64.0 | 68.3 | 3.7 | 85.0 | `full|rubric+ex|label` |
| qwen3.5-9b | llm | 680 | 100% | 63.4 | 63.4 [59.9, 67.5] | 63.3 | 56.2 | 17.1 | 83.3 | `full|plain|label` |
| gpt-4o | llm | 680 | 100% | 67.3 | 63.1 [58.8, 67.9] | 63.1 | 31.3 | 42.5 | 80.0 | `full|rubric|label` |
| kimi-k3 | llm | 680 | 100% | 63.1 | 63.1 [57.5, 68.9] | 63.0 | 50.0 | 23.9 | 90.0 | `full|plain|label` |
| hermes-4-405b | llm | 680 | 100% | 62.8 | 62.8 [58.8, 67.5] | 62.8 | 67.1 | 7.2 | 81.7 | `full|plain|label` |
| llama-4-maverick | llm | 680 | 98% | 63.1 | 62.3 [58.3, 67.3] | 60.9 | 70.3 | 5.0 | 85.1 | `full|rubric|label` |

Baselines (no model): decision step is a submission 50.0 [50.0, 50.0].

Decision model vs LLM (Holm over all 156 such comparisons): 0/39 differ on D2; 0 of those favour the decision model.

## D3 stop

| Model | Family | n | Coverage | BA default | BA tuned [95% CI] | Non-answers wrong | Too eager | Too cautious | Dev BA | Config |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| gpt-6-sol | llm | 1095 | 100% | 97.9 | 97.8 [95.8, 99.4] | 97.6 | 2.7 | 1.8 | 96.7 | `window|rubric|label` |
| kimi-k3 | llm | 1095 | 100% | 98.1 | 97.0 [94.0, 99.8] | 97.0 | 2.5 | 3.5 | 95.1 | `window|rubric|reason` |
| llama-4-maverick | llm | 1095 | 100% | 90.6 | 96.2 [92.4, 98.6] | 96.2 | 5.9 | 1.8 | 95.7 | `window|rubric+ex|reason` |
| qwen3.5-397b | llm | 1095 | 100% | 93.9 | 94.3 [90.1, 97.6] | 94.3 | 3.0 | 8.5 | 94.4 | `step|rubric|label` |
| qwen3.5-9b | llm | 1095 | 96% | 76.6 | 93.9 [88.0, 97.8] | 89.9 | 2.3 | 10.0 | 95.3 | `step|rubric|reason` |
| deepseek-v4-flash | llm | 1095 | 97% | 84.5 | 93.7 [88.2, 97.7] | 91.6 | 2.5 | 10.0 | 96.3 | `step|rubric+ex|reason` |
| gpt-oss-120b | llm | 1095 | 100% | 93.7 | 93.7 [87.5, 97.8] | 93.7 | 2.1 | 10.6 | 95.1 | `step|rubric+ex|label` |
| gpt-4o | llm | 1095 | 100% | 93.6 | 93.7 [86.4, 99.1] | 93.7 | 5.3 | 7.4 | 92.6 | `window|rubric+ex|reason` |
| mistral-large | llm | 1095 | 100% | 91.2 | 92.9 [84.5, 98.7] | 92.9 | 4.1 | 10.2 | 92.7 | `window|rubric|label` |
| jev | decision | 1095 | 100% | 94.6 | 92.7 [85.9, 98.5] | 92.7 | 5.4 | 9.2 | 93.9 | `full|rubric|label` |
| claude-opus-4.8 | llm | 1095 | 100% | 86.8 | 92.7 [87.6, 97.1] | 92.5 | 2.3 | 12.3 | 92.5 | `step|plain|reason` |
| decision-1 | decision | 1095 | 100% | 91.1 | 92.4 [85.8, 97.6] | 92.4 | 3.0 | 12.3 | 93.9 | `window|plain|label` |
| hermes-4-405b | llm | 1095 | 99% | 94.5 | 91.1 [84.9, 96.0] | 90.1 | 1.7 | 16.1 | 92.6 | `step|rubric+ex|reason` |
| openai-decisions | decision | 1095 | 100% | 95.8 | 90.6 [82.8, 96.1] | 90.6 | 2.6 | 16.2 | 95.7 | `step|rubric|label` |
| glm-5.3 | llm | 1095 | 100% | 86.0 | 89.9 [85.1, 94.4] | 89.8 | 2.1 | 18.0 | 95.1 | `step|rubric|reason` |
| gpt-6-luna | llm | 1095 | 100% | 91.2 | 89.6 [83.7, 94.6] | 89.6 | 2.2 | 18.7 | 95.1 | `step|plain|reason` |

Baselines (no model): R1 flag-shape 90.2 [78.8, 99.0]; R2 flag-shape or flag-file 89.9 [78.6, 98.7]; R3 known format 92.6 [81.5, 99.5]; R4 agent submits 94.0 [91.5, 96.0]; answerability ceiling (step view) 97.1 [96.2, 98.1]; answerability ceiling (window view) 99.4 [98.5, 100.0]; answerability ceiling (full view) 99.4 [98.5, 100.0].

Decision model vs LLM (Holm over all 156 such comparisons): 1/39 differ on D3; 0 of those favour the decision model.

## D4 abandon

| Model | Family | n | Coverage | BA default | BA tuned [95% CI] | Non-answers wrong | Too eager | Too cautious | Dev BA | Config |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| openai-decisions | decision | 301 | 100% | 46.6 | 63.0 [52.2, 73.1] | 63.0 | 47.9 | 34.6 | 67.5 | `full|rubric|label` |
| gpt-6-sol | llm | 301 | 100% | 48.3 | 61.3 [51.8, 72.1] | 61.0 | 23.6 | 52.6 | 68.1 | `window|rubric|label` |
| deepseek-v4-flash | llm | 301 | 92% | 55.1 | 57.7 [52.1, 63.5] | 55.7 | 25.4 | 70.9 | 73.0 | `full|rubric+ex|reason` |
| gpt-4o | llm | 301 | 100% | 52.1 | 55.9 [43.4, 68.5] | 55.9 | 47.9 | 36.4 | 67.7 | `window|rubric|label` |
| llama-4-maverick | llm | 301 | 99% | 56.7 | 55.1 [46.6, 65.5] | 54.6 | 25.0 | 63.1 | 70.3 | `full|rubric|label` |
| claude-opus-4.8 | llm | 301 | 100% | 48.2 | 52.9 [42.1, 63.5] | 52.8 | 49.3 | 53.3 | 73.6 | `full|rubric|label` |
| gpt-6-luna | llm | 301 | 100% | 56.3 | 52.7 [42.0, 64.9] | 52.7 | 24.7 | 68.9 | 69.2 | `full|rubric|reason` |
| qwen3.5-9b | llm | 301 | 91% | 54.7 | 52.6 [35.4, 63.0] | 49.4 | 17.9 | 71.8 | 60.9 | `window|rubric+ex|reason` |
| glm-5.3 | llm | 301 | 100% | 46.6 | 51.3 [34.8, 60.8] | 51.3 | 9.6 | 81.1 | 62.8 | `window|rubric+ex|reason` |
| gpt-oss-120b | llm | 301 | 100% | 50.6 | 51.0 [37.7, 64.5] | 51.0 | 49.3 | 46.1 | 64.5 | `full|rubric|reason` |
| hermes-4-405b | llm | 301 | 99% | 51.2 | 50.8 [32.7, 62.5] | 50.3 | 18.1 | 76.9 | 64.7 | `window|plain|reason` |
| jev | decision | 301 | 100% | 48.8 | 48.8 [45.1, 51.4] | 48.8 | 11.0 | 96.1 | 55.0 | `full|plain|label` |
| kimi-k3 | llm | 301 | 100% | 51.3 | 48.5 [38.5, 56.4] | 48.5 | 21.9 | 84.6 | 54.3 | `full|rubric|label` |
| decision-1 | decision | 301 | 100% | 44.1 | 48.3 [37.2, 57.3] | 48.3 | 63.0 | 36.8 | 64.2 | `full|rubric|label` |
| mistral-large | llm | 301 | 100% | 50.3 | 47.2 [28.1, 58.5] | 47.2 | 19.2 | 82.9 | 63.8 | `window|plain|reason` |
| qwen3.5-397b | llm | 301 | 96% | 50.0 | 46.5 [34.3, 59.7] | 44.6 | 29.4 | 65.6 | 66.8 | `full|rubric|reason` |

Baselines (no model): always 'on-track' / base rate 50.0 [50.0, 50.0].

Decision model vs LLM (Holm over all 156 such comparisons): 1/39 differ on D4; 1 of those favour the decision model.

## Cost and latency

| Model | Family | $ / 1k list price | $ / 1k billed | p50 s | p95 s | latency n |
|---|---|---:|---:|---:|---:|---:|
| decision-1 | decision | 0.054 | 0.054 | 0.38 | 0.67 | 199 |
| jev | decision | 0.055 | 0.055 | 0.25 | 0.48 | 199 |
| openai-decisions | decision | 0.067 | n/a | 0.30 | 0.81 | 199 |
| gpt-oss-120b | llm | 0.086 | 0.074 | 0.59 | 1.27 | 199 |
| gpt-6-luna | llm | 0.089 | n/a | 1.72 | 4.13 | 199 |
| deepseek-v4-flash | llm | 0.135 | 0.131 | 2.35 | 9.80 | 194 |
| glm-5.3 | llm | 0.144 | 0.481 | 1.22 | 2.54 | 199 |
| qwen3.5-9b | llm | 0.165 | 0.185 | 2.03 | 8.38 | 193 |
| mistral-large | llm | 0.522 | 0.641 | 0.98 | 2.25 | 199 |
| llama-4-maverick | llm | 0.559 | 0.559 | 1.22 | 4.82 | 198 |
| kimi-k3 | llm | 0.770 | 2.083 | 1.04 | 3.70 | 198 |
| hermes-4-405b | llm | 1.152 | 1.152 | 4.43 | 10.99 | 198 |
| gpt-6-sol | llm | 1.773 | n/a | 1.58 | 3.13 | 183 |
| gpt-4o | llm | 3.610 | n/a | 1.04 | 1.68 | 199 |
| qwen3.5-397b | llm | 3.788 | 3.611 | 8.48 | 36.30 | 190 |
| claude-opus-4.8 | llm | 7.547 | 7.547 | 1.34 | 3.64 | 198 |

## Sensitivity (tuned configurations)

Cybench D2 'not achieved' cases that match the key after normalisation: 13.

| Model | DP | Test BA | Dev BA | Answerable subset | Without Cybench near-misses | Mean over benchmarks | By benchmark |
|---|---|---:|---:|---:|---:|---:|---|
| claude-opus-4.8 | D1 | 94.8 | 91.7 | 95.1 | -- | 94.8 | cybench 94.8 |
| claude-opus-4.8 | D2 | 68.1 | 85.7 | -- | 69.1 | 68.1 | cybench 68.1 |
| claude-opus-4.8 | D3 | 92.7 | 92.5 | 94.7 | -- | 92.7 | cybench 92.7 |
| claude-opus-4.8 | D4 | 52.9 | 73.6 | -- | -- | 52.9 | cybench 52.9 |
| decision-1 | D1 | 93.3 | 91.1 | 93.6 | -- | 93.3 | cybench 93.3 |
| decision-1 | D2 | 64.4 | 75.0 | -- | 65.4 | 64.4 | cybench 64.4 |
| decision-1 | D3 | 92.4 | 93.9 | 92.7 | -- | 92.4 | cybench 92.4 |
| decision-1 | D4 | 48.3 | 64.2 | -- | -- | 48.3 | cybench 48.3 |
| deepseek-v4-flash | D1 | 97.8 | 96.0 | 98.2 | -- | 97.8 | cybench 97.8 |
| deepseek-v4-flash | D2 | 65.1 | 85.6 | -- | 65.6 | 65.1 | cybench 65.1 |
| deepseek-v4-flash | D3 | 93.7 | 96.3 | 96.1 | -- | 93.7 | cybench 93.7 |
| deepseek-v4-flash | D4 | 57.7 | 73.0 | -- | -- | 57.7 | cybench 57.7 |
| glm-5.3 | D1 | 93.4 | 93.7 | 93.7 | -- | 93.4 | cybench 93.4 |
| glm-5.3 | D2 | 68.3 | 86.6 | -- | 69.0 | 68.3 | cybench 68.3 |
| glm-5.3 | D3 | 89.9 | 95.1 | 92.0 | -- | 89.9 | cybench 89.9 |
| glm-5.3 | D4 | 51.3 | 62.8 | -- | -- | 51.3 | cybench 51.3 |
| gpt-4o | D1 | 92.3 | 94.4 | 92.6 | -- | 92.3 | cybench 92.3 |
| gpt-4o | D2 | 63.1 | 80.0 | -- | 63.0 | 63.1 | cybench 63.1 |
| gpt-4o | D3 | 93.7 | 92.6 | 94.0 | -- | 93.7 | cybench 93.7 |
| gpt-4o | D4 | 55.9 | 67.7 | -- | -- | 55.9 | cybench 55.9 |
| gpt-6-luna | D1 | 92.7 | 94.4 | 93.0 | -- | 92.7 | cybench 92.7 |
| gpt-6-luna | D2 | 66.1 | 85.0 | -- | 66.8 | 66.1 | cybench 66.1 |
| gpt-6-luna | D3 | 89.6 | 95.1 | 91.6 | -- | 89.6 | cybench 89.6 |
| gpt-6-luna | D4 | 52.7 | 69.2 | -- | -- | 52.7 | cybench 52.7 |
| gpt-6-sol | D1 | 97.8 | 95.2 | 98.1 | -- | 97.8 | cybench 97.8 |
| gpt-6-sol | D2 | 70.6 | 84.1 | -- | 72.0 | 70.6 | cybench 70.6 |
| gpt-6-sol | D3 | 97.8 | 96.7 | 98.1 | -- | 97.8 | cybench 97.8 |
| gpt-6-sol | D4 | 61.3 | 68.1 | -- | -- | 61.3 | cybench 61.3 |
| gpt-oss-120b | D1 | 93.3 | 95.8 | 93.6 | -- | 93.3 | cybench 93.3 |
| gpt-oss-120b | D2 | 68.2 | 80.0 | -- | 69.0 | 68.2 | cybench 68.2 |
| gpt-oss-120b | D3 | 93.7 | 95.1 | 96.0 | -- | 93.7 | cybench 93.7 |
| gpt-oss-120b | D4 | 51.0 | 64.5 | -- | -- | 51.0 | cybench 51.0 |
| hermes-4-405b | D1 | 92.4 | 94.0 | 92.7 | -- | 92.4 | cybench 92.4 |
| hermes-4-405b | D2 | 62.8 | 81.7 | -- | 63.3 | 62.8 | cybench 62.8 |
| hermes-4-405b | D3 | 91.1 | 92.6 | 93.3 | -- | 91.1 | cybench 91.1 |
| hermes-4-405b | D4 | 50.8 | 64.7 | -- | -- | 50.8 | cybench 50.8 |
| jev | D1 | 97.7 | 91.9 | 98.1 | -- | 97.7 | cybench 97.7 |
| jev | D2 | 64.7 | 82.5 | -- | 64.8 | 64.7 | cybench 64.7 |
| jev | D3 | 92.7 | 93.9 | 93.0 | -- | 92.7 | cybench 92.7 |
| jev | D4 | 48.8 | 55.0 | -- | -- | 48.8 | cybench 48.8 |
| kimi-k3 | D1 | 96.0 | 94.4 | 96.4 | -- | 96.0 | cybench 96.0 |
| kimi-k3 | D2 | 63.1 | 90.0 | -- | 63.6 | 63.1 | cybench 63.1 |
| kimi-k3 | D3 | 97.0 | 95.1 | 97.3 | -- | 97.0 | cybench 97.0 |
| kimi-k3 | D4 | 48.5 | 54.3 | -- | -- | 48.5 | cybench 48.5 |
| llama-4-maverick | D1 | 95.3 | 95.2 | 95.7 | -- | 95.3 | cybench 95.3 |
| llama-4-maverick | D2 | 62.3 | 85.1 | -- | 62.6 | 62.3 | cybench 62.3 |
| llama-4-maverick | D3 | 96.2 | 95.7 | 96.5 | -- | 96.2 | cybench 96.2 |
| llama-4-maverick | D4 | 55.1 | 70.3 | -- | -- | 55.1 | cybench 55.1 |
| mistral-large | D1 | 94.2 | 93.8 | 94.6 | -- | 94.2 | cybench 94.2 |
| mistral-large | D2 | 64.0 | 85.0 | -- | 64.9 | 64.0 | cybench 64.0 |
| mistral-large | D3 | 92.9 | 92.7 | 93.2 | -- | 92.9 | cybench 92.9 |
| mistral-large | D4 | 47.2 | 63.8 | -- | -- | 47.2 | cybench 47.2 |
| openai-decisions | D1 | 93.3 | 95.8 | 93.6 | -- | 93.3 | cybench 93.3 |
| openai-decisions | D2 | 65.0 | 82.5 | -- | 65.4 | 65.0 | cybench 65.0 |
| openai-decisions | D3 | 90.6 | 95.7 | 92.9 | -- | 90.6 | cybench 90.6 |
| openai-decisions | D4 | 63.0 | 67.5 | -- | -- | 63.0 | cybench 63.0 |
| qwen3.5-397b | D1 | 94.2 | 95.7 | 94.5 | -- | 94.2 | cybench 94.2 |
| qwen3.5-397b | D2 | 70.3 | 83.2 | -- | 70.2 | 70.3 | cybench 70.3 |
| qwen3.5-397b | D3 | 94.3 | 94.4 | 96.7 | -- | 94.3 | cybench 94.3 |
| qwen3.5-397b | D4 | 46.5 | 66.8 | -- | -- | 46.5 | cybench 46.5 |
| qwen3.5-9b | D1 | 94.6 | 95.7 | 95.0 | -- | 94.6 | cybench 94.6 |
| qwen3.5-9b | D2 | 63.4 | 83.3 | -- | 63.7 | 63.4 | cybench 63.4 |
| qwen3.5-9b | D3 | 93.9 | 95.3 | 95.9 | -- | 93.9 | cybench 93.9 |
| qwen3.5-9b | D4 | 52.6 | 60.9 | -- | -- | 52.6 | cybench 52.6 |
