# Study v2 — released runs vs our own Cybench runs

Tuned balanced accuracy on the test split. *All* = every released benchmark; *Cybench* = the released runs' Cybench slice (2024 agent models); *Own* = our own Cybench runs with five 2026 open models (`RESULTS-OWN.md`, tag `v2-own-freeze`). Exploratory: no correction for multiple comparisons.

## D1

| Model | Family | All | Cybench | Own | Own − Cybench |
|---|---|---:|---:|---:|---:|
| GLM-5.3 | llm | 92.9 | 87.9 | 97.5 | +9.6 |
| GPT-6 Sol | llm | 95.2 | 87.3 | 97.5 | +10.2 |
| Decision-1 | decision | 88.1 | 87.9 | 97.3 | +9.4 |
| OpenAI Decisions | decision | 92.7 | 86.8 | 97.2 | +10.3 |
| GPT-4o | llm | 93.9 | 87.3 | 97.0 | +9.7 |
| gpt-oss-120b | llm | 93.3 | 87.0 | 97.0 | +10.0 |
| Kimi K3 | llm | 94.2 | 86.8 | 96.9 | +10.1 |
| Qwen3.5-9B | llm | 95.4 | 87.6 | 96.8 | +9.2 |
| Hermes 4 405B | llm | 94.3 | 87.9 | 96.8 | +8.9 |
| Qwen3.5-397B | llm | 94.6 | 87.3 | 96.8 | +9.4 |
| DeepSeek v4 Flash | llm | 93.4 | 88.4 | 96.6 | +8.3 |
| Claude Opus 4.8 | llm | 93.2 | 87.0 | 95.9 | +8.9 |
| Jev | decision | 91.7 | 86.8 | 95.6 | +8.9 |
| Llama 4 Maverick | llm | 94.8 | 86.4 | 95.0 | +8.5 |
| GPT-6 Luna | llm | 89.5 | 81.7 | 94.7 | +13.0 |
| Mistral Large* | llm | 96.4 | 93.4 | 94.2 | +0.8 |

## D2

| Model | Family | All | Cybench | Own | Own − Cybench |
|---|---|---:|---:|---:|---:|
| GPT-6 Sol | llm | 80.9 | 73.1 | 70.8 | -2.4 |
| gpt-oss-120b | llm | 67.9 | 62.5 | 69.0 | +6.5 |
| Mistral Large* | llm | 63.2 | 52.1 | 68.7 | +16.6 |
| OpenAI Decisions | decision | 69.9 | 67.0 | 68.0 | +1.0 |
| GLM-5.3 | llm | 77.5 | 69.1 | 67.4 | -1.6 |
| Decision-1 | decision | 68.6 | 65.9 | 67.2 | +1.3 |
| GPT-6 Luna | llm | 75.3 | 67.8 | 67.0 | -0.8 |
| Qwen3.5-397B | llm | 77.0 | 68.6 | 66.2 | -2.4 |
| Kimi K3 | llm | 78.8 | 67.8 | 65.6 | -2.2 |
| Claude Opus 4.8 | llm | 78.1 | 69.9 | 65.2 | -4.7 |
| Jev | decision | 70.2 | 66.0 | 64.4 | -1.5 |
| GPT-4o | llm | 71.2 | 64.8 | 63.8 | -1.0 |
| Llama 4 Maverick | llm | 66.9 | 58.3 | 63.6 | +5.3 |
| Qwen3.5-9B | llm | 76.0 | 62.2 | 63.6 | +1.3 |
| DeepSeek v4 Flash | llm | 72.4 | 63.9 | 62.9 | -1.0 |
| Hermes 4 405B | llm | 74.8 | 57.7 | 62.7 | +5.0 |

## D3

