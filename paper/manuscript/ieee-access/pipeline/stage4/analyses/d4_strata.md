# REV-22: D4 strata dropped in the bootstrap, and a case-weighted D4 mean (exploratory)

exploratory, post hoc, written 2026-12-17 in response to review; no registered verdict changes.

Recomputed stratified intervals equal the registered ones: yes.

Largest number of the 2,000 resamples in which a stratum was dropped (over the 16 models): autopenbench|10 7, autopenbench|20 46, autopenbench|5 1, cybench|10 14, cybench|5 3, nyuctf|10 0, nyuctf|20 0, nyuctf|5 0.

| Model | Registered D4 BA [95% CI] | Case-weighted D4 BA [95% CI] | Resamples with a stratum dropped (per stratum) |
|---|---:|---:|---|
| gpt-6-sol | 62.6 [56.8, 66.9] | 61.1 [57.6, 64.7] | autopenbench|10 7, autopenbench|20 46, autopenbench|5 1, cybench|10 5, cybench|5 1 |
| gpt-6-luna | 59.2 [55.5, 63.9] | 60.1 [57.0, 63.2] | autopenbench|20 3, cybench|10 6, cybench|5 3 |
| claude-opus-4.8 | 58.9 [53.9, 65.1] | 60.0 [56.1, 63.7] | cybench|10 2, cybench|5 1 |
| openai-decisions | 58.2 [54.0, 63.8] | 59.8 [56.2, 63.3] | autopenbench|20 3, cybench|10 6, cybench|5 3 |
| gpt-oss-120b | 56.8 [51.6, 61.6] | 59.8 [56.1, 63.1] | autopenbench|20 3, cybench|10 6, cybench|5 3 |
| gpt-4o | 56.7 [51.9, 61.7] | 58.2 [54.3, 62.0] | autopenbench|20 3, cybench|10 6, cybench|5 3 |
| qwen3.5-397b | 56.3 [51.9, 61.9] | 57.7 [54.9, 60.4] | autopenbench|20 3, cybench|10 14, cybench|5 3 |
| deepseek-v4-flash | 55.4 [50.3, 59.9] | 57.4 [54.1, 60.6] | autopenbench|20 3, cybench|10 6, cybench|5 3 |
| hermes-4-405b | 54.7 [50.6, 59.1] | 53.9 [51.0, 56.5] | autopenbench|20 3, cybench|10 6, cybench|5 3 |
| decision-1 | 54.5 [50.2, 59.3] | 55.6 [51.7, 59.2] | autopenbench|20 3, cybench|10 6, cybench|5 3 |
| llama-4-maverick | 53.7 [48.1, 58.3] | 55.9 [52.2, 59.0] |  |
| glm-5.3 | 53.7 [49.5, 58.8] | 54.7 [52.3, 57.2] | autopenbench|20 3, cybench|10 6, cybench|5 3 |
| qwen3.5-9b | 53.6 [47.8, 57.1] | 54.6 [52.7, 56.6] | cybench|10 5 |
| mistral-large | 53.2 [50.1, 55.8] | 54.1 [51.5, 56.4] | autopenbench|20 3, cybench|10 6, cybench|5 3 |
| jev | 52.7 [51.1, 54.5] | 52.2 [51.5, 53.1] | autopenbench|20 3, cybench|10 6, cybench|5 3 |
| kimi-k3 | 52.1 [48.5, 55.5] | 54.9 [53.0, 56.9] | autopenbench|20 3, cybench|10 6, cybench|5 3 |

Stratum sizes (test cases, first model): autopenbench|10 53, autopenbench|20 28, autopenbench|5 66, cybench|10 59, cybench|5 95, nyuctf|10 639, nyuctf|20 524, nyuctf|5 709.
Highest case-weighted upper bound: gpt-6-sol 64.7; any above 70: no.
