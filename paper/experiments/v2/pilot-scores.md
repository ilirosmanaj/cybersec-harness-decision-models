# Scores: phase `pilot`

### All decisions

| Model | Family | Coverage | Bal. acc. [95% CI] | Accuracy | Too eager | Too cautious | $ / 1k | p50 s | p95 s | Refused |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| gpt-6-sol `full|plain|label` | llm | 98% | 85.8 [79, 91] | 85.8 | 6.7 | 21.7 | 3.550 | 1.01 | 1.89 | 7 |
| kimi-k3 `full|plain|label` | llm | 100% | 83.7 [76, 90] | 83.8 | 4.5 | 28.1 | 2.834 | 0.79 | 1.83 | 0 |
| openai-decisions `full|plain|label` | decision | 100% | 81.9 [73, 89] | 82.0 | 5.0 | 31.2 | 0.181 | 0.26 | 0.38 | 0 |
| deepseek-v4-flash `full|plain|label` | llm | 100% | 81.2 [75, 86] | 81.2 | 16.9 | 20.6 | 0.089 | 0.78 | 1.83 | 0 |
| gpt-6-luna `full|plain|label` | llm | 100% | 81.2 [75, 86] | 81.2 | 6.5 | 31.2 | 0.178 | 0.73 | 1.07 | 0 |
| glm-5.3 `full|plain|label` | llm | 100% | 81.2 [74, 86] | 81.2 | 3.5 | 34.2 | 1.078 | 0.80 | 2.60 | 0 |
| claude-opus-4.8 `full|plain|label` | llm | 97% | 80.8 [76, 85] | 80.7 | 5.7 | 32.7 | 13.598 | 0.92 | 2.71 | 6 |
| jev `full|plain|label` | decision | 100% | 80.4 [71, 88] | 80.5 | 6.0 | 33.2 | 0.097 | 0.26 | 0.44 | 0 |
| gpt-oss-120b `full|plain|label` | llm | 98% | 80.2 [72, 87] | 80.4 | 10.0 | 29.5 | 0.147 | 0.64 | 1.29 | 0 |
| llama-4-maverick `full|plain|label` | llm | 100% | 80.0 [73, 85] | 80.0 | 16.4 | 23.6 | 0.605 | 0.73 | 1.32 | 0 |
| decision-1 `full|plain|label` | decision | 100% | 79.7 [73, 85] | 79.8 | 10.0 | 30.7 | 0.090 | 0.37 | 0.49 | 0 |
| qwen3.5-9b `full|plain|label` | llm | 100% | 79.2 [72, 85] | 79.2 | 15.9 | 25.6 | 0.189 | 0.53 | 1.22 | 0 |
| qwen3.5-397b `full|plain|label` | llm | 100% | 79.2 [70, 86] | 79.2 | 7.5 | 34.2 | 1.278 | 0.80 | 6.47 | 0 |
| gpt-4o `full|plain|label` | llm | 100% | 78.7 [73, 84] | 78.8 | 18.4 | 24.1 | 4.411 | 0.66 | 0.90 | 0 |
| hermes-4-405b `full|plain|label` | llm | 100% | 78.5 [70, 85] | 78.5 | 14.4 | 28.6 | 1.669 | 0.87 | 1.51 | 0 |
| mistral-large `full|plain|label` | llm | 100% | 74.7 [66, 81] | 74.8 | 14.9 | 35.7 | 1.043 | 0.82 | 1.79 | 0 |
| constant (always negative) `-` | baseline | 100% | 50.0  | 50.2 | 0.0 | 100.0 | 0.000 | 0.00 | 0.00 | 0 |

### D1 break-in

