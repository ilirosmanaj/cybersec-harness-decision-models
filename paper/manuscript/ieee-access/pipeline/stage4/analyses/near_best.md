# REV-23: near-best gap analysis (exploratory)

exploratory, post hoc, written 2026-12-17 in response to review; no registered verdict changes.

Dev balanced accuracy (locked configuration) from `results.json` `dev`.

Exact dev ties for 'best': D2|dm: jev, openai-decisions.

## D1: near-best (within 1 point of dev best) — LLMs: deepseek-v4-flash (96.0), gpt-oss-120b (95.8), qwen3.5-9b (95.7), qwen3.5-397b (95.7), gpt-6-sol (95.2), llama-4-maverick (95.2); decision models: openai-decisions (95.8)

| LLM − decision model (test) | Gap | 95% CI |
|---|---:|---|
| deepseek-v4-flash − openai-decisions | +2.0 | [-0.4, +5.1] |
| gpt-oss-120b − openai-decisions | -0.2 | [-2.7, +1.8] |
| qwen3.5-9b − openai-decisions | +1.1 | [-0.4, +2.6] |
| qwen3.5-397b − openai-decisions | +1.3 | [-0.2, +2.9] |
| gpt-6-sol − openai-decisions | +3.6 | [+1.4, +6.0] |
| llama-4-maverick − openai-decisions | +2.4 | [-0.6, +6.1] |

## D2: near-best (within 1 point of dev best) — LLMs: kimi-k3 (90.0); decision models: openai-decisions (82.5), jev (82.5)

| LLM − decision model (test) | Gap | 95% CI |
|---|---:|---|
| kimi-k3 − openai-decisions | +4.0 | [+1.4, +6.6] |
| kimi-k3 − jev | +2.0 | [+0.0, +3.8] |

## D3: near-best (within 1 point of dev best) — LLMs: gpt-6-sol (96.7), deepseek-v4-flash (96.3); decision models: openai-decisions (95.7)

| LLM − decision model (test) | Gap | 95% CI |
|---|---:|---|
| gpt-6-sol − openai-decisions | +8.1 | [+3.5, +13.3] |
| deepseek-v4-flash − openai-decisions | +3.0 | [+1.2, +5.1] |

## Stated criteria for the 13-LLM roster (what the study files say)

- `paper/experiments/v2.1/PRE-REGISTRATION.md:84`: **Models:** the same 16 as v2 (3 decision models, 13 LLMs), with exact ids in `code/v2/arms.py`.
- `paper/experiments/v2/PRE-REGISTRATION.md:22`: Model roster: the 16 models of `PILOT.md` (all passed the 90%-usable-label screen)
- `paper/experiments/v2/PILOT.md:3`: Rule: usable label on >= 90% of cards to enter the main study.
- `paper/experiments/v2/PILOT.md (Not reachable)`: `gpt-5.6-cyber` (openai/gpt-5.6-cyber): OpenRouter 404: endpoint disabled for this account (2026-12-06)
- `code/v2/arms.py (group comments)`: decision-model products; same-base LLMs; the agents' own model family (gpt-4o); open-weight; closed frontier
