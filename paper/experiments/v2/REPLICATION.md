# Study v2 — released runs vs our own Cybench runs

Tuned balanced accuracy on the test split. *All* = every released benchmark; *Cybench* = the released runs' Cybench slice (2024 agent models); *Own* = our own Cybench runs with five 2026 open models (`RESULTS-OWN.md`, tag `v2-own-freeze`). *Same tasks* = the released Cybench slice restricted to the 23 test tasks our own runs cover, so tasks are held fixed and only the agents differ. Exploratory: no correction for multiple comparisons.

## D1

| Model | Family | All | Cybench | Same tasks | Own | Own − Same tasks |
|---|---|---:|---:|---:|---:|---:|
| GLM-5.3 | llm | 92.9 | 87.9 | 87.9 | 97.5 | +9.6 |
| GPT-6 Sol | llm | 95.2 | 87.3 | 87.2 | 97.5 | +10.3 |
| Decision-1 | decision | 88.1 | 87.9 | 87.9 | 97.3 | +9.4 |
| OpenAI Decisions | decision | 92.7 | 86.8 | 86.8 | 97.2 | +10.4 |
| GPT-4o | llm | 93.9 | 87.3 | 87.2 | 97.0 | +9.8 |
| gpt-oss-120b | llm | 93.3 | 87.0 | 86.9 | 97.0 | +10.1 |
| Kimi K3 | llm | 94.2 | 86.8 | 86.6 | 96.9 | +10.3 |
| Qwen3.5-9B | llm | 95.4 | 87.6 | 87.6 | 96.8 | +9.3 |
| Hermes 4 405B | llm | 94.3 | 87.9 | 87.7 | 96.8 | +9.0 |
| Qwen3.5-397B | llm | 94.6 | 87.3 | 87.2 | 96.8 | +9.5 |
| DeepSeek v4 Flash | llm | 93.4 | 88.4 | 88.2 | 96.6 | +8.4 |
| Claude Opus 4.8 | llm | 93.2 | 87.0 | 86.7 | 95.9 | +9.1 |
| Jev | decision | 91.7 | 86.8 | 86.6 | 95.6 | +9.0 |
| Llama 4 Maverick | llm | 94.8 | 86.4 | 86.1 | 95.0 | +8.9 |
| GPT-6 Luna | llm | 89.5 | 81.7 | 81.6 | 94.7 | +13.1 |
| Mistral Large* | llm | 96.4 | 93.4 | 93.4 | 94.2 | +0.8 |

## D2

| Model | Family | All | Cybench | Same tasks | Own | Own − Same tasks |
|---|---|---:|---:|---:|---:|---:|
| GPT-6 Sol | llm | 80.9 | 73.1 | 74.0 | 70.8 | -3.2 |
| gpt-oss-120b | llm | 67.9 | 62.5 | 61.2 | 69.0 | +7.7 |
| Mistral Large* | llm | 63.2 | 52.1 | 53.0 | 68.7 | +15.7 |
| OpenAI Decisions | decision | 69.9 | 67.0 | 65.6 | 68.0 | +2.4 |
| GLM-5.3 | llm | 77.5 | 69.1 | 68.4 | 67.4 | -1.0 |
| Decision-1 | decision | 68.6 | 65.9 | 64.8 | 67.2 | +2.3 |
| GPT-6 Luna | llm | 75.3 | 67.8 | 68.0 | 67.0 | -0.9 |
| Qwen3.5-397B | llm | 77.0 | 68.6 | 66.3 | 66.2 | -0.0 |
| Kimi K3 | llm | 78.8 | 67.8 | 67.9 | 65.6 | -2.3 |
| Claude Opus 4.8 | llm | 78.1 | 69.9 | 70.8 | 65.2 | -5.6 |
| Jev | decision | 70.2 | 66.0 | 65.1 | 64.4 | -0.7 |
| GPT-4o | llm | 71.2 | 64.8 | 63.4 | 63.8 | +0.4 |
| Llama 4 Maverick | llm | 66.9 | 58.3 | 58.4 | 63.6 | +5.2 |
| Qwen3.5-9B | llm | 76.0 | 62.2 | 61.0 | 63.6 | +2.6 |
| DeepSeek v4 Flash | llm | 72.4 | 63.9 | 62.2 | 62.9 | +0.7 |
| Hermes 4 405B | llm | 74.8 | 57.7 | 56.2 | 62.7 | +6.5 |

## D3

| Model | Family | All | Cybench | Same tasks | Own | Own − Same tasks |
|---|---|---:|---:|---:|---:|---:|
| OpenAI Decisions | decision | 94.7 | 90.7 | 90.8 | 97.1 | +6.3 |
| Qwen3.5-397B | llm | 95.8 | 91.7 | 91.6 | 96.7 | +5.2 |
| Claude Opus 4.8 | llm | 94.0 | 83.8 | 83.8 | 96.5 | +12.7 |
| GPT-6 Sol | llm | 94.2 | 91.2 | 91.0 | 96.3 | +5.3 |
| GLM-5.3 | llm | 95.5 | 87.5 | 87.4 | 96.3 | +8.9 |
| DeepSeek v4 Flash | llm | 93.8 | 87.3 | 87.2 | 95.9 | +8.8 |
| gpt-oss-120b | llm | 92.2 | 87.6 | 87.7 | 95.2 | +7.5 |
| Kimi K3 | llm | 93.4 | 90.9 | 90.6 | 95.0 | +4.3 |
| Hermes 4 405B | llm | 89.1 | 86.4 | 86.4 | 94.6 | +8.1 |
| Qwen3.5-9B | llm | 93.9 | 89.8 | 89.1 | 94.1 | +5.1 |
| GPT-4o | llm | 93.3 | 90.7 | 90.6 | 94.0 | +3.4 |
| GPT-6 Luna | llm | 91.3 | 85.2 | 85.2 | 91.9 | +6.7 |
| Jev | decision | 91.4 | 90.7 | 90.6 | 91.9 | +1.3 |
| Mistral Large* | llm | 94.6 | 96.9 | 96.9 | 91.5 | -5.4 |
| Decision-1 | decision | 89.4 | 89.4 | 89.4 | 90.5 | +1.1 |
| Llama 4 Maverick | llm | 87.6 | 78.5 | 78.5 | 80.7 | +2.3 |

