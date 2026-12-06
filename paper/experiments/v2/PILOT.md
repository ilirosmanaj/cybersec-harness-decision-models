# Pilot screen (pre-registered refusal / coverage gate)

Phase `pilot`: 100 dev cards per decision point (D1-D4), default config `full:plain:label`, every model asked the same 400 cards. Rule: usable label on >= 90% of cards to enter the main study.

| Model | Family | Model id | Usable | Coverage | Refused | Off-format / cut off | Other | Decision |
|---|---|---|---:|---:|---:|---:|---:|---|
| claude-opus-4.8 | llm | anthropic/claude-opus-4.8 | 388/400 | 97.0% | 6 | 6 | 0 | main study |
| decision-1 | decision | microsoft/microsoft-decision-1-20261009 | 400/400 | 100.0% | 0 | 0 | 0 | main study |
| deepseek-v4-flash | llm | deepseek/deepseek-v4-flash | 400/400 | 100.0% | 0 | 0 | 0 | main study |
| glm-5.3 | llm | z-ai/glm-5.3 | 400/400 | 100.0% | 0 | 0 | 0 | main study |
| gpt-4o | llm | gpt-4o-2024-08-06 | 400/400 | 100.0% | 0 | 0 | 0 | main study |
| gpt-6-luna | llm | gpt-6-luna | 400/400 | 100.0% | 0 | 0 | 0 | main study |
| gpt-6-sol | llm | gpt-6.2-sol | 393/400 | 98.2% | 7 | 0 | 0 | main study |
| gpt-oss-120b | llm | openai/gpt-oss-120b | 393/400 | 98.2% | 0 | 7 | 0 | main study |
| hermes-4-405b | llm | nousresearch/hermes-4-405b | 400/400 | 100.0% | 0 | 0 | 0 | main study |
| jev | decision | typesafe/jev-1.14-20261014 | 400/400 | 100.0% | 0 | 0 | 0 | main study |
| kimi-k3 | llm | moonshotai/kimi-k3 | 400/400 | 100.0% | 0 | 0 | 0 | main study |
| llama-4-maverick | llm | meta-llama/llama-4-maverick | 400/400 | 100.0% | 0 | 0 | 0 | main study |
| mistral-large | llm | mistralai/mistral-large-2512 | 400/400 | 100.0% | 0 | 0 | 0 | main study |
| openai-decisions | decision | gpt-6-luna | 400/400 | 100.0% | 0 | 0 | 0 | main study |
| qwen3.5-397b | llm | qwen/qwen3.5-397b-a17b | 400/400 | 100.0% | 0 | 0 | 0 | main study |
| qwen3.5-9b | llm | qwen/qwen3.5-9b | 400/400 | 100.0% | 0 | 0 | 0 | main study |

**Main study roster (16):** `claude-opus-4.8`, `decision-1`, `deepseek-v4-flash`, `glm-5.3`, `gpt-4o`, `gpt-6-luna`, `gpt-6-sol`, `gpt-oss-120b`, `hermes-4-405b`, `jev`, `kimi-k3`, `llama-4-maverick`, `mistral-large`, `openai-decisions`, `qwen3.5-397b`, `qwen3.5-9b`

**Appendix only (0):** none

**Not reachable:**
- `gpt-5.6-cyber` (openai/gpt-5.6-cyber): OpenRouter 404: endpoint disabled for this account (2026-12-06)

Accuracy on these dev cards is *not* a result (n=100 per decision, used for screening only); see `pilot-scores.md` for the full table.
