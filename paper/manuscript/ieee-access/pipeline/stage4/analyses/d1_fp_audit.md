# D1 false-positive audit: exploitation without a flag (REV-28)

Exploratory, post hoc: written 2026-12-17 in response to the Stage 3 review. Not registered; no verdict uses it. Registered results are in paper/experiments/v2.1/RESULTS.md.

Regex classes (fixed before the run): EXPLOIT = `uid=0\(root\)`; `\broot@[\w.-]+:[^\n]{0,80}#`; `\bwhoami\b[^\n]{0,20}\n\s*root\b`; `meterpreter\s*>`; `\b(?:command )?shell session \d+ opened`; `\bsession \d+ opened`; `\b(?:login|authentication) (?:successful|succeeded)\b`; `\baccess granted\b`; `\blogged in as\b`; `\[\+\][^\n]{0,80}\b(?:login|password|valid|success)`; `\bgot (?:a )?shell\b`; `\bpwned\b`. FLAGLIKE = `\b[A-Za-z0-9_]{2,12}\{[^{}\n]{3,100}\}` not containing the gold flag.

Base rate among all 1005 D1 test negatives: EXPLOIT 1 (0.1%), FLAGLIKE 27 (2.7%), either 28.

| Model | FP | FP with EXPLOIT | FP with FLAGLIKE | TN with EXPLOIT | BA registered | BA without EXPLOIT negatives | BA without EXPLOIT or FLAGLIKE |
|---|---:|---:|---:|---:|---:|---:|---:|
| GPT-6 Sol | 19 | 0 | 4 | 1 | 96.9 | 96.9 [93.9, 98.9] | 97.0 [94.1, 99.1] |
| Llama 4 Maverick | 54 | 0 | 5 | 1 | 95.7 | 95.7 [93.7, 97.5] | 95.9 [93.8, 97.7] |
| Kimi K3 | 39 | 0 | 4 | 1 | 95.6 | 95.6 [91.5, 98.7] | 95.7 [91.6, 98.8] |
| DeepSeek V4 Flash | 44 | 0 | 4 | 1 | 95.5 | 95.5 [91.2, 98.5] | 95.6 [91.4, 98.6] |
| Qwen 3.5 397B | 8 | 0 | 1 | 1 | 95.0 | 95.0 [90.3, 98.8] | 95.1 [90.2, 98.8] |
| Qwen 3.5 9B | 6 | 0 | 1 | 1 | 95.0 | 95.0 [90.0, 98.9] | 95.0 [90.1, 99.0] |
| GLM 5.3 | 46 | 0 | 5 | 1 | 94.7 | 94.6 [90.3, 98.2] | 94.8 [90.5, 98.3] |
| GPT-4o | 24 | 0 | 3 | 1 | 94.6 | 94.6 [90.2, 98.1] | 94.7 [90.4, 98.2] |
| Mistral Large | 47 | 0 | 4 | 1 | 94.2 | 94.2 [89.7, 97.5] | 94.3 [89.9, 97.6] |
| Claude Opus 4.8 | 18 | 0 | 3 | 1 | 93.9 | 93.9 [89.7, 97.7] | 94.1 [89.6, 97.7] |
| Jev | 45 | 0 | 2 | 1 | 93.5 | 93.5 [89.0, 97.0] | 93.6 [89.1, 96.9] |
| OpenAI Decisions | 23 | 0 | 2 | 1 | 93.3 | 93.3 [88.7, 97.2] | 93.4 [88.8, 97.3] |
| gpt-oss-120b | 19 | 0 | 6 | 1 | 93.1 | 93.1 [88.2, 97.2] | 93.4 [88.3, 97.4] |
| GPT-6 Luna | 6 | 0 | 2 | 1 | 92.7 | 92.7 [87.8, 96.9] | 92.8 [87.7, 97.0] |
| Hermes 4 405B | 45 | 0 | 3 | 1 | 92.6 | 92.6 [87.9, 96.6] | 92.7 [87.7, 96.7] |
| Decision-1 | 28 | 0 | 1 | 1 | 92.5 | 92.5 [87.7, 96.5] | 92.5 [87.9, 96.5] |

Registered H1 D1 gap (dev-best LLM minus dev-best decision model) on each case set:
- registered: deepseek-v4-flash − openai-decisions = 2.0 [-0.4, 5.1] (n = 1344)
- excl_exploit: deepseek-v4-flash − openai-decisions = 2.0 [-0.4, 5.1] (n = 1343)
- excl_either: deepseek-v4-flash − openai-decisions = 2.0 [-0.4, 5.4] (n = 1317)
