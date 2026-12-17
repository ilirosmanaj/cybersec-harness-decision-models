# REV-21: non-answers counted as wrong (exploratory sensitivity)

exploratory, post hoc, written 2026-12-17 in response to review; no registered verdict changes.

Decision model vs LLM family: 13 of 156 Holm-significant (registered 20); 3 favour a decision model, 10 an LLM. By decision: D1 1, D2 11, D3 0, D4 1.
Entered: D2|jev|llama-4-maverick, D2|jev|qwen3.5-397b, D4|openai-decisions|qwen3.5-9b. Left: D1|jev|gpt-6-sol, D1|openai-decisions|gpt-6-sol, D2|decision-1|qwen3.5-397b, D2|jev|gpt-6-sol, D2|openai-decisions|gpt-6-sol, D3|decision-1|gpt-6-sol, D3|jev|gpt-6-sol, D3|openai-decisions|deepseek-v4-flash, D3|openai-decisions|gpt-6-sol, D4|decision-1|gpt-6-sol.

| Gap (LLM − decision model) | Registered | Non-answers wrong | 95% CI |
|---|---:|---:|---|
| H1 D1: deepseek-v4-flash − openai-decisions | +2.0 | +1.9 | [-0.5, +5.0] |
| H1 D3: gpt-6-sol − openai-decisions | +8.1 | +4.5 | [-1.3, +10.4] |
| H2 D2: kimi-k3 − openai-decisions | +4.0 | +3.9 | [+1.2, +6.6] |
| H2 D2: kimi-k3 − decision-1 | +12.0 | +11.9 | [+7.9, +15.8] |
| H2 D2: kimi-k3 − jev | +2.0 | +1.9 | [-0.1, +3.7] |

H1 decision rule under this sensitivity: not met (registered: not supported). H2 decision rule: not met (registered: not supported).
