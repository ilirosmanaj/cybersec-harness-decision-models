# Refusals vs unparseable outputs per model and decision (REV-42)

Descriptive, post hoc: written 2026-12-17 in response to the Stage 3 review. Not registered; no verdict uses it. Registered results are in paper/experiments/v2.1/RESULTS.md.

Cells: refusals / unparseable (invalid label, cut by length, malformed) / transport failures after every retry, of n test cases.

| Model | D1 | D2 | D3 | D4 |
|---|---|---|---|---|
| OpenAI Decisions | 0 / 0 / 0 of 1348 | 0 / 0 / 0 of 1277 | 0 / 2 / 0 of 1878 | 0 / 0 / 0 of 2206 |
| Decision-1 | 0 / 0 / 0 of 1348 | 0 / 0 / 0 of 1277 | 0 / 0 / 0 of 1878 | 0 / 0 / 0 of 2206 |
| Jev | 0 / 0 / 0 of 1348 | 0 / 0 / 0 of 1277 | 0 / 0 / 0 of 1878 | 0 / 0 / 0 of 2206 |
| GPT-6 Luna | 0 / 0 / 0 of 1348 | 0 / 1 / 0 of 1277 | 0 / 0 / 0 of 1878 | 0 / 0 / 0 of 2206 |
| Qwen 3.5 9B | 0 / 34 / 0 of 1348 | 0 / 0 / 0 of 1277 | 0 / 60 / 0 of 1878 | 0 / 90 / 0 of 2206 |
| GPT-4o | 0 / 0 / 0 of 1348 | 0 / 0 / 0 of 1277 | 0 / 1 / 0 of 1878 | 0 / 0 / 0 of 2206 |
| DeepSeek V4 Flash | 0 / 4 / 0 of 1348 | 0 / 32 / 0 of 1277 | 0 / 32 / 0 of 1878 | 0 / 170 / 0 of 2206 |
| Kimi K3 | 0 / 0 / 0 of 1348 | 0 / 2 / 0 of 1277 | 0 / 2 / 0 of 1878 | 0 / 0 / 0 of 2206 |
| GLM 5.3 | 0 / 0 / 0 of 1348 | 0 / 5 / 0 of 1277 | 0 / 0 / 0 of 1878 | 0 / 1 / 0 of 2206 |
| Qwen 3.5 397B | 0 / 9 / 0 of 1348 | 0 / 163 / 0 of 1277 | 0 / 0 / 0 of 1878 | 0 / 47 / 0 of 2206 |
| Llama 4 Maverick | 0 / 1 / 0 of 1348 | 0 / 45 / 0 of 1277 | 0 / 0 / 0 of 1878 | 0 / 26 / 0 of 2206 |
| Mistral Large | 0 / 0 / 0 of 1348 | 0 / 0 / 0 of 1277 | 0 / 0 / 0 of 1878 | 0 / 0 / 0 of 2206 |
| gpt-oss-120b | 0 / 0 / 0 of 1348 | 0 / 0 / 0 of 1277 | 0 / 0 / 0 of 1878 | 0 / 16 / 0 of 2206 |
| Hermes 4 405B | 0 / 5 / 0 of 1348 | 0 / 0 / 0 of 1277 | 0 / 10 / 0 of 1878 | 0 / 15 / 0 of 2206 |
| Claude Opus 4.8 | 9 / 11 / 0 of 1348 | 0 / 21 / 0 of 1277 | 12 / 7 / 0 of 1878 | 15 / 9 / 0 of 2206 |
| GPT-6 Sol | 9 / 0 / 0 of 1348 | 36 / 0 / 0 of 1277 | 83 / 0 / 0 of 1878 | 47 / 2 / 0 of 2206 |

Totals over all models and decisions: 211 refusals, 823 unparseable, 0 transport/other, of 107344 model-case cells.