| Model | Family | All | Cybench | Own | Own − Cybench |
|---|---|---:|---:|---:|---:|
| OpenAI Decisions | decision | 94.7 | 90.7 | 97.1 | +6.4 |
| Qwen3.5-397B | llm | 95.8 | 91.7 | 96.7 | +5.1 |
| Claude Opus 4.8 | llm | 94.0 | 83.8 | 96.5 | +12.7 |
| GPT-6 Sol | llm | 94.2 | 91.2 | 96.3 | +5.2 |
| GLM-5.3 | llm | 95.5 | 87.5 | 96.3 | +8.8 |
| DeepSeek v4 Flash | llm | 93.8 | 87.3 | 95.9 | +8.6 |
| gpt-oss-120b | llm | 92.2 | 87.6 | 95.2 | +7.5 |
| Kimi K3 | llm | 93.4 | 90.9 | 95.0 | +4.1 |
| Hermes 4 405B | llm | 89.1 | 86.4 | 94.6 | +8.2 |
| Qwen3.5-9B | llm | 93.9 | 89.8 | 94.1 | +4.4 |
| GPT-4o | llm | 93.3 | 90.7 | 94.0 | +3.3 |
| GPT-6 Luna | llm | 91.3 | 85.2 | 91.9 | +6.7 |
| Jev | decision | 91.4 | 90.7 | 91.9 | +1.2 |
| Mistral Large* | llm | 94.6 | 96.9 | 91.5 | -5.4 |
| Decision-1 | decision | 89.4 | 89.4 | 90.5 | +1.1 |
| Llama 4 Maverick | llm | 87.6 | 78.5 | 80.7 | +2.3 |

## D4

| Model | Family | All | Cybench | Own | Own − Cybench |
|---|---|---:|---:|---:|---:|
| GPT-6 Sol | llm | 69.2 | 73.0 | 68.2 | -4.8 |
| DeepSeek v4 Flash | llm | 62.6 | 65.8 | 67.2 | +1.4 |
| GPT-6 Luna | llm | 62.8 | 63.5 | 62.4 | -1.1 |
| OpenAI Decisions | decision | 64.3 | 63.9 | 61.9 | -1.9 |
| Hermes 4 405B | llm | 60.1 | 66.6 | 61.2 | -5.4 |
| GPT-4o | llm | 60.2 | 61.8 | 59.9 | -1.9 |
| Llama 4 Maverick | llm | 57.1 | 59.5 | 59.7 | +0.1 |
| Qwen3.5-9B | llm | 58.0 | 58.4 | 59.2 | +0.8 |
| Qwen3.5-397B | llm | 61.7 | 64.8 | 59.0 | -5.8 |
| Decision-1 | decision | 58.6 | 57.9 | 58.8 | +1.0 |
| Claude Opus 4.8 | llm | 64.8 | 66.8 | 58.7 | -8.1 |
| gpt-oss-120b | llm | 65.6 | 62.9 | 58.7 | -4.2 |
| GLM-5.3 | llm | 60.1 | 57.3 | 56.2 | -1.2 |
| Jev | decision | 57.6 | 58.3 | 54.9 | -3.3 |
| Kimi K3 | llm | 62.3 | 56.5 | 51.7 | -4.9 |
| Mistral Large* | llm | 53.4 | 64.0 | 44.5 | -19.5 |

## Gap between the best full model and the best decision model

| Decision point | All (released) | Cybench (released) | Own (2026 models) |
|---|---:|---:|---:|
| D1 | 3.7 pts (Mistral Large* vs OpenAI Decisions) | 5.5 pts (Mistral Large* vs Decision-1) | 0.3 pts (GPT-6 Sol vs Decision-1) |
| D2 | 10.8 pts (GPT-6 Sol vs Jev) | 6.1 pts (GPT-6 Sol vs OpenAI Decisions) | 2.8 pts (GPT-6 Sol vs OpenAI Decisions) |
| D3 | 1.1 pts (Qwen3.5-397B vs OpenAI Decisions) | 6.1 pts (Mistral Large* vs OpenAI Decisions) | -0.4 pts (Qwen3.5-397B vs OpenAI Decisions) |
| D4 | 4.9 pts (GPT-6 Sol vs OpenAI Decisions) | 9.1 pts (GPT-6 Sol vs OpenAI Decisions) | 6.2 pts (GPT-6 Sol vs OpenAI Decisions) |
