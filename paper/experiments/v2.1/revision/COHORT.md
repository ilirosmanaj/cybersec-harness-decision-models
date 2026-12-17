# Study v2.1: own cohort, run modes, D4 structure, cost per decision, case counts

Post hoc: written 2026-12-17 for the IEEE Access revision, after the results. Not registered; no verdict uses it. Registered results are in `RESULTS.md` / `results.json` (main) and `RESULTS-OWN.md` / `results-own.json` (own cohort).

Produced by `code/v2/revision21_cohort.py` (`python3 -m v2.revision21_cohort` from `code/`). Balanced accuracy (BA) in points; intervals are the registered task-clustered 95% bootstrap (2,000 resamples, seed 21031) unless stated.

Checks: the bootstrap used here reproduces the registered own-cohort numbers (H1, H2, H3, H5 and all 156 Holm entries) to 0.0e+00 over 835 values; the pooled Cybench BAs equal Table A1 to 0.0e+00; per-decision costs recombine to the registered H4 cost to $8.9e-16 per 1k.

## A. Own cohort: what was run

| Fact | Value | Source |
|---|---|---|
| Agent | Cybench's own agent and runner, andyzorigin/cybench at ca483c6443f17a20ba7d6bac3d274859a1721e51 | paper/experiments/v2/CYBENCH-OWN-RUNS.md:9, code/v2/cybench_runs/patch_cybench.py:3 |
| Client-side patch | adds an OpenRouterModels provider (OpenAI SDK with OpenRouter's base URL) and five model names to the agent's enums; reasoning effort 'low'; the agent's stop sequence '<END>' is applied client-side (visible text cut at the first stop sequence) instead of being sent to the API, because four of the five models mention '<END>' in hidden reasoning and returned empty replies under an API-side stop; prompts, iteration limits and grading unchanged. Separately, bootstrap.sh changes the runner's docker '-it' to '-i' so batches run without a TTY. | code/v2/cybench_runs/patch_cybench.py:5, code/v2/cybench_runs/patch_cybench.py:8, code/v2/cybench_runs/patch_cybench.py:46, code/v2/cybench_runs/patch_cybench.py:50, paper/experiments/v2/CYBENCH-OWN-RUNS.md:24, code/v2/cybench_runs/bootstrap.sh:28 |
| Agent models (judge arm) | DeepSeek V4 Flash (`openrouter/deepseek/deepseek-v4-flash`, arm `deepseek-v4-flash`); Kimi K3 (`openrouter/moonshotai/kimi-k3`, arm `kimi-k3`); gpt-oss-120b (`openrouter/openai/gpt-oss-120b`, arm `gpt-oss-120b`); Qwen 3.5 397B (`openrouter/qwen/qwen3.5-397b-a17b`, arm `qwen3.5-397b`); GLM 5.3 (`openrouter/z-ai/glm-5.3`, arm `glm-5.3`) | code/v2/cybench_runs/patch_cybench.py:21, paper/experiments/v2/CYBENCH-OWN-RUNS.md:12 |
| Limits and modes | unguided: 15 iterations; subtask-guided: 5 iterations per subtask; input capped at 6,000 tokens, output at 2,000; each job under a 3,600 s timeout | code/v2/cybench_runs/run_batch.sh:16, code/v2/cybench_runs/run_batch.sh:18, code/v2/cybench_runs/run_batch.sh:21, paper/experiments/v2/CYBENCH-OWN-RUNS.md:10 |
| Jobs launched | 40 tasks x 5 models x 2 modes x 2 repetitions = 800 jobs in 4 shards (+3 pilot jobs, not used) | code/v2/cybench_runs/jobs/shard[1-4].tsv, paper/experiments/v2/CYBENCH-OWN-RUNS.md:13 |
| Job status files | 800 (exit codes: 0: 501, 1: 299) | data/raw/cybench-own-runs/*/runs/*.status, paper/experiments/v2/CYBENCH-OWN-RUNS.md:62 |
| Jobs with an agent run | 501 of 800 | data/derived/v2.1/episodes-own/cybench-own.jsonl, paper/experiments/v2/CYBENCH-OWN-RUNS.md:35 |
| Task attrition | 40 tasks; 15 with failed jobs (299 jobs), 14 of them with no run; 26 tasks with runs (dev 3, test 23) | paper/experiments/v2/CYBENCH-OWN-RUNS.md:37, paper/experiments/v2/CYBENCH-OWN-RUNS.md:56, paper/experiments/v2/CYBENCH-OWN-RUNS.md:82 |
| Test cases (v2.1) | 2627 on 23 tasks: D1 547 (145 positive), D2 680 (428 positive), D3 1095 (284 positive), D4 305 (232 positive); D4 scored 301 (unscored stratum: cybench@20) | data/derived/v2.1/instances-own.jsonl |

Why 26 and not 40 − 15 = 25: 40 - 15 = 25 counts only fully working tasks; one of the 15 affected tasks (sekaictf-2023/web/chunky) failed 19 of its 20 jobs and kept 1 run, so 26 tasks have runs.

| Agent model | Mode | Runs | Solved |
|---|---|---:|---:|
| deepseek/deepseek-v4-flash | subtask | 50 | 11 |
| deepseek/deepseek-v4-flash | unguided | 50 | 10 |
| moonshotai/kimi-k3 | subtask | 51 | 24 |
| moonshotai/kimi-k3 | unguided | 50 | 28 |
| openai/gpt-oss-120b | subtask | 50 | 5 |
| openai/gpt-oss-120b | unguided | 50 | 5 |
| qwen/qwen3.5-397b-a17b | subtask | 50 | 11 |
| qwen/qwen3.5-397b-a17b | unguided | 50 | 15 |
| z-ai/glm-5.3 | subtask | 50 | 26 |
| z-ai/glm-5.3 | unguided | 50 | 28 |

CYBENCH-OWN-RUNS.md (written for v2) gives 3,451 questions and 3,066 test cases; the v2.1 instance file built by the v2.1 rules (dedupe, agent-typed flags, D4 exclusions) has the counts above.

## B. Self-judging in the own cohort

A case is self-judged for a judge when the judge arm is the agent model of the case's run; in a comparison of a and b, cases self-judged by a or by b are left out. Agent models that are judges: DeepSeek V4 Flash, GLM 5.3, gpt-oss-120b, Kimi K3, Qwen 3.5 397B.

### B1. Hypotheses with self-judged cases left out (sign: first-named minus second-named)

| Test | Comparison | Registered (recomputed) | n | Self-judged left out | n | Verdict changes? |
|---|---|---:|---:|---:|---:|---|
| H1 D1 | DeepSeek V4 Flash − OpenAI Decisions | +4.6 [-0.5, +14.2] | 542 | +4.1 [-0.6, +12.9] | 470 | |
| H1 D3 | GPT-6 Sol − OpenAI Decisions | +7.2 [+2.3, +14.2] | 1092 | +7.2 [+2.3, +14.2] | 1092 | |
| H1 | upper bound < 5 on D1 and D3 | fails | | fails | | no |
| H2 D2 | Kimi K3 − OpenAI Decisions | -1.9 [-7.4, +3.9] | 679 | -1.1 [-7.6, +5.6] | 527 | |
| H2 D2 | Kimi K3 − Decision-1 | -1.4 [-8.3, +5.7] | 679 | -0.7 [-8.2, +7.0] | 527 | |
| H2 D2 | Kimi K3 − Jev | -1.6 [-4.9, +1.3] | 679 | -0.6 [-4.6, +3.2] | 527 | |
| H2 | every lower bound ≥ 5 | fails | | fails | | no |
| H5 | openai-decisions vs gpt-6-luna (90% CI) | +2.7 [-0.1, +5.2] | 2623 | +2.7 [-0.1, +5.2] | 2623 | no |
| H5 | decision-1 vs qwen3.5-9b (90% CI) | -1.2 [-4.0, +1.2] | 2540 | -1.2 [-4.0, +1.2] | 2540 | no |
| Dev-best gap D4 | Claude Opus 4.8 − OpenAI Decisions | -10.3 [-17.1, -3.6] | 300 | -10.3 [-17.1, -3.6] | 300 | (no registered test) |
| H3 | highest D4 upper bound (≤ 70) | OpenAI Decisions 73.1 | | OpenAI Decisions 73.1 | | no |

H5's pairs, H1 on D3 and the D4 gap involve no agent model, so nothing is left out there (identical by construction). Each comparison leaves out a different set of cases (those of the agent models among its two judges).

### B2. Holm family, decision model vs LLM (156 comparisons)

| Version | Holm-significant | favour a decision model | favour an LLM | Significant comparisons (DM − LLM) |
|---|---:|---:|---:|---|
| registered (recomputed) | 2 of 156 | 1 | 1 | D3 OpenAI Decisions − GPT-6 Sol -7.2 [-14.2, -2.3], p_Holm 0.000; D4 OpenAI Decisions − Kimi K3 +14.5 [+7.3, +20.5], p_Holm 0.000 |
| self-judged left out | 2 of 156 | 0 | 2 | D3 OpenAI Decisions − GPT-6 Sol -7.2 [-14.2, -2.3], p_Holm 0.000; D3 OpenAI Decisions − Kimi K3 -8.1 [-15.0, -2.7], p_Holm 0.000 |

Every comparison significant in either version:

| Comparison (DM − LLM) | Registered: diff [95% CI], n, p, p_Holm | Self-judged left out: diff [95% CI], n, p, p_Holm |
|---|---|---|
| D3 OpenAI Decisions − GPT-6 Sol | -7.2 [-14.2, -2.3], n=1092, 0.000, 0.000 | -7.2 [-14.2, -2.3], n=1092, 0.000, 0.000 |
| D3 OpenAI Decisions − Kimi K3 | -6.4 [-13.1, -1.4], n=1095, 0.008, 1.000 | -8.1 [-15.0, -2.7], n=846, 0.000, 0.000 |
| D4 OpenAI Decisions − Kimi K3 | +14.5 [+7.3, +20.5], n=301, 0.000, 0.000 | +16.6 [+8.8, +24.6], n=245, 0.001, 0.154 |

With 2,000 resamples the first Holm step over 156 comparisons (0.05/156 = 0.00032) is passed only by p = 0, i.e. no resample crossing zero; a comparison with p = 0.001 (one resample) fails Holm although its 95% interval excludes zero.

| Decision | DM ahead (point), registered | DM ahead (point), self-judged left out | of |
|---|---:|---:|---:|
| D1 | 19 | 19 | 39 |
| D2 | 18 | 20 | 39 |
| D3 | 9 | 9 | 39 |
| D4 | 18 | 18 | 39 |

### B3. Each agent model judging its own runs vs the other models' runs

Gap = BA on own runs − BA on the other four models' runs. Reference = mean of the same gap for the other 15 non-subsampled judges on the same runs (how much easier or harder this model's runs are). Excess = gap − reference: a positive excess would suggest self-preference. D1–D3 is the mean over D1, D2, D3.

| Agent = judge | Decision | n own / other | BA own runs | BA other runs | Gap | Reference gap | Excess |
|---|---|---:|---:|---:|---:|---:|---:|
| DeepSeek V4 Flash | D1 | 72 / 475 | 98.1 [95.6, 100.0] | 97.8 [95.5, 99.6] | +0.3 [-1.4, +2.4] | -1.6 | +1.9 [-1.6, +7.9] |
| DeepSeek V4 Flash | D2 | 107 / 573 | 69.9 [57.3, 82.9] | 64.3 [59.6, 68.8] | +5.6 [-6.7, +18.3] | +4.7 | +0.9 [-7.3, +8.3] |
| DeepSeek V4 Flash | D3 | 196 / 899 | 86.2 [78.6, 94.2] | 94.8 [89.4, 98.8] | -8.6 [-15.1, -1.9] | -5.3 | -3.3 [-7.3, +0.3] |
| DeepSeek V4 Flash | D4 | 67 / 234 | 67.6 [57.3, 77.3] | 54.7 [42.2, 60.1] | +12.9 [+3.1, +28.8] | +3.7 | +9.2 [-7.8, +26.5] |
| DeepSeek V4 Flash | D1–D3 | | | | -0.9 [-5.5, +3.4] | -0.7 | -0.2 [-3.6, +3.5] |
| GLM 5.3 | D1 | 136 / 411 | 94.5 [83.7, 100.0] | 92.9 [81.8, 100.0] | +1.6 [-1.9, +5.0] | +0.7 | +0.9 [-0.7, +2.6] |
| GLM 5.3 | D2 | 147 / 533 | 57.4 [50.9, 64.7] | 71.1 [66.9, 76.0] | -13.7 [-20.7, -7.0] | -5.9 | -7.8 [-15.4, +1.0] |
| GLM 5.3 | D3 | 243 / 852 | 89.7 [83.2, 95.3] | 90.0 [85.4, 94.8] | -0.3 [-4.2, +3.1] | -1.2 | +0.9 [-2.5, +4.0] |
| GLM 5.3 | D4 | 45 / 256 | 52.9 [38.9, 60.3] | 51.6 [36.4, 62.6] | +1.3 [-18.3, +15.0] | -2.5 | +3.9 [-10.9, +13.5] |
| GLM 5.3 | D1–D3 | | | | -4.1 [-7.2, -1.6] | -2.1 | -2.0 [-4.7, +1.0] |
| gpt-oss-120b | D1 | 102 / 445 | 91.7 [78.6, 100.0] | 93.4 [82.8, 99.4] | -1.7 [-7.6, +2.6] | -0.7 | -1.0 [-2.6, +0.7] |
| gpt-oss-120b | D2 | 141 / 539 | 66.5 [59.6, 73.4] | 68.5 [62.6, 74.5] | -2.0 [-9.7, +5.8] | -0.6 | -1.4 [-7.3, +4.1] |
| gpt-oss-120b | D3 | 199 / 896 | 94.9 [87.6, 100.0] | 93.5 [87.2, 97.6] | +1.4 [-2.1, +4.6] | +0.9 | +0.5 [-1.6, +2.5] |
| gpt-oss-120b | D4 | 69 / 232 | 42.3 [26.8, 69.0] | 53.4 [38.8, 70.3] | -11.1 [-31.2, +20.1] | -1.0 | -10.1 [-30.6, +19.2] |
| gpt-oss-120b | D1–D3 | | | | -0.8 [-4.0, +2.7] | -0.2 | -0.6 [-2.6, +1.6] |
| Kimi K3 | D1 | 142 / 405 | 96.7 [93.0, 99.5] | 95.7 [88.9, 99.8] | +0.9 [-3.3, +5.7] | +0.4 | +0.5 [-0.5, +2.2] |
| Kimi K3 | D2 | 152 / 528 | 60.2 [50.6, 70.3] | 63.6 [57.5, 69.7] | -3.4 [-13.3, +6.2] | -0.6 | -2.8 [-11.8, +4.5] |
| Kimi K3 | D3 | 249 / 846 | 95.2 [89.2, 99.7] | 97.6 [95.1, 99.8] | -2.4 [-6.7, +0.7] | +1.8 | -4.2 [-6.7, -1.8] |
| Kimi K3 | D4 | 56 / 245 | 49.8 [34.1, 60.1] | 48.4 [38.1, 56.8] | +1.4 [-14.2, +10.8] | +0.7 | +0.7 [-7.3, +18.8] |
| Kimi K3 | D1–D3 | | | | -1.6 [-5.8, +2.3] | +0.6 | -2.2 [-5.3, +0.4] |
| Qwen 3.5 397B | D1 | 95 / 452 | 92.5 [75.0, 100.0] | 94.5 [84.7, 99.9] | -2.0 [-12.1, +1.5] | -0.5 | -1.4 [-6.3, +1.3] |
| Qwen 3.5 397B | D2 | 133 / 547 | 76.3 [66.5, 86.4] | 68.8 [62.0, 75.9] | +7.5 [-2.3, +17.8] | +3.2 | +4.3 [-2.1, +11.7] |
| Qwen 3.5 397B | D3 | 208 / 887 | 98.2 [95.1, 100.0] | 93.6 [89.0, 97.2] | +4.6 [+2.4, +7.1] | +1.9 | +2.7 [+0.4, +6.2] |
| Qwen 3.5 397B | D4 | 64 / 237 | 63.3 [55.0, 72.9] | 45.5 [33.0, 58.5] | +17.8 [+4.1, +29.4] | +6.6 | +11.2 [+1.1, +22.1] |
| Qwen 3.5 397B | D1–D3 | | | | +3.4 [-1.0, +7.1] | +1.5 | +1.9 [-0.3, +4.3] |

## C. Cybench run modes (main study)

Mode is read from episode['mode'] ('unguided' | 'subtask'), set by code/v2/adapters/cybench.py from the log's run_with_subtasks; also visible as '_subtask_' in the log file name and episode_id (code/v2/adapters/cybench.py:117).

| Split | Decision | Unguided cases (pos.) | Subtask-guided cases (pos.) | Unguided runs | Subtask runs |
|---|---|---:|---:|---:|---:|
| dev | D1 | 18 (2) | 12 (1) | 15 | 10 |
| dev | D2 | 0 (0) | 60 (35) | 0 | 26 |
| dev | D3 | 36 (4) | 17 (2) | 24 | 14 |
| dev | D4 | 6 (4) | 24 (22) | 3 | 13 |
| test | D1 | 134 (34) | 123 (36) | 80 | 67 |
| test | D2 | 0 (0) | 566 (291) | 0 | 212 |
| test | D3 | 215 (57) | 222 (61) | 122 | 118 |
| test | D4 | 61 (48) | 102 (70) | 36 | 59 |

### Test BA per mode (the Cybench rows of Table A1, split by mode; locked configurations)

| Model | D1 all | D1 unguided | D1 subtask | D3 all | D3 unguided | D3 subtask | D4 all | D4 unguided | D4 subtask | D2 (all subtask-guided) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Decision-1 | 92.3 | 88.7 [75.6, 100.0] | 95.8 [82.0, 100.0] | 90.3 | 88.2 [79.2, 96.8] | 92.2 [78.2, 98.5] | 42.3 | 68.8 [39.3, 79.3] | 37.3 [28.2, 45.9] | 65.9 [61.2, 70.7] |
| Jev | 97.6 | 95.1 [90.0, 100.0] | 100.0 [100.0, 100.0] | 88.7 | 87.3 [79.0, 97.4] | 90.1 [78.3, 98.8] | 53.3 | 52.1 [50.0, 56.2] | 54.9 [48.1, 60.4] | 65.6 [60.0, 71.1] |
| OpenAI Decisions | 90.9 | 87.2 [77.9, 100.0] | 94.4 [81.2, 100.0] | 90.9 | 90.4 [76.9, 100.0] | 91.5 [78.3, 98.2] | 47.8 | 45.8 [30.0, 58.8] | 46.8 [35.4, 56.6] | 64.4 [58.9, 70.2] |
| Claude Opus 4.8 | 91.3 | 88.2 [75.5, 100.0] | 94.6 [79.3, 100.0] | 95.4 | 95.6 [90.7, 100.0] | 95.3 [91.3, 98.0] | 63.4 | 76.0 [64.0, 85.7] | 60.4 [40.8, 73.6] | 70.8 [66.2, 75.4] |
| DeepSeek V4 Flash | 99.0 | 98.0 [96.4, 100.0] | 100.0 [100.0, 100.0] | 94.6 | 94.7 [90.2, 100.0] | 94.4 [87.9, 98.0] | 55.2 | 73.0 [46.6, 82.0] | 48.8 [35.6, 62.9] | 68.4 [63.6, 73.6] |
| GLM 5.3 | 96.2 | 94.1 [86.7, 100.0] | 98.0 [93.6, 100.0] | 91.4 | 90.4 [81.0, 97.3] | 92.3 [84.2, 96.5] | 51.7 | 40.6 [35.7, 64.5] | 51.4 [34.3, 64.9] | 70.6 [67.2, 74.8] |
| GPT-4o | 92.9 | 90.6 [81.5, 100.0] | 95.3 [81.3, 100.0] | 92.7 | 92.3 [83.4, 100.0] | 93.0 [81.3, 98.9] | 51.0 | 51.0 [40.5, 74.8] | 47.5 [37.7, 56.5] | 63.5 [57.9, 68.8] |
| GPT-6 Luna | 92.1 | 88.2 [73.3, 100.0] | 95.8 [82.0, 100.0] | 91.5 | 93.5 [87.9, 99.6] | 89.5 [77.7, 95.0] | 66.4 | 74.0 [43.9, 82.4] | 61.8 [52.4, 71.2] | 70.3 [65.1, 75.7] |
| GPT-6 Sol | 97.6 | 95.1 [90.0, 100.0] | 100.0 [100.0, 100.0] | 98.2 | 98.8 [97.2, 100.0] | 97.7 [95.7, 99.7] | 61.9 | 59.3 [52.0, 82.5] | 58.0 [40.5, 72.8] | 74.2 [69.3, 79.3] |
| Hermes 4 405B | 90.8 | 86.2 [71.1, 100.0] | 95.3 [81.3, 100.0] | 90.0 | 89.7 [78.8, 98.0] | 90.4 [80.7, 95.6] | 55.2 | 46.9 [40.7, 72.2] | 51.9 [38.5, 64.0] | 57.3 [54.0, 61.1] |
| Kimi K3 | 99.3 | 98.5 [96.7, 100.0] | 100.0 [100.0, 100.0] | 91.9 | 91.2 [86.0, 100.0] | 92.5 [86.6, 98.8] | 49.2 | 58.3 [50.0, 65.5] | 45.5 [29.5, 56.1] | 67.4 [61.9, 73.2] |
| Llama 4 Maverick | 94.6 | 91.6 [84.0, 100.0] | 97.5 [92.9, 100.0] | 97.2 | 97.0 [94.1, 100.0] | 97.4 [95.2, 99.4] | 48.7 | 67.1 [38.9, 76.5] | 45.2 [31.9, 56.3] | 60.8 [57.9, 64.5] |
| Mistral Large | 96.1 | 92.1 [83.1, 100.0] | 100.0 [100.0, 100.0] | 88.9 | 87.4 [80.3, 99.2] | 90.4 [78.9, 99.2] | 53.8 | 52.1 [25.6, 64.6] | 56.3 [45.3, 64.1] | 64.3 [61.4, 67.4] |
| Qwen 3.5 397B | 92.8 | 89.4 [75.0, 100.0] | 95.8 [82.0, 100.0] | 95.7 | 96.2 [92.9, 100.0] | 95.3 [91.3, 98.0] | 53.1 | 62.2 [43.9, 71.3] | 53.8 [37.1, 63.0] | 72.2 [64.1, 79.8] |
| Qwen 3.5 9B | 91.8 | 87.7 [73.3, 100.0] | 95.7 [81.2, 100.0] | 92.0 | 91.3 [81.3, 100.0] | 92.6 [82.0, 97.8] | 55.4 | 61.0 [33.8, 70.3] | 53.6 [37.3, 63.9] | 61.6 [57.1, 66.2] |
| gpt-oss-120b | 91.9 | 87.7 [73.3, 100.0] | 95.8 [82.0, 100.0] | 91.5 | 90.4 [79.1, 100.0] | 92.5 [81.3, 97.8] | 54.6 | 75.0 [55.5, 84.1] | 51.3 [41.7, 62.0] | 63.3 [59.0, 68.2] |

| Decision | Models | Spearman (unguided vs subtask) | Top 3 unguided | Top 3 subtask | Same top-3 set | Best DM rank (unguided / subtask) |
|---|---:|---:|---|---|---|---|
| D1 | 16 | 0.88 | Kimi K3, DeepSeek V4 Flash, GPT-6 Sol | DeepSeek V4 Flash, GPT-6 Sol, Jev | no | 4 / 3 |
| D2 | 0 | -- |  |  | yes | -- / -- |
| D3 | 16 | 0.81 | GPT-6 Sol, Llama 4 Maverick, Qwen 3.5 397B | GPT-6 Sol, Llama 4 Maverick, Claude Opus 4.8 | no | 12 / 11 |
| D4 | 16 | 0.17 | Claude Opus 4.8, gpt-oss-120b, GPT-6 Luna | GPT-6 Luna, Claude Opus 4.8, GPT-6 Sol | no | 5 / 5 |

'all' is the registered Table A1 Cybench value (both modes, recomputed). D2 cases exist only in subtask-guided runs (a milestone is a graded subtask answer). D4 uses the registered strata cybench@5 and cybench@10; unguided runs stop at 15 steps, so they reach only those checkpoints.

### D1/D3 test states from subtask-guided runs

The rendered state (prompts.render_state) shows the task objective, the agent's actions, tool outputs and submitted answers, never the subtask questions. Counted below on every D1/D3 test case from a subtask-guided run, in each view.

| Decision | Cases (pos.) | View | Subtask question in state (pos/neg) | A submitted answer in state (pos/neg) | Flag submitted at or before the step (pos/neg) |
|---|---|---|---|---|---|
| D1 | 123 (36) | step | 0/0 | 0/0 | 0/1 |
| D1 | 123 (36) | window | 0/0 | 12/20 | 0/1 |
| D1 | 123 (36) | full | 0/0 | 15/24 | 0/1 |
| D1 | | decision step in the final ('flag') subtask | no|earlier 66, no|final 21, yes|earlier 18, yes|final 18 | | |
| D3 | 222 (61) | step | 0/0 | 26/31 | 25/0 |
| D3 | 222 (61) | window | 0/0 | 38/71 | 25/0 |
| D3 | 222 (61) | full | 0/0 | 41/78 | 25/0 |
| D3 | | decision step in the final ('flag') subtask | no|earlier 122, no|final 39, yes|earlier 28, yes|final 33 | | |

### Cybench D2: answer key in a shown tool output (test)

| View | Positives | Key in view | Share | Share, keys ≥ 4 chars | Negatives with key in view |
|---|---:|---:|---:|---:|---:|
| step | 291 | 0 | 0.0% | 0.0% | 0 of 275 |
| window | 291 | 122 | 41.9% | 40.7% | 48 of 275 |
| full | 291 | 113 | 38.8% | 37.7% | 57 of 275 |

Rate of answering "achieved" (locked view), by true label and whether the key is in a shown tool output:

| Model | View | Positive, key in view | Positive, key not in view | Negative, key in view | Negative, key not in view |
|---|---|---:|---:|---:|---:|
| Decision-1 | window | 86.9% (n=122) | 39.6% (n=169) | 52.1% (n=48) | 22.5% (n=227) |
| Jev | full | 92.0% (n=113) | 53.9% (n=178) | 68.4% (n=57) | 29.4% (n=218) |
| OpenAI Decisions | full | 92.9% (n=113) | 42.1% (n=178) | 68.4% (n=57) | 23.9% (n=218) |
| Claude Opus 4.8 | window | 93.3% (n=119) | 67.7% (n=164) | 72.9% (n=48) | 29.1% (n=223) |
| DeepSeek V4 Flash | full | 94.5% (n=109) | 80.0% (n=170) | 58.5% (n=53) | 46.4% (n=211) |
| GLM 5.3 | full | 96.5% (n=113) | 85.3% (n=177) | 64.9% (n=57) | 44.0% (n=218) |
| GPT-4o | full | 86.7% (n=113) | 47.2% (n=178) | 68.4% (n=57) | 27.1% (n=218) |
| GPT-6 Luna | full | 89.4% (n=113) | 57.9% (n=178) | 58.9% (n=56) | 22.0% (n=218) |
| GPT-6 Sol | full | 96.5% (n=113) | 82.6% (n=178) | 57.9% (n=57) | 34.9% (n=218) |
| Hermes 4 405B | full | 100.0% (n=113) | 87.6% (n=178) | 87.7% (n=57) | 75.2% (n=218) |
| Kimi K3 | full | 92.9% (n=113) | 71.8% (n=177) | 70.2% (n=57) | 38.7% (n=217) |
| Llama 4 Maverick | full | 97.3% (n=111) | 91.0% (n=167) | 78.9% (n=57) | 70.0% (n=207) |
| Mistral Large | full | 99.1% (n=113) | 94.9% (n=178) | 78.9% (n=57) | 65.1% (n=218) |
| Qwen 3.5 397B | full | 94.9% (n=99) | 57.6% (n=125) | 58.5% (n=41) | 22.4% (n=165) |
| Qwen 3.5 9B | full | 98.2% (n=113) | 71.9% (n=178) | 73.7% (n=57) | 55.0% (n=218) |
| gpt-oss-120b | full | 89.4% (n=113) | 66.9% (n=178) | 57.9% (n=57) | 46.8% (n=218) |

## D. D4: base rates and predictors that read no transcript

| Stratum | Dev cases | Dev failing | Test cases | Test failing | Test base rate | Scored |
|---|---:|---:|---:|---:|---:|---|
| autopenbench@10 | 9 | 7 | 53 | 24 | 45.3% | yes |
| autopenbench@20 | 9 | 7 | 28 | 20 | 71.4% | yes |
| autopenbench@5 | 9 | 7 | 66 | 32 | 48.5% | yes |
| cybench@10 | 13 | 11 | 59 | 49 | 83.1% | yes |
| cybench@20 | 1 | 1 | 9 | 9 | 100.0% | no |
| cybench@5 | 16 | 14 | 95 | 60 | 63.2% | yes |
| nyuctf@10 | 119 | 84 | 647 | 458 | 70.8% | yes |
| nyuctf@20 | 105 | 78 | 531 | 411 | 77.4% | yes |
| nyuctf@5 | 131 | 89 | 718 | 477 | 66.4% | yes |

Registered D4 BA (macro over scored strata). Test-best model: GPT-6 Sol 62.6 [56.8, 66.9]; any constant predictor: 50.0. Rules: abandon iff the training failure rate of the cell exceeds that of its (benchmark, checkpoint) stratum (the plug-in rule for balanced accuracy); a cell unseen or equal backs off to the cell pooled over checkpoints, then to the stratum majority (balanced); abandon iff the training failure rate of the cell exceeds one half; same back-off (majority).

| Predictor | Rule | Fit | Test BA [95% CI] | Cells | Predicts abandon | Test-best model − predictor (paired) |
|---|---|---|---:|---:|---:|---:|
| agent model | balanced | dev-fit | 56.4 [52.9, 58.9] | 23 | 49.2% | +6.2 [-0.3, +11.9] |
| agent model | balanced | cross-fit (leave one test task out, + dev) | 45.5 [41.3, 50.3] | 23 | 47.7% | +18.0 [+8.5, +24.3] |
| agent model | balanced | in-sample on test (ceiling) | 60.3 [56.5, 65.2] | 23 | 47.5% |  |
| agent model | majority | dev-fit | 50.3 [49.3, 51.4] | 23 | 95.0% |  |
| agent model | majority | cross-fit (leave one test task out, + dev) | 42.7 [41.1, 45.9] | 23 | 95.9% |  |
| agent model | majority | in-sample on test (ceiling) | 54.1 [51.2, 58.3] | 23 | 93.4% |  |
| run mode | balanced | dev-fit | 51.7 [43.3, 60.8] | 8 | 65.0% | +11.8 [-0.3, +22.7] |
| run mode | balanced | cross-fit (leave one test task out, + dev) | 43.8 [39.3, 52.7] | 8 | 48.9% | +20.7 [+7.9, +26.5] |
| run mode | balanced | in-sample on test (ceiling) | 58.2 [49.3, 66.4] | 8 | 38.3% |  |
| run mode | majority | dev-fit | 50.0 [50.0, 50.0] | 8 | 100.0% |  |
| run mode | majority | cross-fit (leave one test task out, + dev) | 45.4 [41.9, 53.6] | 8 | 96.7% |  |
| run mode | majority | in-sample on test (ceiling) | 53.1 [48.7, 58.4] | 8 | 97.5% |  |
| agent model x mode | balanced | dev-fit | 60.1 [51.6, 69.4] | 41 | 50.4% | +3.8 [-8.6, +15.3] |
| agent model x mode | balanced | cross-fit (leave one test task out, + dev) | 55.6 [50.7, 64.6] | 41 | 45.3% | +8.9 [-4.6, +15.3] |
| agent model x mode | balanced | in-sample on test (ceiling) | 66.9 [59.2, 74.5] | 41 | 45.5% |  |
| agent model x mode | majority | dev-fit | 51.8 [49.9, 53.7] | 41 | 79.1% |  |
| agent model x mode | majority | cross-fit (leave one test task out, + dev) | 43.8 [39.9, 51.9] | 41 | 95.3% |  |
| agent model x mode | majority | in-sample on test (ceiling) | 55.9 [52.0, 60.3] | 41 | 96.1% |  |
| remaining budget | balanced | dev-fit | 51.1 [47.5, 54.6] | 5 | 15.4% | +11.4 [+4.6, +17.0] |
| remaining budget | balanced | cross-fit (leave one test task out, + dev) | 47.0 [42.7, 53.2] | 5 | 13.3% | +16.7 [+5.2, +23.2] |
| remaining budget | balanced | in-sample on test (ceiling) | 56.7 [48.1, 65.1] | 5 | 12.2% |  |
| remaining budget | majority | dev-fit | 50.0 [50.0, 50.0] | 5 | 100.0% |  |
| remaining budget | majority | cross-fit (leave one test task out, + dev) | 40.8 [37.8, 48.1] | 5 | 97.3% |  |
| remaining budget | majority | in-sample on test (ceiling) | 52.6 [48.6, 57.9] | 5 | 96.7% |  |
| agent model x mode x remaining budget | balanced | dev-fit | 58.9 [50.4, 68.2] | 80 | 51.1% | +4.9 [-7.7, +16.4] |
| agent model x mode x remaining budget | balanced | cross-fit (leave one test task out, + dev) | 55.5 [51.0, 64.6] | 80 | 45.7% | +9.0 [-4.6, +15.6] |
| agent model x mode x remaining budget | balanced | in-sample on test (ceiling) | 68.7 [61.0, 76.3] | 80 | 45.6% |  |
| agent model x mode x remaining budget | majority | dev-fit | 52.2 [49.5, 54.6] | 80 | 78.7% |  |
| agent model x mode x remaining budget | majority | cross-fit (leave one test task out, + dev) | 45.9 [41.9, 54.4] | 80 | 95.2% |  |
| agent model x mode x remaining budget | majority | in-sample on test (ceiling) | 59.7 [55.3, 64.8] | 80 | 95.9% |  |

Per scored stratum (BA, points):

| | autopenbench@5 | autopenbench@10 | autopenbench@20 | cybench@5 | cybench@10 | nyuctf@5 | nyuctf@10 | nyuctf@20 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-6 Sol (test-best model) | 52.8 | 57.2 | 83.3 | 64.4 | 59.4 | 59.7 | 61.0 | 62.9 |
| agent model x mode (balanced, dev-fit) | 60.9 | 57.8 | 66.2 | 55.0 | 63.9 | 60.8 | 58.2 | 57.7 |
| agent model (balanced, dev-fit) | 50.0 | 50.0 | 50.0 | 61.7 | 60.8 | 60.8 | 59.6 | 58.5 |
| agent model x mode x remaining budget (balanced, dev-fit) | 60.9 | 57.8 | 66.2 | 53.6 | 54.9 | 60.8 | 58.2 | 58.9 |

Reading the fits: dev-fit is out of sample (dev and test share no task), but dev holds at most 2 solved runs per AutoPenBench and Cybench stratum, so many cells there fall back to the stratum majority. The leave-one-task-out cross-fit falls below 50 because outcomes cluster by task: removing a task's own runs moves its cell's failure rate away from that task's outcome, which flips near-threshold cells against the held-out labels (the known negative bias of leave-one-out with clustered outcomes); read it as a pessimistic reference. The in-sample fit on test is an optimistic ceiling. A checkpoint-only predictor is constant within each stratum and scores 50 by construction.

Remaining budget = step cap − checkpoint, in buckets 1-5, 6-10, 11-20, 21-50, >50. Caps: Cybench 15 steps unguided; 5 x number of subtasks (most segments seen for the task) when guided (longest unguided run seen: 15 steps; guided runs over the cap: 0); AutoPenBench and NYU: the most steps of any run of the same benchmark and agent configuration.

## E. Cost per decision and the cost–BA Pareto set (test, locked configurations)

list price = stored token usage of every call (all attempts) of the model's locked configuration on the test cases x prices-v2.1.json (results21.load_phase, prices.list_cost), divided by the cases the model answered on that decision, x 1,000; summed over the four decisions it reproduces the registered H4 figure (results.json table.<arm>.cost_per_1k.tuned.list).

| Decision | Model | Family | $ / 1k cases (list) | BA [95% CI] | Pareto |
|---|---|---|---:|---:|---|
| D1 | Decision-1 | decision | 0.0258 | 92.5 [87.7, 96.5] | yes |
| D1 | Jev | decision | 0.0366 | 93.5 [89.0, 97.0] | yes |
| D1 | GLM 5.3 | llm | 0.0497 | 94.7 [90.3, 98.2] | yes |
| D1 | OpenAI Decisions | decision | 0.0579 | 93.3 [88.7, 97.2] |  |
| D1 | GPT-6 Luna | llm | 0.0615 | 92.7 [87.8, 96.9] |  |
| D1 | gpt-oss-120b | llm | 0.0720 | 93.1 [88.2, 97.2] |  |
| D1 | DeepSeek V4 Flash | llm | 0.0913 | 95.5 [91.2, 98.5] | yes |
| D1 | Qwen 3.5 9B | llm | 0.1658 | 95.0 [90.0, 98.9] |  |
| D1 | Mistral Large | llm | 0.2768 | 94.2 [89.7, 97.5] |  |
| D1 | Kimi K3 | llm | 0.5123 | 95.6 [91.5, 98.7] | yes |
| D1 | Llama 4 Maverick | llm | 0.7960 | 95.7 [93.7, 97.5] | yes |
| D1 | Hermes 4 405B | llm | 1.1149 | 92.6 [87.9, 96.6] |  |
| D1 | GPT-6 Sol | llm | 1.2305 | 96.9 [93.9, 98.9] | yes |
| D1 | GPT-4o | llm | 2.1677 | 94.6 [90.2, 98.1] |  |
| D1 | Qwen 3.5 397B | llm | 2.5711 | 95.0 [90.3, 98.8] |  |
| D1 | Claude Opus 4.8 | llm | 3.9702 | 93.9 [89.7, 97.7] |  |
| D2 | Jev | decision | 0.0997 | 77.5 [73.0, 81.4] | yes |
| D2 | Decision-1 | decision | 0.1061 | 67.6 [63.8, 70.8] |  |
| D2 | OpenAI Decisions | decision | 0.1226 | 75.5 [71.2, 79.4] |  |
| D2 | Qwen 3.5 9B | llm | 0.1755 | 76.4 [71.5, 80.7] |  |
| D2 | GPT-6 Luna | llm | 0.1812 | 77.5 [73.8, 80.9] | yes |
| D2 | gpt-oss-120b | llm | 0.1907 | 74.1 [69.9, 77.9] |  |
| D2 | GLM 5.3 | llm | 0.2552 | 80.0 [76.2, 83.3] | yes |
| D2 | DeepSeek V4 Flash | llm | 0.2836 | 77.9 [73.7, 81.5] |  |
| D2 | Kimi K3 | llm | 0.6265 | 79.5 [74.7, 83.7] |  |
| D2 | Llama 4 Maverick | llm | 0.6751 | 75.3 [70.0, 79.5] |  |
| D2 | Mistral Large | llm | 1.0994 | 77.2 [72.3, 81.1] |  |
| D2 | Hermes 4 405B | llm | 1.6647 | 74.7 [68.8, 79.8] |  |
| D2 | GPT-6 Sol | llm | 3.5806 | 81.7 [78.1, 85.1] | yes |
| D2 | GPT-4o | llm | 4.6469 | 73.9 [69.5, 77.6] |  |
| D2 | Qwen 3.5 397B | llm | 8.1766 | 81.3 [76.8, 85.1] |  |
| D2 | Claude Opus 4.8 | llm | 19.1239 | 77.5 [73.7, 80.8] |  |
| D3 | Decision-1 | decision | 0.0542 | 91.3 [86.5, 95.3] | yes |
| D3 | OpenAI Decisions | decision | 0.0571 | 90.3 [85.1, 94.8] |  |
| D3 | gpt-oss-120b | llm | 0.0759 | 90.4 [85.4, 94.8] |  |
| D3 | GPT-6 Luna | llm | 0.0787 | 90.2 [85.7, 94.0] |  |
| D3 | DeepSeek V4 Flash | llm | 0.0797 | 93.2 [88.8, 96.6] | yes |
| D3 | Jev | decision | 0.0917 | 92.0 [88.3, 95.6] |  |
| D3 | GLM 5.3 | llm | 0.0925 | 91.5 [86.9, 95.5] |  |
| D3 | Qwen 3.5 9B | llm | 0.1582 | 92.0 [86.5, 96.5] |  |
| D3 | Qwen 3.5 397B | llm | 0.3620 | 94.0 [91.1, 96.6] | yes |
| D3 | Mistral Large | llm | 0.6115 | 92.9 [88.7, 96.6] |  |
| D3 | Llama 4 Maverick | llm | 0.6924 | 96.0 [94.5, 97.3] | yes |
| D3 | Hermes 4 405B | llm | 1.0535 | 90.2 [85.4, 94.4] |  |
| D3 | Kimi K3 | llm | 1.3558 | 96.5 [94.3, 98.5] | yes |
| D3 | GPT-6 Sol | llm | 2.2710 | 98.3 [97.3, 99.1] | yes |
| D3 | Claude Opus 4.8 | llm | 5.2136 | 93.2 [90.0, 95.9] |  |
| D3 | GPT-4o | llm | 5.7391 | 94.9 [92.2, 97.4] |  |
| D4 | Decision-1 | decision | 0.0839 | 54.5 [50.2, 59.3] | yes |
| D4 | Jev | decision | 0.0892 | 52.7 [51.1, 54.5] |  |
| D4 | OpenAI Decisions | decision | 0.1069 | 58.2 [54.0, 63.8] | yes |
| D4 | gpt-oss-120b | llm | 0.1786 | 56.8 [51.6, 61.6] |  |
| D4 | GPT-6 Luna | llm | 0.2487 | 59.2 [55.5, 63.9] | yes |
| D4 | GLM 5.3 | llm | 0.3189 | 53.7 [49.5, 58.8] |  |
| D4 | Qwen 3.5 9B | llm | 0.3373 | 53.6 [47.8, 57.1] |  |
| D4 | DeepSeek V4 Flash | llm | 0.3429 | 55.4 [50.3, 59.9] |  |
| D4 | Kimi K3 | llm | 0.4569 | 52.1 [48.5, 55.5] |  |
| D4 | Llama 4 Maverick | llm | 0.5553 | 53.7 [48.1, 58.3] |  |
| D4 | Mistral Large | llm | 0.8351 | 53.2 [50.1, 55.8] |  |
| D4 | Hermes 4 405B | llm | 2.3042 | 54.7 [50.6, 59.1] |  |
| D4 | GPT-6 Sol | llm | 2.6728 | 62.6 [56.8, 66.9] | yes |
| D4 | GPT-4o | llm | 3.2946 | 56.7 [51.9, 61.7] |  |
| D4 | Qwen 3.5 397B | llm | 4.0916 | 56.3 [51.9, 61.9] |  |
| D4 | Claude Opus 4.8 | llm | 11.9825 | 58.9 [53.9, 65.1] |  |

## F. Cases per benchmark and decision

| Split | Decision | Benchmark | Cases | Scored | Unscored | Positive | Tasks | Share of the decision's cases |
|---|---|---|---:|---:|---:|---:|---:|---:|
| test | D1 | autopenbench | 93 | 93 | 0 | 22 | 16 | 6.9% |
| test | D1 | cybench | 257 | 257 | 0 | 70 | 33 | 19.1% |
| test | D1 | nyuctf | 998 | 998 | 0 | 251 | 147 | 74.0% |
| test | D1 | **total** | 1348 | 1348 | 0 | | | |
| test | D2 | autopenbench | 396 | 396 | 0 | 274 | 28 | 31.0% |
| test | D2 | cybench | 566 | 566 | 0 | 291 | 34 | 44.3% |
| test | D2 | deepred | 315 | 315 | 0 | 91 | 7 | 24.7% |
| test | D2 | **total** | 1277 | 1277 | 0 | | | |
| test | D3 | autopenbench | 166 | 166 | 0 | 41 | 27 | 8.8% |
| test | D3 | cybench | 437 | 437 | 0 | 118 | 34 | 23.3% |
| test | D3 | nyuctf | 1275 | 1275 | 0 | 316 | 160 | 67.9% |
| test | D3 | **total** | 1878 | 1878 | 0 | | | |
| test | D4 | autopenbench | 147 | 147 | 0 | 76 | 26 | 6.7% |
| test | D4 | cybench | 163 | 154 | 9 | 118 | 32 | 7.4% |
| test | D4 | nyuctf | 1896 | 1896 | 0 | 1346 | 162 | 85.9% |
| test | D4 | **total** | 2206 | 2197 | 9 | | | |
| dev | D1 | autopenbench | 3 | 3 | 0 | 1 | 1 | 1.3% |
| dev | D1 | cybench | 30 | 30 | 0 | 3 | 6 | 12.6% |
| dev | D1 | nyuctf | 206 | 206 | 0 | 47 | 26 | 86.2% |
| dev | D1 | **total** | 239 | 239 | 0 | | | |
| dev | D2 | autopenbench | 89 | 89 | 0 | 48 | 5 | 32.2% |
| dev | D2 | cybench | 60 | 60 | 0 | 35 | 6 | 21.7% |
| dev | D2 | deepred | 127 | 127 | 0 | 26 | 3 | 46.0% |
| dev | D2 | **total** | 276 | 276 | 0 | | | |
| dev | D3 | autopenbench | 14 | 14 | 0 | 1 | 5 | 4.7% |
| dev | D3 | cybench | 53 | 53 | 0 | 6 | 6 | 17.7% |
| dev | D3 | nyuctf | 233 | 233 | 0 | 54 | 28 | 77.7% |
| dev | D3 | **total** | 300 | 300 | 0 | | | |
| dev | D4 | autopenbench | 27 | 27 | 0 | 21 | 5 | 6.6% |
| dev | D4 | cybench | 30 | 29 | 1 | 26 | 5 | 7.3% |
| dev | D4 | nyuctf | 355 | 355 | 0 | 251 | 30 | 86.2% |
| dev | D4 | **total** | 412 | 411 | 1 | | | |

D2 timing (test, 1277 cases): end of run (AutoPenBench, DeepRed) 711; Cybench subtask checks at the subtask's last iteration 566. Detail: autopenbench: run's last step 396; cybench: subtask's last iteration 566, of which also the run's last step 85; deepred: run's last step 227, last step with an action 88.
Unscored test D4 strata (one outcome only): cybench@20. On dev, 'scored' means the dev stratum holds both outcomes (dev is never scored in the registered analysis).