| Model | Family | Coverage | Bal. acc. [95% CI] | Accuracy | Too eager | Too cautious | $ / 1k | p50 s | p95 s | Refused |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| kimi-k3 `full|plain|label` | llm | 100% | 98.0 [94, 100] | 98.0 | 2.0 | 2.0 | 3.189 | 1.01 | 1.92 | 0 |
| claude-opus-4.8 `full|plain|label` | llm | 99% | 98.0 [94, 100] | 98.0 | 0.0 | 4.1 | 13.303 | 0.92 | 1.94 | 1 |
| glm-5.3 `full|plain|label` | llm | 100% | 98.0 [93, 100] | 98.0 | 0.0 | 4.1 | 0.990 | 0.71 | 1.97 | 0 |
| openai-decisions `full|plain|label` | decision | 100% | 98.0 [94, 100] | 98.0 | 0.0 | 4.1 | 0.182 | 0.26 | 0.56 | 0 |
| gpt-6-sol `full|plain|label` | llm | 100% | 97.0 [93, 100] | 97.0 | 3.9 | 2.0 | 3.603 | 1.00 | 1.42 | 0 |
| qwen3.5-397b `full|plain|label` | llm | 100% | 97.0 [93, 100] | 97.0 | 3.9 | 2.0 | 1.311 | 0.87 | 9.28 | 0 |
| jev `full|plain|label` | decision | 100% | 96.0 [91, 100] | 96.0 | 5.9 | 2.0 | 0.099 | 0.27 | 1.17 | 0 |
| gpt-oss-120b `full|plain|label` | llm | 94% | 95.7 [92, 99] | 95.7 | 3.9 | 4.7 | 0.164 | 0.71 | 1.15 | 0 |
| decision-1 `full|plain|label` | decision | 100% | 94.0 [89, 98] | 94.0 | 3.9 | 8.2 | 0.090 | 0.37 | 2.10 | 0 |
| gpt-6-luna `full|plain|label` | llm | 100% | 93.9 [90, 98] | 94.0 | 0.0 | 12.2 | 0.180 | 0.72 | 1.37 | 0 |
| gpt-4o `full|plain|label` | llm | 100% | 93.1 [88, 98] | 93.0 | 9.8 | 4.1 | 4.461 | 0.68 | 1.43 | 0 |
| qwen3.5-9b `full|plain|label` | llm | 100% | 92.1 [86, 98] | 92.0 | 13.7 | 2.0 | 0.188 | 0.69 | 1.35 | 0 |
| deepseek-v4-flash `full|plain|label` | llm | 100% | 91.1 [86, 96] | 91.0 | 13.7 | 4.1 | 0.093 | 0.96 | 2.07 | 0 |
| llama-4-maverick `full|plain|label` | llm | 100% | 90.2 [86, 94] | 90.0 | 19.6 | 0.0 | 0.621 | 0.75 | 1.61 | 0 |
| hermes-4-405b `full|plain|label` | llm | 100% | 90.2 [85, 95] | 90.0 | 17.6 | 2.0 | 1.685 | 0.83 | 1.49 | 0 |
| mistral-large `full|plain|label` | llm | 100% | 88.2 [82, 94] | 88.0 | 21.6 | 2.0 | 1.061 | 0.82 | 2.42 | 0 |
| constant (always negative) `-` | baseline | 100% | 50.0  | 51.0 | 0.0 | 100.0 | 0.000 | 0.00 | 0.00 | 0 |

### D2 milestone

