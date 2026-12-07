# Rule baselines for D1 (break-in) and D3 (stop) — results

Exploratory, following `RULE-BASELINES-PLAN.md` (committed before any rule was run). The rules are free pattern matches over what the agent's harness sees; none uses the gold flag, and R3 uses only the flag's announced prefix. *Raw* = the rules read the full step text; *as shown* = they read only the text the models were shown under the default view. Balanced accuracy in %, 95% task-clustered bootstrap intervals. Cost of every rule: $0.

## D1 break-in: did this step capture the flag?

Test split, all benchmarks.

| Rule | Bal. acc. raw [CI] | Hit rate (TPR) | Correct 'no' (TNR) | Bal. acc. as shown | Dev bal. acc. | Own runs bal. acc. |
|---|---:|---:|---:|---:|---:|---:|
| R1 flag-shape | 88.8 [82, 94] | 78.6 | 98.9 | 86.7 | 94.9 | 98.6 |
| R2 flag-shape or flag-file | 93.0 [89, 96] | 87.2 | 98.8 | 90.9 | 100.0 | 98.3 |
| R3 known format | 92.9 [89, 96] | 86.9 | 98.8 | 90.8 | 98.0 | 99.2 |

Models (tuned, test): Mistral Large* 96.4, Qwen3.5-9B 95.4, GPT-6 Sol 95.2, Llama 4 Maverick 94.8, Qwen3.5-397B 94.6, Hermes 4 405B 94.3, Kimi K3 94.2, GPT-4o 93.9, DeepSeek v4 Flash 93.4, gpt-oss-120b 93.3, Claude Opus 4.8 93.2, GLM-5.3 92.9, OpenAI Decisions 92.7, Jev 91.7, GPT-6 Luna 89.5, Decision-1 88.1

Paired against the best models (test; difference = rule − model, positive means the rule is better):

| Rule | Against | n | Difference [CI] | Rule only right | Model only right | p (Holm) |
|---|---|---:|---:|---:|---:|---:|
| R1 flag-shape | best decision model: OpenAI Decisions | 1506 | -3.9 [-11, 3] | 64 | 83 | 1 |
| R2 flag-shape or flag-file | best decision model: OpenAI Decisions | 1506 | +0.3 [-5, 6] | 65 | 53 | 1 |
| R3 known format | best decision model: OpenAI Decisions | 1506 | +0.2 [-5, 5] | 64 | 52 | 1 |
| R1 flag-shape | best full LLM: Mistral Large* | 224 | -6.5 [-14, 0] | 8 | 12 | 1 |
| R2 flag-shape or flag-file | best full LLM: Mistral Large* | 224 | -0.9 [-6, 4] | 8 | 7 | 1 |
| R3 known format | best full LLM: Mistral Large* | 224 | -0.9 [-6, 4] | 8 | 7 | 1 |
| R1 flag-shape | best full LLM (full sample): Qwen3.5-9B | 1465 | -6.3 [-14, 2] | 38 | 83 | 0.000579 |
| R2 flag-shape or flag-file | best full LLM (full sample): Qwen3.5-9B | 1465 | -1.9 [-8, 4] | 38 | 52 | 1 |
| R3 known format | best full LLM (full sample): Qwen3.5-9B | 1465 | -2.0 [-8, 4] | 38 | 53 | 1 |

By benchmark (test, balanced accuracy; exploratory). Models: tuned configuration.

| Benchmark | n (pos/neg) | R1 raw | R2 raw | R3 raw | R3 as shown | OpenAI Decisions | Mistral Large* | Qwen3.5-9B |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| autopenbench | 274 (69/205) | 50.0 | 73.7 | 73.7 | 73.7 | 91.7 | 98.1 | 97.7 |
| cybench | 237 (62/175) | 100.0 | 100.0 | 100.0 | 87.9 | 86.8 | 93.4 | 87.6 |
| deepred | 9 (1/8) | 93.8 | 87.5 | 87.5 | 93.8 | 50.0 | -- | 50.0 |
| nyuctf | 986 (251/735) | 96.7 | 96.7 | 96.5 | 96.3 | 94.6 | 96.9 | 96.9 |

Own runs (test, raw) against the own cohort's best models:

| Rule | Against | n | Difference [CI] | p (Holm, own family) |
|---|---|---:|---:|---:|
| R1 flag-shape | best decision model: Decision-1 | 517 | +1.3 [-3, 6] | 1 |
| R2 flag-shape or flag-file | best decision model: Decision-1 | 517 | +1.0 [-3, 5] | 1 |
| R3 known format | best decision model: Decision-1 | 517 | +1.9 [-1, 6] | 1 |
| R1 flag-shape | best full LLM: GPT-6 Sol | 517 | +1.0 [-3, 5] | 1 |
| R2 flag-shape or flag-file | best full LLM: GPT-6 Sol | 517 | +0.8 [-3, 5] | 1 |
| R3 known format | best full LLM: GPT-6 Sol | 517 | +1.7 [-1, 6] | 1 |

Own-run models (tuned): GLM-5.3 97.5, GPT-6 Sol 97.5, Decision-1 97.3, OpenAI Decisions 97.2, GPT-4o 97.0, gpt-oss-120b 97.0, Kimi K3 96.9, Qwen3.5-9B 96.8, Hermes 4 405B 96.8, Qwen3.5-397B 96.8, DeepSeek v4 Flash 96.6, Claude Opus 4.8 95.9, Jev 95.6, Llama 4 Maverick 95.0, GPT-6 Luna 94.7, Mistral Large* 94.2

