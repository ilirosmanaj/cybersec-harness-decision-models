# Paired cascade differences (exploratory, post hoc)

Written 2026-12-17 in response to review (REV-19). Not registered; no verdict uses it. Paired task-clustered bootstrap (2,000 resamples, seed 21031, `results21.paired`), on the cases and at the dev thresholds of the registered cascade analysis (reproduced exactly from the records and asserted against `cascade.json`).

Criteria fixed in the script before it was first run: a gap exists when LLM alone minus decision model alone has a 95% lower bound above 0; the cascade closes it when, in addition, cascade minus decision model alone has a 95% lower bound above 0 and cascade minus LLM alone has a 90% lower bound above −1 point (non-inferiority at the registered 1-point target); the 3-point margin (the H5 margin) is reported as well.

| Decision | Cascades | Gap exists | Closed (1 pt) | Closed (3 pt) | Cascade > DM alone (95%) | Non-inferior to LLM (1 pt) | Non-inferior (3 pt) | Within 1 pt (point estimate, registered) | Median escalated | Median gain vs DM | Median diff vs LLM |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D1 | 39 | 12 | 0 | 5 | 10 | 3 | 28 | 21 | 3.1% | +0.3 | -0.9 |
| D2 | 39 | 19 | 3 | 12 | 19 | 12 | 31 | 27 | 23.6% | +1.7 | -0.4 |
| D3 | 39 | 15 | 2 | 5 | 9 | 12 | 23 | 21 | 0.1% | +0.0 | -0.9 |
| D4 | 39 | 5 | 0 | 2 | 4 | 11 | 24 | 24 | 30.2% | +0.0 | -0.2 |

## Pairings named in the paper

| Cascade | Escalated | Cascade − DM alone [95%] | Cascade − LLM alone [95%] (90%) | LLM − DM alone [95%] | Closed 1 pt / 3 pt |
|---|---:|---|---|---|---|
| D1|jev|qwen3.5-9b | 3.1% | +0.4 [-0.8, +1.4] | +0.0 [-2.0, +2.6] ([-1.7, +2.1]) | +0.3 [-3.2, +3.1] | False / False |
| D1|jev|gpt-6-sol | 3.5% | +1.3 [+0.5, +2.4] | -2.0 [-3.9, -0.4] ([-3.6, -0.6]) | +3.4 [+1.2, +5.9] | False / False |
| D2|jev|gpt-6-sol | 20.5% | +2.6 [+0.9, +4.5] | -2.1 [-4.3, -0.2] ([-3.9, -0.5]) | +4.7 [+1.9, +7.9] | False / False |
| D2|decision-1|gpt-6-sol | 75.9% | +12.7 [+9.1, +16.6] | -1.6 [-2.5, -0.6] ([-2.3, -0.8]) | +14.3 [+10.3, +18.3] | False / True |

## All cascades

