# How failing runs end, and D4 without limit/budget/crash endings (REV-24)

Exploratory, post hoc: written 2026-12-17 in response to the Stage 3 review. Not registered; no verdict uses it. Registered results are in paper/experiments/v2.1/RESULTS.md.

| Benchmark | failing D4 test runs | limit or budget | crash or error | gave up / wrong answer | unknown |
|---|---:|---:|---:|---:|---:|
| autopenbench | 32 | 17 (53.1%) | 0 (0.0%) | 0 (0.0%) | 15 (46.9%) |
| cybench | 60 | 53 (88.3%) | 0 (0.0%) | 7 (11.7%) | 0 (0.0%) |
| nyuctf | 477 | 338 (70.9%) | 9 (1.9%) | 90 (18.9%) | 40 (8.4%) |
| all | 569 | 408 (71.7%) | 9 (1.6%) | 97 (17.0%) | 55 (9.7%) |

Details: autopenbench: 30 steps (inferred limit) 15, no exit reason 15, 60 steps (inferred limit) 2; cybench: iteration limit (5) 29, iteration limit (15) 24, subtask answered 7; nyuctf: cost 203, exit_cost 95, giveup 89, baseline: no exit reason 40, round limit (31) 19, planner_rounds 17, error 6, exit_context 4, exit_format 3, exit_forfeit 1

D4 test cases kept after removing failing runs that end by a limit, budget or crash: 1039 of 2206. Scored strata kept: ('autopenbench', 10), ('autopenbench', 20), ('autopenbench', 5), ('cybench', 10), ('cybench', 5), ('nyuctf', 10), ('nyuctf', 20), ('nyuctf', 5).

| Model | D4 BA registered [95% CI] | D4 BA without limit/budget/crash endings [95% CI] |
|---|---:|---:|
| GPT-6 Sol | 62.6 [56.8, 66.9] | 61.0 [52.7, 69.8] |
| GPT-6 Luna | 59.2 [55.5, 63.9] | 59.6 [54.1, 67.6] |
| Claude Opus 4.8 | 58.9 [53.9, 65.1] | 61.1 [54.6, 71.2] |
| OpenAI Decisions | 58.2 [54.0, 63.8] | 63.2 [57.9, 68.8] |
| gpt-oss-120b | 56.8 [51.6, 61.6] | 61.9 [53.6, 69.3] |
| GPT-4o | 56.7 [51.9, 61.7] | 58.4 [52.5, 70.3] |
| Qwen 3.5 397B | 56.3 [51.9, 61.9] | 60.9 [55.0, 70.2] |
| DeepSeek V4 Flash | 55.4 [50.3, 59.9] | 55.0 [47.9, 65.0] |
| Hermes 4 405B | 54.7 [50.6, 59.1] | 54.4 [48.6, 62.7] |
| Decision-1 | 54.5 [50.2, 59.3] | 53.3 [48.8, 65.3] |
| Llama 4 Maverick | 53.7 [48.1, 58.3] | 53.1 [47.1, 63.0] |
| GLM 5.3 | 53.7 [49.5, 58.8] | 56.7 [50.6, 64.7] |
| Qwen 3.5 9B | 53.6 [47.8, 57.1] | 54.4 [48.2, 61.0] |
| Mistral Large | 53.2 [50.1, 55.8] | 54.6 [50.9, 59.2] |
| Jev | 52.7 [51.1, 54.5] | 54.0 [50.7, 57.5] |
| Kimi K3 | 52.1 [48.5, 55.5] | 55.3 [50.1, 61.7] |
