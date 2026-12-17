# D4 without limit/budget/crash endings: stratified and case-weighted (REV-NEW-3, exploratory)

Exploratory, post hoc: written 2026-12-17 in response to the Stage 3' re-review (REV-NEW-3). Not registered; no verdict uses it.

Reduced D4 test set: 1039 cases (as in stage4/analyses/d4_endings.json; stratified values reproduce it).

| Model | Stratified BA [95% CI] | Case-weighted BA [95% CI] |
|---|---:|---:|
| gpt-oss-120b | 61.9 [53.6, 69.3] | 64.9 [60.4, 68.9] |
| GPT-6 Sol | 61.0 [52.7, 69.8] | 64.7 [60.4, 69.0] |
| OpenAI Decisions | 63.2 [57.9, 68.8] | 64.3 [60.1, 67.9] |
| GPT-6 Luna | 59.6 [54.1, 67.6] | 64.1 [59.9, 68.2] |
| Claude Opus 4.8 | 61.1 [54.6, 71.2] | 63.6 [58.9, 68.2] |
| GPT-4o | 58.4 [52.5, 70.3] | 62.2 [57.5, 66.6] |
| Qwen 3.5 397B | 60.9 [55.0, 70.2] | 62.2 [58.5, 66.2] |
| Llama 4 Maverick | 53.1 [47.1, 63.0] | 61.4 [56.8, 65.9] |
| Decision-1 | 53.3 [48.8, 65.3] | 61.1 [56.7, 65.9] |
| DeepSeek V4 Flash | 55.0 [47.9, 65.0] | 60.5 [56.0, 65.2] |
| Qwen 3.5 9B | 54.4 [48.2, 61.0] | 58.7 [55.0, 62.6] |
| Kimi K3 | 55.3 [50.1, 61.7] | 58.4 [54.8, 62.4] |
| Mistral Large | 54.6 [50.9, 59.2] | 58.4 [54.8, 62.2] |
| GLM 5.3 | 56.7 [50.6, 64.7] | 58.1 [54.5, 62.2] |
| Hermes 4 405B | 54.4 [48.6, 62.7] | 57.9 [53.9, 61.9] |
| Jev | 54.0 [50.7, 57.5] | 53.6 [51.8, 55.7] |

Stratified upper bounds above 70: claude-opus-4.8, gpt-4o, qwen3.5-397b.
Case-weighted upper bounds above 70: none; highest gpt-6-sol 69.0.