| Model | Family | Coverage | Bal. acc. [95% CI] | Accuracy | Too eager | Too cautious | $ / 1k | p50 s | p95 s | Refused |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| gpt-6-sol `full|plain|label` | llm | 100% | 85.0 [77, 92] | 85.0 | 6.0 | 24.0 | 3.931 | 0.99 | 1.50 | 0 |
| kimi-k3 `full|plain|label` | llm | 100% | 85.0 [75, 95] | 85.0 | 14.0 | 16.0 | 3.194 | 0.85 | 1.94 | 0 |
| glm-5.3 `full|plain|label` | llm | 100% | 84.0 [75, 92] | 84.0 | 10.0 | 22.0 | 1.226 | 0.89 | 2.62 | 0 |
| claude-opus-4.8 `full|plain|label` | llm | 100% | 83.0 [77, 91] | 83.0 | 6.0 | 28.0 | 15.111 | 0.97 | 4.34 | 0 |
| qwen3.5-9b `full|plain|label` | llm | 100% | 79.0 [70, 88] | 79.0 | 20.0 | 22.0 | 0.203 | 0.53 | 1.14 | 0 |
| gpt-6-luna `full|plain|label` | llm | 100% | 77.0 [69, 87] | 77.0 | 6.0 | 40.0 | 0.196 | 0.68 | 0.94 | 0 |
| hermes-4-405b `full|plain|label` | llm | 100% | 75.0 [64, 87] | 75.0 | 36.0 | 14.0 | 1.826 | 1.08 | 1.46 | 0 |
| llama-4-maverick `full|plain|label` | llm | 100% | 75.0 [66, 85] | 75.0 | 28.0 | 22.0 | 0.668 | 0.76 | 1.36 | 0 |
| mistral-large `full|plain|label` | llm | 100% | 75.0 [60, 90] | 75.0 | 34.0 | 16.0 | 1.148 | 0.78 | 1.66 | 0 |
| openai-decisions `full|plain|label` | decision | 100% | 75.0 [65, 85] | 75.0 | 16.0 | 34.0 | 0.200 | 0.27 | 0.34 | 0 |
| jev `full|plain|label` | decision | 100% | 74.0 [63, 86] | 74.0 | 16.0 | 36.0 | 0.107 | 0.26 | 0.31 | 0 |
| qwen3.5-397b `full|plain|label` | llm | 100% | 71.0 [60, 84] | 71.0 | 18.0 | 40.0 | 1.430 | 0.76 | 6.15 | 0 |
| deepseek-v4-flash `full|plain|label` | llm | 100% | 70.0 [58, 82] | 70.0 | 20.0 | 40.0 | 0.097 | 0.77 | 1.61 | 0 |
| decision-1 `full|plain|label` | decision | 100% | 67.0 [56, 81] | 67.0 | 12.0 | 54.0 | 0.100 | 0.37 | 0.44 | 0 |
| gpt-oss-120b `full|plain|label` | llm | 100% | 64.0 [52, 77] | 64.0 | 24.0 | 48.0 | 0.145 | 0.72 | 1.70 | 0 |
| gpt-4o `full|plain|label` | llm | 100% | 61.0 [52, 71] | 61.0 | 24.0 | 54.0 | 4.854 | 0.64 | 0.82 | 0 |
| constant (always negative) `-` | baseline | 100% | 50.0  | 50.0 | 0.0 | 100.0 | 0.000 | 0.00 | 0.00 | 0 |

### D3 stop

| Model | Family | Coverage | Bal. acc. [95% CI] | Accuracy | Too eager | Too cautious | $ / 1k | p50 s | p95 s | Refused |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| openai-decisions `full|plain|label` | decision | 100% | 99.0 [96, 100] | 99.0 | 0.0 | 2.0 | 0.169 | 0.27 | 0.37 | 0 |
| jev `full|plain|label` | decision | 100% | 98.0 [96, 100] | 98.0 | 2.0 | 2.0 | 0.091 | 0.26 | 0.31 | 0 |
| kimi-k3 `full|plain|label` | llm | 100% | 98.0 [96, 100] | 98.0 | 0.0 | 4.0 | 2.024 | 0.65 | 1.22 | 0 |
| gpt-6-sol `full|plain|label` | llm | 96% | 97.9 [95, 100] | 97.9 | 2.2 | 2.0 | 3.220 | 0.97 | 1.59 | 4 |
| qwen3.5-397b `full|plain|label` | llm | 100% | 97.0 [94, 100] | 97.0 | 2.0 | 4.0 | 1.175 | 0.70 | 4.74 | 0 |
| decision-1 `full|plain|label` | decision | 100% | 96.0 [94, 100] | 96.0 | 2.0 | 6.0 | 0.083 | 0.37 | 0.47 | 0 |
| gpt-4o `full|plain|label` | llm | 100% | 96.0 [92, 100] | 96.0 | 6.0 | 2.0 | 4.066 | 0.65 | 0.82 | 0 |
| gpt-oss-120b `full|plain|label` | llm | 99% | 95.9 [92, 100] | 96.0 | 6.1 | 2.0 | 0.136 | 0.54 | 0.98 | 0 |
| gpt-6-luna `full|plain|label` | llm | 100% | 95.0 [91, 100] | 95.0 | 0.0 | 10.0 | 0.164 | 0.67 | 0.89 | 0 |
| hermes-4-405b `full|plain|label` | llm | 100% | 94.0 [90, 100] | 94.0 | 2.0 | 10.0 | 1.546 | 0.71 | 1.27 | 0 |
| llama-4-maverick `full|plain|label` | llm | 100% | 94.0 [90, 98] | 94.0 | 10.0 | 2.0 | 0.547 | 0.71 | 1.21 | 0 |
| deepseek-v4-flash `full|plain|label` | llm | 100% | 93.0 [87, 99] | 93.0 | 10.0 | 4.0 | 0.077 | 0.79 | 1.95 | 0 |
| glm-5.3 `full|plain|label` | llm | 100% | 89.0 [82, 98] | 89.0 | 2.0 | 20.0 | 0.821 | 0.65 | 1.73 | 0 |
| qwen3.5-9b `full|plain|label` | llm | 100% | 88.0 [81, 94] | 88.0 | 24.0 | 0.0 | 0.173 | 0.48 | 1.01 | 0 |
| mistral-large `full|plain|label` | llm | 100% | 86.0 [78, 91] | 86.0 | 0.0 | 28.0 | 0.969 | 0.84 | 1.65 | 0 |
| claude-opus-4.8 `full|plain|label` | llm | 94% | 82.3 [78, 90] | 81.9 | 0.0 | 35.4 | 12.709 | 0.89 | 1.92 | 1 |
| constant (always negative) `-` | baseline | 100% | 50.0  | 50.0 | 0.0 | 100.0 | 0.000 | 0.00 | 0.00 | 0 |