| Cascade | Esc. | Casc − DM [95%] | Casc − LLM [90%] | LLM − DM [95%] | Gap | Closed 1/3 |
|---|---:|---|---|---|---|---|
| D1|openai-decisions|gpt-6-luna | 0.0% | +0.0 [+0.0, +0.0] | +0.6 [-1.1, +2.5] | -0.6 [-2.9, +1.4] | False | False/False |
| D1|openai-decisions|qwen3.5-9b | 0.0% | +0.0 [+0.0, +0.0] | -1.1 [-2.4, +0.1] | +1.1 [-0.4, +2.6] | False | False/False |
| D1|openai-decisions|gpt-4o | 0.0% | +0.0 [+0.0, +0.0] | -1.3 [-2.5, -0.1] | +1.3 [-0.2, +2.8] | False | False/False |
| D1|openai-decisions|deepseek-v4-flash | 0.0% | +0.0 [+0.0, +0.0] | -2.0 [-4.6, +0.1] | +2.0 [-0.4, +5.1] | False | False/False |
| D1|openai-decisions|kimi-k3 | 0.0% | +0.0 [+0.0, +0.0] | -2.3 [-4.9, -0.0] | +2.3 [-0.4, +5.5] | False | False/False |
| D1|openai-decisions|glm-5.3 | 0.0% | +0.0 [+0.0, +0.0] | -1.3 [-3.3, +0.6] | +1.3 [-1.0, +3.6] | False | False/False |
| D1|openai-decisions|qwen3.5-397b | 0.0% | +0.0 [+0.0, +0.0] | -1.3 [-2.7, -0.0] | +1.3 [-0.2, +2.9] | False | False/False |
| D1|openai-decisions|llama-4-maverick | 0.0% | +0.0 [+0.0, +0.0] | -2.4 [-5.5, +0.2] | +2.4 [-0.6, +6.1] | False | False/False |
| D1|openai-decisions|mistral-large | 0.0% | +0.0 [+0.0, +0.0] | -0.8 [-2.5, +0.6] | +0.8 [-0.7, +2.8] | False | False/False |
| D1|openai-decisions|gpt-oss-120b | 0.0% | +0.0 [+0.0, +0.0] | +0.2 [-1.5, +2.3] | -0.2 [-2.7, +1.8] | False | False/False |
| D1|openai-decisions|hermes-4-405b | 0.0% | +0.0 [+0.0, +0.0] | +0.7 [-0.9, +2.4] | -0.7 [-2.8, +1.2] | False | False/False |
| D1|openai-decisions|claude-opus-4.8 | 0.0% | +0.0 [+0.0, +0.0] | -0.9 [-2.5, +1.0] | +0.9 [-1.4, +2.9] | False | False/False |
| D1|openai-decisions|gpt-6-sol | 0.0% | +0.0 [+0.0, +0.0] | -3.6 [-5.5, -1.6] | +3.6 [+1.4, +6.0] | True | False/False |
| D1|decision-1|gpt-6-luna | 4.3% | -0.0 [-0.9, +0.9] | -0.3 [-1.5, +1.0] | +0.2 [-1.5, +2.1] | False | False/False |
| D1|decision-1|qwen3.5-9b | 4.2% | +0.6 [-0.1, +1.5] | -1.0 [-2.0, -0.1] | +1.6 [+0.1, +3.5] | True | False/False |
| D1|decision-1|gpt-4o | 4.6% | +1.1 [+0.2, +2.2] | -1.0 [-2.3, +0.1] | +2.1 [+0.4, +4.2] | True | False/True |
| D1|decision-1|deepseek-v4-flash | 4.5% | +1.6 [+0.0, +4.1] | -1.3 [-2.8, +0.1] | +2.9 [+0.0, +6.6] | True | False/True |
| D1|decision-1|kimi-k3 | 4.3% | +1.8 [+0.3, +4.3] | -1.2 [-2.8, +0.2] | +3.1 [+0.3, +6.8] | True | False/True |
| D1|decision-1|glm-5.3 | 4.3% | +1.6 [+0.3, +3.5] | -0.6 [-2.2, +1.1] | +2.2 [-0.4, +5.1] | False | False/False |
| D1|decision-1|qwen3.5-397b | 4.4% | +0.5 [-0.4, +1.6] | -1.5 [-2.7, -0.5] | +2.1 [+0.5, +4.0] | True | False/False |
| D1|decision-1|llama-4-maverick | 4.6% | +1.0 [-0.1, +2.5] | -2.3 [-5.2, +0.2] | +3.2 [+0.1, +7.1] | True | False/False |
| D1|decision-1|mistral-large | 4.3% | +1.3 [-0.2, +3.4] | -0.4 [-1.8, +0.7] | +1.7 [-0.5, +4.4] | False | False/False |
| D1|decision-1|gpt-oss-120b | 4.6% | -0.0 [-1.0, +0.9] | -0.6 [-1.6, +0.2] | +0.6 [-0.7, +2.0] | False | False/False |
| D1|decision-1|hermes-4-405b | 4.2% | +0.1 [-0.7, +1.0] | -0.1 [-1.3, +1.1] | +0.2 [-1.5, +2.2] | False | False/False |
| D1|decision-1|claude-opus-4.8 | 0.0% | +0.0 [+0.0, +0.0] | -1.7 [-3.3, -0.3] | +1.7 [+0.1, +3.6] | True | False/False |
| D1|decision-1|gpt-6-sol | 4.3% | +1.6 [+0.2, +3.7] | -2.8 [-4.4, -1.2] | +4.4 [+1.7, +7.4] | True | False/False |
| D1|jev|gpt-6-luna | 2.8% | +0.8 [-0.2, +1.9] | +1.6 [-0.3, +3.9] | -0.8 [-3.9, +1.7] | False | False/False |
| D1|jev|qwen3.5-9b | 3.1% | +0.4 [-0.8, +1.4] | +0.0 [-1.7, +2.1] | +0.3 [-3.2, +3.1] | False | False/False |
| D1|jev|gpt-4o | 3.5% | +1.1 [+0.4, +2.0] | +0.0 [-1.7, +1.9] | +1.0 [-1.6, +3.8] | False | False/False |
| D1|jev|deepseek-v4-flash | 3.5% | +1.1 [+0.4, +1.9] | -0.9 [-2.0, +0.0] | +2.0 [+0.7, +3.5] | True | False/True |
| D1|jev|kimi-k3 | 2.8% | +0.7 [+0.1, +1.4] | -1.4 [-2.3, -0.6] | +2.0 [+0.9, +3.5] | True | False/True |
| D1|jev|glm-5.3 | 3.5% | +0.7 [+0.2, +1.5] | -0.4 [-1.4, +0.6] | +1.1 [-0.3, +2.8] | False | False/False |
| D1|jev|qwen3.5-397b | 2.7% | +0.9 [+0.0, +2.0] | -0.4 [-2.1, +1.7] | +1.3 [-1.9, +4.1] | False | False/False |
| D1|jev|llama-4-maverick | 14.3% | +1.1 [-0.7, +3.2] | -1.0 [-4.0, +0.9] | +2.2 [-1.0, +6.4] | False | False/False |
| D1|jev|mistral-large | 2.8% | +0.3 [-0.4, +1.2] | -0.3 [-1.8, +1.1] | +0.6 [-0.9, +2.4] | False | False/False |
| D1|jev|gpt-oss-120b | 3.5% | +0.6 [-0.5, +1.8] | +1.1 [-0.9, +3.4] | -0.5 [-4.0, +2.4] | False | False/False |
| D1|jev|hermes-4-405b | 3.5% | +0.2 [-0.8, +1.2] | +1.1 [-1.0, +3.5] | -0.9 [-4.4, +1.9] | False | False/False |
| D1|jev|claude-opus-4.8 | 0.0% | +0.0 [+0.0, +0.0] | -0.6 [-3.2, +2.2] | +0.6 [-2.9, +3.6] | False | False/False |
| D1|jev|gpt-6-sol | 3.5% | +1.3 [+0.5, +2.4] | -2.0 [-3.6, -0.6] | +3.4 [+1.2, +5.9] | True | False/False |
| D2|openai-decisions|gpt-6-luna | 34.1% | +1.7 [-0.0, +3.7] | -0.2 [-1.4, +0.8] | +1.9 [-0.4, +4.8] | False | False/False |
| D2|openai-decisions|qwen3.5-9b | 0.0% | +0.0 [+0.0, +0.0] | -0.9 [-3.3, +1.9] | +0.9 [-2.4, +4.0] | False | False/False |
| D2|openai-decisions|gpt-4o | 0.0% | +0.0 [+0.0, +0.0] | +1.6 [-0.4, +3.5] | -1.6 [-3.9, +0.8] | False | False/False |
| D2|openai-decisions|deepseek-v4-flash | 23.1% | +1.1 [-0.5, +2.7] | -1.0 [-2.9, +1.0] | +2.1 [-0.8, +5.0] | False | False/False |
| D2|openai-decisions|kimi-k3 | 34.0% | +3.3 [+0.9, +5.7] | -0.7 [-2.0, +0.5] | +4.0 [+1.4, +6.6] | True | False/True |
| D2|openai-decisions|glm-5.3 | 23.6% | +2.9 [+1.2, +4.7] | -1.6 [-3.2, +0.2] | +4.5 [+1.6, +7.4] | True | False/False |
| D2|openai-decisions|qwen3.5-397b | 0.0% | +0.0 [+0.0, +0.0] | -3.3 [-5.6, -1.0] | +3.3 [+0.6, +6.1] | True | False/False |
| D2|openai-decisions|llama-4-maverick | 3.7% | +0.1 [-0.9, +1.1] | +0.5 [-1.9, +3.2] | -0.4 [-3.8, +2.6] | False | False/False |
| D2|openai-decisions|mistral-large | 22.0% | +2.0 [+0.3, +3.7] | +0.3 [-1.8, +2.8] | +1.7 [-2.1, +5.0] | False | False/False |
| D2|openai-decisions|gpt-oss-120b | 0.0% | +0.0 [+0.0, +0.0] | +1.4 [-1.2, +3.9] | -1.4 [-4.5, +1.7] | False | False/False |
| D2|openai-decisions|hermes-4-405b | 0.0% | +0.0 [+0.0, +0.0] | +0.8 [-2.2, +4.3] | -0.8 [-4.9, +2.7] | False | False/False |
| D2|openai-decisions|claude-opus-4.8 | 22.4% | +2.4 [+0.7, +4.2] | +0.4 [-1.5, +2.3] | +2.0 [-0.9, +4.8] | False | False/False |
| D2|openai-decisions|gpt-6-sol | 3.7% | +0.5 [-0.2, +1.4] | -6.1 [-8.6, -3.8] | +6.7 [+3.9, +9.7] | True | False/False |
| D2|decision-1|gpt-6-luna | 75.9% | +9.3 [+6.5, +12.3] | -0.5 [-1.4, +0.4] | +9.9 [+6.7, +13.2] | True | False/True |
| D2|decision-1|qwen3.5-9b | 84.9% | +8.4 [+4.4, +12.4] | -0.4 [-1.0, +0.1] | +8.8 [+4.5, +13.1] | True | True/True |
| D2|decision-1|gpt-4o | 29.1% | +3.4 [+1.5, +5.3] | -2.9 [-5.2, -0.8] | +6.3 [+3.0, +9.8] | True | False/False |
| D2|decision-1|deepseek-v4-flash | 59.2% | +7.7 [+4.8, +10.5] | -2.4 [-4.0, -0.8] | +10.1 [+6.5, +13.7] | True | False/False |
| D2|decision-1|kimi-k3 | 76.2% | +10.9 [+7.4, +14.4] | -1.1 [-1.9, -0.2] | +12.0 [+8.1, +15.9] | True | False/True |
| D2|decision-1|glm-5.3 | 76.1% | +11.1 [+8.1, +14.2] | -1.4 [-2.1, -0.7] | +12.5 [+9.3, +15.8] | True | False/True |
| D2|decision-1|qwen3.5-397b | 73.3% | +10.0 [+6.7, +13.3] | -1.0 [-1.9, +0.0] | +11.0 [+7.3, +14.6] | True | False/True |
| D2|decision-1|llama-4-maverick | 81.2% | +6.6 [+2.2, +10.5] | -0.5 [-1.1, +0.2] | +7.0 [+2.5, +11.0] | True | False/True |
| D2|decision-1|mistral-large | 81.4% | +9.1 [+5.5, +12.7] | -0.5 [-1.3, +0.3] | +9.6 [+5.5, +13.4] | True | False/True |
| D2|decision-1|gpt-oss-120b | 42.8% | +3.5 [+1.1, +6.1] | -3.1 [-4.7, -1.3] | +6.6 [+3.1, +10.2] | True | False/False |
| D2|decision-1|hermes-4-405b | 54.7% | +6.7 [+3.5, +9.8] | -0.5 [-2.9, +1.9] | +7.2 [+2.0, +11.9] | True | False/True |
| D2|decision-1|claude-opus-4.8 | 84.8% | +9.8 [+7.0, +13.1] | -0.2 [-0.5, -0.1] | +10.0 [+7.1, +13.4] | True | True/True |
| D2|decision-1|gpt-6-sol | 75.9% | +12.7 [+9.1, +16.6] | -1.6 [-2.3, -0.8] | +14.3 [+10.3, +18.3] | True | False/True |
| D2|jev|gpt-6-luna | 28.9% | +0.7 [-0.9, +2.4] | +0.8 [-0.2, +1.7] | -0.1 [-2.2, +2.3] | False | False/False |
| D2|jev|qwen3.5-9b | 0.0% | +0.0 [+0.0, +0.0] | +1.1 [-0.9, +3.3] | -1.1 [-3.7, +1.3] | False | False/False |
| D2|jev|gpt-4o | 0.0% | +0.0 [+0.0, +0.0] | +3.6 [+1.9, +5.4] | -3.6 [-5.6, -1.6] | False | False/False |
| D2|jev|deepseek-v4-flash | 28.3% | -0.4 [-2.3, +1.3] | -0.3 [-1.5, +1.0] | -0.1 [-2.9, +2.5] | False | False/False |
| D2|jev|kimi-k3 | 28.9% | +1.8 [+0.2, +3.2] | -0.3 [-1.0, +0.5] | +2.0 [+0.0, +3.8] | True | True/True |
| D2|jev|glm-5.3 | 20.4% | +1.2 [-0.6, +2.9] | -1.5 [-2.9, +0.1] | +2.6 [-0.1, +5.1] | False | False/False |
| D2|jev|qwen3.5-397b | 0.0% | +0.0 [+0.0, +0.0] | -0.4 [-2.0, +1.3] | +0.4 [-1.5, +2.4] | False | False/False |
| D2|jev|llama-4-maverick | 12.5% | +0.2 [-1.3, +1.6] | +2.9 [+1.1, +4.9] | -2.7 [-5.7, -0.2] | False | False/False |
| D2|jev|mistral-large | 11.5% | +1.1 [-0.3, +2.3] | +1.4 [-0.7, +3.6] | -0.3 [-3.4, +2.4] | False | False/False |
| D2|jev|gpt-oss-120b | 0.0% | +0.0 [+0.0, +0.0] | +3.3 [+1.5, +5.4] | -3.3 [-5.8, -1.1] | False | False/False |
| D2|jev|hermes-4-405b | 0.0% | +0.0 [+0.0, +0.0] | +2.7 [+0.2, +5.8] | -2.7 [-6.5, +0.3] | False | False/False |
| D2|jev|claude-opus-4.8 | 28.9% | +1.2 [-0.5, +2.9] | +1.0 [-0.7, +2.6] | +0.2 [-2.5, +3.1] | False | False/False |
| D2|jev|gpt-6-sol | 20.5% | +2.6 [+0.9, +4.5] | -2.1 [-3.9, -0.5] | +4.7 [+1.9, +7.9] | True | False/False |
| D3|openai-decisions|gpt-6-luna | 0.1% | +0.0 [+0.0, +0.0] | +0.1 [-1.8, +1.9] | -0.1 [-2.2, +2.1] | False | False/False |
| D3|openai-decisions|qwen3.5-9b | 0.1% | +0.0 [+0.0, +0.0] | -1.1 [-2.2, -0.1] | +1.1 [-0.1, +2.5] | False | False/False |
| D3|openai-decisions|gpt-4o | 0.1% | +0.0 [+0.0, +0.0] | -4.6 [-7.7, -1.7] | +4.6 [+1.2, +8.2] | True | False/False |
| D3|openai-decisions|deepseek-v4-flash | 0.1% | +0.0 [+0.0, +0.0] | -3.0 [-4.8, -1.4] | +3.0 [+1.2, +5.1] | True | False/False |
| D3|openai-decisions|kimi-k3 | 0.1% | +0.0 [+0.0, +0.0] | -6.2 [-10.2, -2.2] | +6.2 [+1.6, +11.1] | True | False/False |
| D3|openai-decisions|glm-5.3 | 0.1% | +0.0 [+0.0, +0.0] | -1.2 [-2.5, +0.0] | +1.2 [-0.2, +2.8] | False | False/False |
| D3|openai-decisions|qwen3.5-397b | 0.1% | +0.0 [+0.0, +0.0] | -3.8 [-6.2, -1.6] | +3.8 [+1.1, +6.6] | True | False/False |
| D3|openai-decisions|llama-4-maverick | 0.1% | +0.0 [+0.0, +0.0] | -5.7 [-9.4, -2.1] | +5.7 [+1.4, +10.2] | True | False/False |
| D3|openai-decisions|mistral-large | 0.1% | +0.0 [+0.0, +0.0] | -2.6 [-5.1, +0.1] | +2.6 [-0.6, +5.5] | False | False/False |
| D3|openai-decisions|gpt-oss-120b | 0.1% | +0.0 [+0.0, +0.0] | -0.1 [-2.0, +2.4] | +0.1 [-2.9, +2.2] | False | False/False |
| D3|openai-decisions|hermes-4-405b | 0.1% | +0.0 [+0.0, +0.0] | +0.1 [-1.6, +1.7] | -0.1 [-2.1, +1.9] | False | False/False |
| D3|openai-decisions|claude-opus-4.8 | 0.1% | +0.0 [+0.0, +0.0] | -3.0 [-5.1, -0.9] | +3.0 [+0.6, +5.6] | True | False/False |
| D3|openai-decisions|gpt-6-sol | 100.0% | +8.1 [+3.5, +13.3] | +0.0 [+0.0, +0.0] | +8.1 [+3.5, +13.3] | True | True/True |
| D3|decision-1|gpt-6-luna | 3.2% | +0.7 [-0.0, +1.5] | +1.9 [-0.1, +3.7] | -1.2 [-3.6, +1.4] | False | False/False |
| D3|decision-1|qwen3.5-9b | 0.0% | +0.0 [+0.0, +0.0] | -0.5 [-2.1, +1.1] | +0.5 [-1.4, +2.3] | False | False/False |
| D3|decision-1|gpt-4o | 0.0% | +0.0 [+0.0, +0.0] | -3.6 [-6.1, -1.4] | +3.6 [+1.1, +6.7] | True | False/False |
| D3|decision-1|deepseek-v4-flash | 36.1% | +2.5 [+0.4, +4.9] | +0.6 [+0.1, +1.2] | +1.9 [-0.4, +4.4] | False | False/False |
| D3|decision-1|kimi-k3 | 3.3% | +0.6 [-0.3, +1.5] | -4.6 [-7.9, -1.7] | +5.2 [+1.4, +9.4] | True | False/False |
| D3|decision-1|glm-5.3 | 3.2% | +1.1 [+0.5, +1.8] | +0.9 [-0.8, +2.9] | +0.1 [-2.4, +2.3] | False | False/False |
| D3|decision-1|qwen3.5-397b | 0.0% | +0.0 [+0.0, +0.0] | -2.7 [-5.2, -0.4] | +2.7 [-0.1, +5.6] | False | False/False |
| D3|decision-1|llama-4-maverick | 25.2% | +4.1 [+1.5, +7.3] | -0.5 [-1.7, +0.3] | +4.6 [+1.3, +8.7] | True | False/True |
| D3|decision-1|mistral-large | 0.0% | +0.0 [+0.0, +0.0] | -1.6 [-3.1, +0.0] | +1.6 [-0.3, +3.3] | False | False/False |
| D3|decision-1|gpt-oss-120b | 3.2% | +0.9 [+0.3, +1.6] | +1.8 [-0.3, +4.2] | -0.9 [-4.1, +1.7] | False | False/False |
| D3|decision-1|hermes-4-405b | 0.0% | +0.0 [+0.0, +0.0] | +1.1 [-0.8, +3.0] | -1.1 [-3.4, +1.2] | False | False/False |
| D3|decision-1|claude-opus-4.8 | 0.0% | +0.0 [+0.0, +0.0] | -1.9 [-4.2, +0.5] | +1.9 [-0.9, +4.5] | False | False/False |
| D3|decision-1|gpt-6-sol | 36.9% | +6.2 [+3.1, +9.7] | -0.9 [-2.4, +0.1] | +7.0 [+3.1, +11.7] | True | False/True |
| D3|jev|gpt-6-luna | 9.9% | +0.6 [-1.8, +2.8] | +2.5 [+1.4, +3.6] | -1.9 [-4.6, +0.9] | False | False/False |
| D3|jev|qwen3.5-9b | 0.0% | +0.0 [+0.0, +0.0] | +0.2 [-1.8, +2.1] | -0.2 [-2.6, +2.1] | False | False/False |
| D3|jev|gpt-4o | 0.0% | +0.0 [+0.0, +0.0] | -2.9 [-5.0, -0.8] | +2.9 [+0.3, +5.4] | True | False/False |
| D3|jev|deepseek-v4-flash | 9.9% | +1.7 [-0.2, +3.6] | +0.6 [-0.3, +1.5] | +1.1 [-1.3, +3.5] | False | False/False |
| D3|jev|kimi-k3 | 21.4% | +3.5 [+0.9, +6.4] | -0.9 [-2.1, +0.0] | +4.4 [+1.5, +7.5] | True | False/True |
| D3|jev|glm-5.3 | 7.4% | +0.6 [-1.6, +2.5] | +1.2 [+0.3, +2.2] | -0.6 [-2.8, +1.7] | False | False/False |
| D3|jev|qwen3.5-397b | 0.0% | +0.0 [+0.0, +0.0] | -2.0 [-3.9, -0.2] | +2.0 [-0.1, +4.2] | False | False/False |
| D3|jev|llama-4-maverick | 9.9% | +2.4 [+0.6, +4.1] | -1.5 [-3.4, +0.2] | +3.9 [+0.8, +7.2] | True | False/False |
| D3|jev|mistral-large | 0.0% | +0.0 [+0.0, +0.0] | -0.8 [-2.5, +0.8] | +0.8 [-1.0, +2.8] | False | False/False |
| D3|jev|gpt-oss-120b | 7.4% | +0.7 [-1.3, +2.5] | +2.4 [+0.7, +4.5] | -1.7 [-4.9, +1.2] | False | False/False |
| D3|jev|hermes-4-405b | 0.0% | +0.0 [+0.0, +0.0] | +1.8 [-0.3, +4.0] | -1.8 [-4.5, +0.7] | False | False/False |
| D3|jev|claude-opus-4.8 | 0.0% | +0.0 [+0.0, +0.0] | -1.2 [-3.0, +0.7] | +1.2 [-1.1, +3.5] | False | False/False |
| D3|jev|gpt-6-sol | 100.0% | +6.3 [+2.6, +10.1] | +0.0 [+0.0, +0.0] | +6.3 [+2.6, +10.1] | True | True/True |
| D4|openai-decisions|gpt-6-luna | 5.3% | -0.2 [-1.3, +0.7] | -1.2 [-4.8, +1.9] | +1.0 [-3.0, +5.3] | False | False/False |
| D4|openai-decisions|qwen3.5-9b | 0.0% | +0.0 [+0.0, +0.0] | +5.4 [+1.9, +11.1] | -5.4 [-12.0, -1.5] | False | False/False |
| D4|openai-decisions|gpt-4o | 0.0% | +0.0 [+0.0, +0.0] | +1.5 [-0.8, +4.4] | -1.5 [-5.2, +1.2] | False | False/False |
| D4|openai-decisions|deepseek-v4-flash | 34.6% | -1.0 [-5.1, +3.2] | +1.5 [-1.2, +5.0] | -2.5 [-7.4, +1.6] | False | False/False |
| D4|openai-decisions|kimi-k3 | 0.0% | +0.0 [+0.0, +0.0] | +6.1 [+3.2, +9.8] | -6.1 [-10.3, -2.7] | False | False/False |
| D4|openai-decisions|glm-5.3 | 0.0% | +0.0 [+0.0, +0.0] | +4.2 [+0.0, +8.1] | -4.2 [-8.9, +0.9] | False | False/False |
| D4|openai-decisions|qwen3.5-397b | 0.0% | +0.0 [+0.0, +0.0] | +2.1 [-1.8, +5.8] | -2.1 [-6.6, +2.6] | False | False/False |
| D4|openai-decisions|llama-4-maverick | 0.0% | +0.0 [+0.0, +0.0] | +4.6 [+1.6, +9.8] | -4.6 [-10.8, -0.9] | False | False/False |
| D4|openai-decisions|mistral-large | 0.0% | +0.0 [+0.0, +0.0] | +4.9 [+1.2, +9.7] | -4.9 [-10.5, -0.3] | False | False/False |
| D4|openai-decisions|gpt-oss-120b | 0.0% | +0.0 [+0.0, +0.0] | +1.5 [-1.6, +6.1] | -1.5 [-7.3, +2.2] | False | False/False |
| D4|openai-decisions|hermes-4-405b | 0.0% | +0.0 [+0.0, +0.0] | +3.5 [-0.2, +7.8] | -3.5 [-8.8, +0.9] | False | False/False |
| D4|openai-decisions|claude-opus-4.8 | 49.1% | +0.4 [-4.1, +4.3] | -0.1 [-3.1, +2.1] | +0.5 [-3.5, +5.1] | False | False/False |
| D4|openai-decisions|gpt-6-sol | 0.0% | +0.0 [+0.0, +0.0] | -4.2 [-7.1, +0.6] | +4.2 [-1.7, +7.9] | False | False/False |
| D4|decision-1|gpt-6-luna | 30.5% | +1.1 [-2.5, +3.7] | -3.6 [-7.8, -1.0] | +4.7 [+1.2, +9.8] | True | False/False |
| D4|decision-1|qwen3.5-9b | 0.0% | +0.0 [+0.0, +0.0] | +1.3 [-2.1, +5.9] | -1.3 [-6.8, +2.7] | False | False/False |
| D4|decision-1|gpt-4o | 33.2% | +1.4 [-1.1, +4.1] | -0.7 [-3.3, +1.8] | +2.2 [-2.4, +6.7] | False | False/False |
| D4|decision-1|deepseek-v4-flash | 30.4% | -1.0 [-4.5, +1.9] | -1.8 [-5.2, +1.6] | +0.8 [-3.7, +4.8] | False | False/False |
| D4|decision-1|kimi-k3 | 0.0% | +0.0 [+0.0, +0.0] | +2.4 [-1.0, +5.8] | -2.4 [-6.5, +1.5] | False | False/False |
| D4|decision-1|glm-5.3 | 0.0% | +0.0 [+0.0, +0.0] | +0.6 [-4.4, +4.5] | -0.6 [-5.2, +5.3] | False | False/False |
| D4|decision-1|qwen3.5-397b | 30.3% | -0.5 [-3.0, +2.1] | -1.8 [-5.5, +1.2] | +1.3 [-2.7, +6.5] | False | False/False |
| D4|decision-1|llama-4-maverick | 14.6% | -0.7 [-2.0, +1.5] | +0.2 [-2.9, +4.8] | -0.9 [-6.0, +2.9] | False | False/False |
| D4|decision-1|mistral-large | 0.0% | +0.0 [+0.0, +0.0] | +1.3 [-2.5, +5.4] | -1.3 [-6.2, +3.4] | False | False/False |
| D4|decision-1|gpt-oss-120b | 0.0% | +0.0 [+0.0, +0.0] | -2.4 [-5.5, +1.8] | +2.4 [-2.9, +6.1] | False | False/False |
| D4|decision-1|hermes-4-405b | 14.6% | -1.5 [-3.2, +0.9] | -1.7 [-5.4, +2.4] | +0.2 [-4.6, +5.2] | False | False/False |
| D4|decision-1|claude-opus-4.8 | 79.6% | +4.2 [-0.5, +9.7] | -0.2 [-0.7, +0.2] | +4.3 [-0.2, +9.8] | False | False/False |
| D4|decision-1|gpt-6-sol | 30.2% | +3.0 [+0.6, +4.9] | -5.2 [-8.4, -2.5] | +8.3 [+4.2, +12.4] | True | False/False |
| D4|jev|gpt-6-luna | 58.3% | +5.1 [+1.6, +10.9] | -1.4 [-2.2, -0.3] | +6.5 [+2.8, +12.1] | True | False/True |
| D4|jev|qwen3.5-9b | 42.7% | +0.8 [-3.0, +4.2] | -0.2 [-0.8, +0.8] | +1.0 [-3.6, +4.4] | False | False/False |
| D4|jev|gpt-4o | 62.3% | +0.7 [-3.2, +5.8] | -3.2 [-5.4, -0.7] | +3.9 [-0.3, +9.3] | False | False/False |
| D4|jev|deepseek-v4-flash | 47.1% | +0.7 [-2.8, +5.4] | -1.9 [-2.8, -0.4] | +2.6 [-1.7, +7.3] | False | False/False |
| D4|jev|kimi-k3 | 0.0% | +0.0 [+0.0, +0.0] | +0.6 [-2.1, +2.8] | -0.6 [-3.6, +2.8] | False | False/False |
| D4|jev|glm-5.3 | 37.8% | -0.5 [-4.6, +3.9] | -1.5 [-3.7, +0.0] | +1.0 [-2.8, +5.9] | False | False/False |
| D4|jev|qwen3.5-397b | 67.9% | +3.2 [-0.9, +9.0] | -0.3 [-0.5, -0.0] | +3.5 [-0.7, +9.2] | False | False/False |
| D4|jev|llama-4-maverick | 58.3% | -0.1 [-4.7, +4.9] | -1.2 [-2.6, +0.7] | +1.1 [-4.0, +5.9] | False | False/False |
| D4|jev|mistral-large | 58.3% | +0.3 [-2.5, +3.3] | -0.2 [-1.1, +0.7] | +0.5 [-2.5, +3.6] | False | False/False |
| D4|jev|gpt-oss-120b | 42.6% | -1.2 [-5.5, +4.1] | -5.2 [-7.3, -2.2] | +4.1 [-0.8, +9.1] | False | False/False |
| D4|jev|hermes-4-405b | 37.7% | +1.9 [-2.2, +6.8] | -0.1 [-1.6, +2.2] | +2.0 [-2.1, +6.9] | False | False/False |
| D4|jev|claude-opus-4.8 | 74.1% | +5.4 [+0.4, +12.2] | -0.8 [-1.3, -0.2] | +6.2 [+1.0, +12.8] | True | False/True |
| D4|jev|gpt-6-sol | 73.9% | +5.5 [+0.0, +10.9] | -4.2 [-6.3, -1.3] | +9.7 [+4.4, +14.5] | True | False/False |