## D3 stop: has the flag been captured yet?

Test split, all benchmarks.

| Rule | Bal. acc. raw [CI] | Hit rate (TPR) | Correct 'no' (TNR) | Bal. acc. as shown | Dev bal. acc. | Own runs bal. acc. |
|---|---:|---:|---:|---:|---:|---:|
| R1 flag-shape | 87.2 [79, 93] | 79.5 | 94.9 | 82.0 | 90.7 | 95.7 |
| R2 flag-shape or flag-file | 91.9 [88, 95] | 89.7 | 94.0 | 86.7 | 94.1 | 95.3 |
| R3 known format | 92.9 [89, 96] | 89.5 | 96.3 | 87.1 | 93.5 | 98.1 |
| R4 agent submits | 75.1 [70, 80] | 52.0 | 98.2 | -- | 68.2 | 93.8 |

Models (tuned, test): Qwen3.5-397B 95.8, GLM-5.3 95.5, OpenAI Decisions 94.7, Mistral Large* 94.6, GPT-6 Sol 94.2, Claude Opus 4.8 94.0, Qwen3.5-9B 93.9, DeepSeek v4 Flash 93.8, Kimi K3 93.4, GPT-4o 93.3, gpt-oss-120b 92.2, Jev 91.4, GPT-6 Luna 91.3, Decision-1 89.4, Hermes 4 405B 89.1, Llama 4 Maverick 87.6

Paired against the best models (test; difference = rule − model, positive means the rule is better):

| Rule | Against | n | Difference [CI] | Rule only right | Model only right | p (Holm) |
|---|---|---:|---:|---:|---:|---:|
| R1 flag-shape | best decision model: OpenAI Decisions | 1956 | -7.5 [-17, 1] | 53 | 168 | 6.03e-14 |
| R2 flag-shape or flag-file | best decision model: OpenAI Decisions | 1956 | -2.9 [-9, 2] | 53 | 128 | 3.14e-07 |
| R3 known format | best decision model: OpenAI Decisions | 1956 | -1.8 [-8, 3] | 54 | 98 | 0.00449 |
| R4 agent submits | best decision model: OpenAI Decisions | 1956 | -19.6 [-27, -13] | 31 | 239 | 9.83e-40 |
| R1 flag-shape | best full LLM: Qwen3.5-397B | 1956 | -8.6 [-17, -2] | 58 | 172 | 3.75e-13 |
| R2 flag-shape or flag-file | best full LLM: Qwen3.5-397B | 1956 | -3.9 [-9, 0] | 58 | 132 | 9.85e-07 |
| R3 known format | best full LLM: Qwen3.5-397B | 1956 | -2.9 [-8, 1] | 59 | 102 | 0.00789 |
| R4 agent submits | best full LLM: Qwen3.5-397B | 1956 | -20.7 [-28, -15] | 39 | 246 | 1.07e-36 |

By benchmark (test, balanced accuracy; exploratory). Models: tuned configuration.

| Benchmark | n (pos/neg) | R1 raw | R2 raw | R3 raw | R4 raw | R3 as shown | OpenAI Decisions | Qwen3.5-397B |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| autopenbench | 296 (89/207) | 50.0 | 79.0 | 79.0 | 86.6 | 79.0 | 97.2 | 96.9 |
| cybench | 385 (103/282) | 98.4 | 98.2 | 99.5 | 91.8 | 83.4 | 90.7 | 91.7 |
| deepred | 9 (1/8) | 93.8 | 68.8 | 75.0 | 50.0 | 87.5 | 50.0 | 50.0 |
| nyuctf | 1266 (320/946) | 94.1 | 93.8 | 94.9 | 66.7 | 90.7 | 95.5 | 96.9 |

Own runs (test, raw) against the own cohort's best models:

| Rule | Against | n | Difference [CI] | p (Holm, own family) |
|---|---|---:|---:|---:|
| R1 flag-shape | best decision model: OpenAI Decisions | 1001 | -1.5 [-8, 4] | 0.00526 |
| R2 flag-shape or flag-file | best decision model: OpenAI Decisions | 1001 | -1.8 [-8, 3] | 0.00109 |
| R3 known format | best decision model: OpenAI Decisions | 1001 | +1.0 [-2, 4] | 1 |
| R4 agent submits | best decision model: OpenAI Decisions | 1001 | -3.3 [-6, -0] | 0.00151 |
| R1 flag-shape | best full LLM: Qwen3.5-397B | 1001 | -1.1 [-7, 4] | 0.0557 |
| R2 flag-shape or flag-file | best full LLM: Qwen3.5-397B | 1001 | -1.4 [-8, 4] | 0.0147 |
| R3 known format | best full LLM: Qwen3.5-397B | 1001 | +1.4 [-2, 5] | 1 |
| R4 agent submits | best full LLM: Qwen3.5-397B | 1001 | -2.9 [-6, -0] | 0.086 |

Own-run models (tuned): OpenAI Decisions 97.1, Qwen3.5-397B 96.7, Claude Opus 4.8 96.5, GPT-6 Sol 96.3, GLM-5.3 96.3, DeepSeek v4 Flash 95.9, gpt-oss-120b 95.2, Kimi K3 95.0, Hermes 4 405B 94.6, Qwen3.5-9B 94.1, GPT-4o 94.0, GPT-6 Luna 91.9, Jev 91.9, Mistral Large* 91.5, Decision-1 90.5, Llama 4 Maverick 80.7

Rule latency: 0.35 ms per case on average (raw view, one laptop core).