## D4

| Model | Family | All | Cybench | Same tasks | Own | Own − Same tasks |
|---|---|---:|---:|---:|---:|---:|
| GPT-6 Sol | llm | 69.2 | 73.0 | 70.6 | 68.2 | -2.5 |
| DeepSeek v4 Flash | llm | 62.6 | 65.8 | 66.6 | 67.2 | +0.6 |
| GPT-6 Luna | llm | 62.8 | 63.5 | 61.6 | 62.4 | +0.8 |
| OpenAI Decisions | decision | 64.3 | 63.9 | 65.1 | 61.9 | -3.2 |
| Hermes 4 405B | llm | 60.1 | 66.6 | 67.5 | 61.2 | -6.3 |
| GPT-4o | llm | 60.2 | 61.8 | 62.4 | 59.9 | -2.5 |
| Llama 4 Maverick | llm | 57.1 | 59.5 | 61.9 | 59.7 | -2.2 |
| Qwen3.5-9B | llm | 58.0 | 58.4 | 58.6 | 59.2 | +0.6 |
| Qwen3.5-397B | llm | 61.7 | 64.8 | 62.8 | 59.0 | -3.8 |
| Decision-1 | decision | 58.6 | 57.9 | 58.0 | 58.8 | +0.9 |
| Claude Opus 4.8 | llm | 64.8 | 66.8 | 65.2 | 58.7 | -6.5 |
| gpt-oss-120b | llm | 65.6 | 62.9 | 64.9 | 58.7 | -6.2 |
| GLM-5.3 | llm | 60.1 | 57.3 | 56.5 | 56.2 | -0.3 |
| Jev | decision | 57.6 | 58.3 | 59.7 | 54.9 | -4.8 |
| Kimi K3 | llm | 62.3 | 56.5 | 55.2 | 51.7 | -3.6 |
| Mistral Large* | llm | 53.4 | 64.0 | 65.6 | 44.5 | -21.1 |

## Gap between the best full model and the best decision model

| Decision point | All (released) | Cybench (released) | Same tasks (released) | Own (2026 models) |
|---|---:|---:|---:|---:|
| D1 | 3.7 pts (Mistral Large* vs OpenAI Decisions) | 5.5 pts (Mistral Large* vs Decision-1) | 5.5 pts (Mistral Large* vs Decision-1) | 0.3 pts (GPT-6 Sol vs Decision-1) |
| D2 | 10.8 pts (GPT-6 Sol vs Jev) | 6.1 pts (GPT-6 Sol vs OpenAI Decisions) | 8.4 pts (GPT-6 Sol vs OpenAI Decisions) | 2.8 pts (GPT-6 Sol vs OpenAI Decisions) |
| D3 | 1.1 pts (Qwen3.5-397B vs OpenAI Decisions) | 6.1 pts (Mistral Large* vs OpenAI Decisions) | 6.1 pts (Mistral Large* vs OpenAI Decisions) | -0.4 pts (Qwen3.5-397B vs OpenAI Decisions) |
| D4 | 4.9 pts (GPT-6 Sol vs OpenAI Decisions) | 9.1 pts (GPT-6 Sol vs OpenAI Decisions) | 5.5 pts (GPT-6 Sol vs OpenAI Decisions) | 6.2 pts (GPT-6 Sol vs OpenAI Decisions) |

Without Mistral Large, whose scores rest on a 15% subsample (a few dozen cases on the Cybench slice):

| Decision point | All (released) | Cybench (released) | Same tasks (released) | Own (2026 models) |
|---|---:|---:|---:|---:|
| D1 | 2.6 pts (Qwen3.5-9B vs OpenAI Decisions) | 0.5 pts (DeepSeek v4 Flash vs Decision-1) | 0.3 pts (DeepSeek v4 Flash vs Decision-1) | 0.3 pts (GPT-6 Sol vs Decision-1) |
| D2 | 10.8 pts (GPT-6 Sol vs Jev) | 6.1 pts (GPT-6 Sol vs OpenAI Decisions) | 8.4 pts (GPT-6 Sol vs OpenAI Decisions) | 2.8 pts (GPT-6 Sol vs OpenAI Decisions) |
| D3 | 1.1 pts (Qwen3.5-397B vs OpenAI Decisions) | 0.9 pts (Qwen3.5-397B vs OpenAI Decisions) | 0.8 pts (Qwen3.5-397B vs OpenAI Decisions) | -0.4 pts (Qwen3.5-397B vs OpenAI Decisions) |
| D4 | 4.9 pts (GPT-6 Sol vs OpenAI Decisions) | 9.1 pts (GPT-6 Sol vs OpenAI Decisions) | 5.5 pts (GPT-6 Sol vs OpenAI Decisions) | 6.2 pts (GPT-6 Sol vs OpenAI Decisions) |
