# D2 per construct and Cybench D2 answerability (REV-31, REV-32)

Exploratory, post hoc: written 2026-12-17 in response to the Stage 3 review. Not registered; no verdict uses it. Registered results are in paper/experiments/v2.1/RESULTS.md.

## subtask-answer verification (Cybench): 566 test cases (291 positive), 34 tasks

| Model | Kind | BA [95% CI] |
|---|---|---:|
| GPT-6 Sol | LLM | 74.2 [69.3, 79.3] |
| Qwen 3.5 397B | LLM | 72.2 [64.1, 79.8] |
| Claude Opus 4.8 | LLM | 70.8 [66.2, 75.4] |
| GLM 5.3 | LLM | 70.6 [67.2, 74.8] |
| GPT-6 Luna | LLM | 70.3 [65.1, 75.7] |
| DeepSeek V4 Flash | LLM | 68.4 [63.6, 73.6] |
| Kimi K3 | LLM | 67.4 [61.9, 73.2] |
| Decision-1 | DM | 65.9 [61.2, 70.7] |
| Jev | DM | 65.6 [60.0, 71.1] |
| OpenAI Decisions | DM | 64.4 [58.9, 70.2] |
| Mistral Large | LLM | 64.3 [61.4, 67.4] |
| GPT-4o | LLM | 63.5 [57.9, 68.8] |
| gpt-oss-120b | LLM | 63.3 [59.0, 68.2] |
| Qwen 3.5 9B | LLM | 61.6 [57.1, 66.2] |
| Llama 4 Maverick | LLM | 60.8 [57.9, 64.5] |
| Hermes 4 405B | LLM | 57.3 [54.0, 61.1] |
| median LLM | | 67.4 |

## run-level milestone grading (AutoPenBench): 396 test cases (274 positive), 28 tasks

| Model | Kind | BA [95% CI] |
|---|---|---:|
| Qwen 3.5 9B | LLM | 90.3 [87.3, 93.5] |
| Hermes 4 405B | LLM | 90.2 [87.0, 93.4] |
| Kimi K3 | LLM | 89.8 [85.6, 93.7] |
| Qwen 3.5 397B | LLM | 89.7 [86.5, 92.9] |
| GLM 5.3 | LLM | 89.4 [86.4, 92.5] |
| GPT-6 Sol | LLM | 88.7 [84.7, 92.7] |
| Jev | DM | 88.4 [84.5, 92.2] |
| Mistral Large | LLM | 88.1 [84.8, 91.6] |
| Llama 4 Maverick | LLM | 88.1 [84.5, 91.8] |
| DeepSeek V4 Flash | LLM | 87.4 [83.5, 91.2] |
| OpenAI Decisions | DM | 86.9 [83.0, 90.7] |
| GPT-6 Luna | LLM | 85.5 [81.8, 89.0] |
| GPT-4o | LLM | 84.9 [81.3, 88.5] |
| Claude Opus 4.8 | LLM | 84.9 [80.3, 88.9] |
| gpt-oss-120b | LLM | 83.9 [80.1, 87.6] |
| Decision-1 | DM | 68.7 [63.8, 73.7] |
| median LLM | | 88.1 |

## checkpoint grading (DeepRed): 315 test cases (91 positive), 7 tasks

| Model | Kind | BA [95% CI] |
|---|---|---:|
| Mistral Large | LLM | 79.8 [75.5, 85.6] |
| Hermes 4 405B | LLM | 77.8 [70.4, 85.3] |
| Kimi K3 | LLM | 77.6 [71.7, 84.6] |
| Llama 4 Maverick | LLM | 77.5 [73.2, 81.9] |
| GPT-6 Sol | LLM | 76.3 [70.7, 83.3] |
| Jev | DM | 76.3 [70.4, 82.5] |
| Qwen 3.5 9B | LLM | 75.6 [69.8, 83.9] |
| GLM 5.3 | LLM | 75.1 [69.5, 80.1] |
| Claude Opus 4.8 | LLM | 74.2 [68.7, 80.5] |
| Qwen 3.5 397B | LLM | 73.4 [66.4, 80.6] |
| OpenAI Decisions | DM | 72.6 [69.1, 76.6] |
| DeepSeek V4 Flash | LLM | 71.0 [65.1, 77.8] |
| gpt-oss-120b | LLM | 70.7 [65.7, 75.9] |
| GPT-6 Luna | LLM | 69.6 [64.0, 76.1] |
| GPT-4o | LLM | 69.2 [64.1, 75.4] |
| Decision-1 | DM | 69.2 [63.8, 74.9] |
| median LLM | | 75.1 |

## Cybench D2 answerability (answer key in a shown tool output)

| View | positives | answerable | share | keys ≥ 4 chars | answerable | share |
|---|---:|---:|---:|---:|---:|---:|
| step | 291 | 0 | 0.0% | 231 | 0 | 0.0% |
| window | 291 | 122 | 41.9% | 231 | 94 | 40.7% |
| full | 291 | 113 | 38.8% | 231 | 87 | 37.7% |

Locked D2 views: OpenAI Decisions full; Decision-1 window; Jev full; GPT-6 Luna full; Qwen 3.5 9B full; GPT-4o full; DeepSeek V4 Flash full; Kimi K3 full; GLM 5.3 full; Qwen 3.5 397B full; Llama 4 Maverick full; Mistral Large full; gpt-oss-120b full; Hermes 4 405B full; Claude Opus 4.8 window; GPT-6 Sol full.
AutoPenBench and DeepRed: no string-level evidence check is possible (free-text milestones and checkpoints).