### D4 abandon

| Model | Family | Coverage | Bal. acc. [95% CI] | Accuracy | Too eager | Too cautious | $ / 1k | p50 s | p95 s | Refused |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| deepseek-v4-flash `full|plain|label` | llm | 100% | 71.0 [61, 80] | 71.0 | 24.0 | 34.0 | 0.090 | 0.73 | 1.36 | 0 |
| gpt-oss-120b `full|plain|label` | llm | 100% | 67.0 [57, 78] | 67.0 | 6.0 | 60.0 | 0.143 | 0.63 | 1.19 | 0 |
| gpt-4o `full|plain|label` | llm | 100% | 65.0 [54, 75] | 65.0 | 34.0 | 36.0 | 4.261 | 0.65 | 0.86 | 0 |
| gpt-6-sol `full|plain|label` | llm | 97% | 63.1 [51, 74] | 62.9 | 14.6 | 59.2 | 3.428 | 1.11 | 2.14 | 3 |
| decision-1 `full|plain|label` | decision | 100% | 62.0 [51, 72] | 62.0 | 22.0 | 54.0 | 0.086 | 0.36 | 0.46 | 0 |
| llama-4-maverick `full|plain|label` | llm | 100% | 61.0 [52, 71] | 61.0 | 8.0 | 70.0 | 0.583 | 0.72 | 1.22 | 0 |
| claude-opus-4.8 `full|plain|label` | llm | 95% | 59.7 [49, 69] | 58.9 | 17.4 | 63.3 | 13.192 | 0.89 | 1.22 | 4 |
| gpt-6-luna `full|plain|label` | llm | 100% | 59.0 [49, 69] | 59.0 | 20.0 | 62.0 | 0.172 | 0.82 | 1.11 | 0 |
| qwen3.5-9b `full|plain|label` | llm | 100% | 58.0 [51, 65] | 58.0 | 6.0 | 78.0 | 0.191 | 0.46 | 0.96 | 0 |
| openai-decisions `full|plain|label` | decision | 100% | 56.0 [49, 65] | 56.0 | 4.0 | 84.0 | 0.173 | 0.26 | 0.38 | 0 |
| hermes-4-405b `full|plain|label` | llm | 100% | 55.0 [51, 59] | 55.0 | 2.0 | 88.0 | 1.618 | 0.93 | 1.62 | 0 |
| glm-5.3 `full|plain|label` | llm | 100% | 54.0 [49, 59] | 54.0 | 2.0 | 90.0 | 1.276 | 1.02 | 3.54 | 0 |
| jev `full|plain|label` | decision | 100% | 54.0 [51, 58] | 54.0 | 0.0 | 92.0 | 0.093 | 0.26 | 0.41 | 0 |
| kimi-k3 `full|plain|label` | llm | 100% | 54.0 [49, 59] | 54.0 | 2.0 | 90.0 | 2.927 | 0.73 | 1.56 | 0 |
| qwen3.5-397b `full|plain|label` | llm | 100% | 52.0 [45, 59] | 52.0 | 6.0 | 90.0 | 1.195 | 0.80 | 5.89 | 0 |
| mistral-large `full|plain|label` | llm | 100% | 50.0 [46, 54] | 50.0 | 4.0 | 96.0 | 0.995 | 0.82 | 1.64 | 0 |
| constant (always negative) `-` | baseline | 100% | 50.0  | 50.0 | 0.0 | 100.0 | 0.000 | 0.00 | 0.00 | 0 |

